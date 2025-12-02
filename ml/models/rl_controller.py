"""
Constrained Reinforcement Learning Controller for Signal Timing
Uses PPO with explicit safety constraints
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.distributions import Normal
import numpy as np
from typing import Dict, Tuple, Optional
import gymnasium as gym
from gymnasium import spaces


class SafetyConstrainedPolicy(nn.Module):
    """
    Policy network with built-in safety constraints
    
    Outputs signal timing decisions that respect:
    - Minimum pedestrian crossing time
    - Maximum cycle length
    - Green time bounds
    - Phase transition rules
    """
    
    def __init__(
        self,
        state_dim: int = 20,
        hidden_dim: int = 256,
        action_dim: int = 5,  # [phase, duration, cycle_length, ped_time, all_red]
        min_green: float = 5.0,
        max_green: float = 90.0,
        min_ped_time: float = 7.0,
        max_cycle: float = 180.0
    ):
        super(SafetyConstrainedPolicy, self).__init__()
        
        self.state_dim = state_dim
        self.action_dim = action_dim
        
        # Safety constraints
        self.min_green = min_green
        self.max_green = max_green
        self.min_ped_time = min_ped_time
        self.max_cycle = max_cycle
        
        # Shared feature extractor
        self.feature_net = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU()
        )
        
        # Policy head (mean)
        self.policy_mean = nn.Sequential(
            nn.Linear(hidden_dim // 2, hidden_dim // 4),
            nn.ReLU(),
            nn.Linear(hidden_dim // 4, action_dim)
        )
        
        # Policy head (log std)
        self.policy_log_std = nn.Parameter(torch.zeros(action_dim))
        
        # Value head
        self.value_head = nn.Sequential(
            nn.Linear(hidden_dim // 2, hidden_dim // 4),
            nn.ReLU(),
            nn.Linear(hidden_dim // 4, 1)
        )
        
        # Safety critic (predicts constraint violation probability)
        self.safety_critic = nn.Sequential(
            nn.Linear(hidden_dim // 2, hidden_dim // 4),
            nn.ReLU(),
            nn.Linear(hidden_dim // 4, 1),
            nn.Sigmoid()
        )
    
    def forward(self, state: torch.Tensor) -> Tuple[torch.distributions.Distribution, torch.Tensor, torch.Tensor]:
        """
        Forward pass
        
        Returns:
            action_dist: Distribution over actions
            value: State value estimate
            safety_score: Probability of safe operation (higher is safer)
        """
        # Extract features
        features = self.feature_net(state)
        
        # Policy
        action_mean = self.policy_mean(features)
        action_std = torch.exp(self.policy_log_std).expand_as(action_mean)
        action_dist = Normal(action_mean, action_std)
        
        # Value
        value = self.value_head(features)
        
        # Safety score
        safety_score = self.safety_critic(features)
        
        return action_dist, value, safety_score
    
    def get_action(
        self, 
        state: torch.Tensor,
        deterministic: bool = False
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Sample action with safety constraints enforced
        
        Returns:
            action: Constrained action
            log_prob: Log probability of action
            safety_score: Safety score
        """
        action_dist, value, safety_score = self.forward(state)
        
        if deterministic:
            action = action_dist.mean
        else:
            action = action_dist.sample()
        
        log_prob = action_dist.log_prob(action).sum(dim=-1, keepdim=True)
        
        # Apply safety constraints
        action = self._apply_safety_constraints(action)
        
        return action, log_prob, safety_score
    
    def evaluate_actions(
        self,
        state: torch.Tensor,
        action: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Evaluate actions for training
        
        Returns:
            value, log_prob, entropy, safety_score
        """
        action_dist, value, safety_score = self.forward(state)
        
        log_prob = action_dist.log_prob(action).sum(dim=-1, keepdim=True)
        entropy = action_dist.entropy().sum(dim=-1, keepdim=True)
        
        return value, log_prob, entropy, safety_score
    
    def _apply_safety_constraints(self, action: torch.Tensor) -> torch.Tensor:
        """
        Enforce hard safety constraints on actions
        
        Action format: [phase, duration, cycle_length, ped_time, all_red]
        """
        constrained_action = action.clone()
        
        # Phase: discrete 0-7
        constrained_action[:, 0] = torch.clamp(
            torch.round(action[:, 0]), 0, 7
        )
        
        # Duration (green time): continuous with bounds
        constrained_action[:, 1] = torch.clamp(
            action[:, 1], self.min_green, self.max_green
        )
        
        # Cycle length: must be >= green + ped + all_red
        min_cycle = constrained_action[:, 1] + constrained_action[:, 3] + constrained_action[:, 4] + 10
        # Ensure max is also a Tensor for element-wise clamping
        max_cycle_tensor = torch.full_like(min_cycle, self.max_cycle)
        constrained_action[:, 2] = torch.clamp(
            action[:, 2], min_cycle, max_cycle_tensor
        )
        
        # Pedestrian time: minimum 7 seconds
        constrained_action[:, 3] = torch.clamp(
            action[:, 3], self.min_ped_time, 30.0
        )
        
        # All-red time: 2-5 seconds
        constrained_action[:, 4] = torch.clamp(
            action[:, 4], 2.0, 5.0
        )
        
        return constrained_action


class TrafficEnv(gym.Env):
    """
    Custom Gymnasium environment for traffic signal control
    
    State: Queue lengths, flows, speeds, phase info
    Action: Signal timing decisions
    Reward: Negative delay + throughput bonus - emissions
    """
    
    def __init__(
        self,
        num_intersections: int = 1,
        max_steps: int = 3600,  # 1 hour in seconds
        step_length: float = 1.0
    ):
        super(TrafficEnv, self).__init__()
        
        self.num_intersections = num_intersections
        self.max_steps = max_steps
        self.step_length = step_length
        self.current_step = 0
        
        # State: per intersection: [4 queues, 4 flows, 4 speeds, phase, phase_elapsed, hour, day_of_week, weather]
        # = 4 + 4 + 4 + 1 + 1 + 1 + 1 + 1 = 17 per intersection
        state_dim_per_intersection = 17
        self.observation_space = spaces.Box(
            low=0,
            high=1,
            shape=(num_intersections * state_dim_per_intersection,),
            dtype=np.float32
        )
        
        # Action: [phase, duration, cycle_length, ped_time, all_red] per intersection
        action_dim_per_intersection = 5
        self.action_space = spaces.Box(
            low=np.array([0, 5, 30, 7, 2] * num_intersections),
            high=np.array([7, 90, 180, 30, 5] * num_intersections),
            dtype=np.float32
        )
        
        # Internal state
        self.queues = np.zeros((num_intersections, 4))
        self.flows = np.zeros((num_intersections, 4))
        self.speeds = np.zeros((num_intersections, 4))
        self.current_phases = np.zeros(num_intersections, dtype=int)
        self.phase_elapsed = np.zeros(num_intersections)
        
        # Traffic demand patterns (hourly)
        self.base_demand = self._generate_demand_pattern()
    
    def reset(self, seed: Optional[int] = None, options: Optional[dict] = None):
        """Reset environment"""
        super().reset(seed=seed)
        
        self.current_step = 0
        self.queues = np.random.randint(0, 20, size=(self.num_intersections, 4)).astype(float)
        self.flows = np.random.uniform(200, 800, size=(self.num_intersections, 4))
        self.speeds = np.random.uniform(30, 60, size=(self.num_intersections, 4))
        self.current_phases = np.zeros(self.num_intersections, dtype=int)
        self.phase_elapsed = np.zeros(self.num_intersections)
        
        return self._get_observation(), {}
    
    def step(self, action: np.ndarray):
        """Execute one step"""
        # Parse action
        action = action.reshape(self.num_intersections, 5)
        
        # Apply signal control
        for i in range(self.num_intersections):
            phase, duration, cycle_length, ped_time, all_red = action[i]
            self._apply_signal(i, int(phase), duration, cycle_length, ped_time, all_red)
        
        # Update traffic state (simplified traffic dynamics)
        self._update_traffic_state()
        
        # Calculate reward
        reward = self._calculate_reward()
        
        # Check termination
        self.current_step += 1
        terminated = self.current_step >= self.max_steps
        truncated = False
        
        return self._get_observation(), reward, terminated, truncated, {}
    
    def _apply_signal(self, intersection_idx: int, phase: int, duration: float, 
                     cycle_length: float, ped_time: float, all_red: float):
        """Apply signal timing decision"""
        # Simplified: just update phase
        self.current_phases[intersection_idx] = phase
        self.phase_elapsed[intersection_idx] = 0
    
    def _update_traffic_state(self):
        """Update queues, flows based on simplified traffic dynamics"""
        # Get demand for current hour
        hour = (self.current_step // 3600) % 24
        demand_multiplier = self.base_demand[hour]
        
        for i in range(self.num_intersections):
            for approach in range(4):
                # Arrivals (Poisson-like)
                arrival_rate = self.flows[i, approach] * demand_multiplier / 3600
                arrivals = np.random.poisson(arrival_rate)
                
                # Departures (depends on green phase)
                phase = self.current_phases[i]
                is_green = (approach == phase or approach == (phase + 1) % 4)
                
                if is_green:
                    # Saturation flow ~1800 veh/hr = 0.5 veh/sec
                    departures = min(self.queues[i, approach], 
                                   np.random.poisson(0.5))
                else:
                    departures = 0
                
                # Update queue
                self.queues[i, approach] = max(0, self.queues[i, approach] + arrivals - departures)
                
                # Update speed (inversely related to queue)
                if self.queues[i, approach] > 50:
                    self.speeds[i, approach] = 20 + np.random.normal(0, 5)
                elif self.queues[i, approach] > 20:
                    self.speeds[i, approach] = 40 + np.random.normal(0, 5)
                else:
                    self.speeds[i, approach] = 55 + np.random.normal(0, 5)
                
                self.speeds[i, approach] = np.clip(self.speeds[i, approach], 0, 70)
    
    def _calculate_reward(self) -> float:
        """
        Calculate reward based on:
        - Total delay (negative)
        - Throughput (positive)
        - Queue balance (penalty for unbalanced queues)
        """
        # Total queue length (proxy for delay)
        total_queue = np.sum(self.queues)
        delay_penalty = -total_queue * 0.1
        
        # Throughput bonus (higher speeds = better flow)
        avg_speed = np.mean(self.speeds)
        throughput_bonus = avg_speed * 0.05
        
        # Queue balance penalty
        queue_variance = np.var(self.queues)
        balance_penalty = -queue_variance * 0.01
        
        reward = delay_penalty + throughput_bonus + balance_penalty
        
        return reward
    
    def _get_observation(self) -> np.ndarray:
        """Get current state observation (normalized)"""
        obs = []
        
        for i in range(self.num_intersections):
            # Normalize features
            queues_norm = self.queues[i] / 100.0  # Max queue ~100
            flows_norm = self.flows[i] / 2000.0  # Max flow ~2000
            speeds_norm = self.speeds[i] / 70.0  # Max speed ~70
            phase_norm = self.current_phases[i] / 7.0
            phase_elapsed_norm = self.phase_elapsed[i] / 90.0
            
            hour = (self.current_step // 3600) % 24
            hour_norm = hour / 24.0
            day_norm = ((self.current_step // 86400) % 7) / 7.0
            
            # Combine
            intersection_obs = np.concatenate([
                queues_norm,
                flows_norm,
                speeds_norm,
                [phase_norm, phase_elapsed_norm, hour_norm, day_norm, 1.0]  # 1.0 for weather (clear)
            ])
            
            obs.append(intersection_obs)
        
        return np.concatenate(obs).astype(np.float32)
    
    def _generate_demand_pattern(self) -> np.ndarray:
        """Generate realistic hourly demand pattern"""
        # Simplified demand curve
        demand = np.ones(24)
        
        # Morning peak (7-9 AM)
        demand[7:9] = 1.5
        
        # Evening peak (5-7 PM)
        demand[17:19] = 1.6
        
        # Night (10 PM - 6 AM)
        demand[22:24] = 0.3
        demand[0:6] = 0.3
        
        return demand


class PPOTrainer:
    """PPO trainer with safety constraints"""
    
    def __init__(
        self,
        policy: SafetyConstrainedPolicy,
        env: TrafficEnv,
        learning_rate: float = 3e-4,
        gamma: float = 0.99,
        gae_lambda: float = 0.95,
        clip_epsilon: float = 0.2,
        safety_penalty: float = 10.0
    ):
        self.policy = policy
        self.env = env
        self.optimizer = torch.optim.Adam(policy.parameters(), lr=learning_rate)
        
        self.gamma = gamma
        self.gae_lambda = gae_lambda
        self.clip_epsilon = clip_epsilon
        self.safety_penalty = safety_penalty
    
    def compute_gae(self, rewards, values, dones, next_value):
        """Compute Generalized Advantage Estimation"""
        advantages = []
        gae = 0
        
        for t in reversed(range(len(rewards))):
            if t == len(rewards) - 1:
                next_val = next_value
            else:
                next_val = values[t + 1]
            
            delta = rewards[t] + self.gamma * next_val * (1 - dones[t]) - values[t]
            gae = delta + self.gamma * self.gae_lambda * (1 - dones[t]) * gae
            advantages.insert(0, gae)
        
        return torch.tensor(advantages, dtype=torch.float32)
    
    def train_step(self, batch_size: int = 2048, n_epochs: int = 10):
        """Collect experience and update policy"""
        # Collect trajectories
        states, actions, rewards, dones, old_log_probs, values, safety_scores = [], [], [], [], [], [], []
        
        state, _ = self.env.reset()
        episode_reward = 0
        
        for _ in range(batch_size):
            state_tensor = torch.FloatTensor(state).unsqueeze(0)
            
            with torch.no_grad():
                action, log_prob, safety_score = self.policy.get_action(state_tensor)
                _, value, _ = self.policy.forward(state_tensor)
            
            next_state, reward, terminated, truncated, _ = self.env.step(action.cpu().numpy().flatten())
            done = terminated or truncated
            
            states.append(state)
            actions.append(action.cpu().numpy().flatten())
            rewards.append(reward)
            dones.append(done)
            old_log_probs.append(log_prob.cpu().item())
            values.append(value.cpu().item())
            safety_scores.append(safety_score.cpu().item())
            
            state = next_state
            episode_reward += reward
            
            if done:
                state, _ = self.env.reset()
        
        # Compute advantages
        states_tensor = torch.FloatTensor(np.array(states))
        actions_tensor = torch.FloatTensor(np.array(actions))
        old_log_probs_tensor = torch.FloatTensor(old_log_probs).unsqueeze(1)
        
        with torch.no_grad():
            next_value = self.policy.forward(torch.FloatTensor(state).unsqueeze(0))[1]
        
        advantages = self.compute_gae(rewards, values, dones, next_value.item())
        returns = advantages + torch.FloatTensor(values)
        
        # Normalize advantages
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
        
        # PPO update
        for epoch in range(n_epochs):
            # Evaluate current policy
            new_values, new_log_probs, entropy, new_safety_scores = self.policy.evaluate_actions(
                states_tensor, actions_tensor
            )
            
            # Policy loss (PPO clip objective)
            ratio = torch.exp(new_log_probs - old_log_probs_tensor)
            surr1 = ratio * advantages.unsqueeze(1)
            surr2 = torch.clamp(ratio, 1 - self.clip_epsilon, 1 + self.clip_epsilon) * advantages.unsqueeze(1)
            policy_loss = -torch.min(surr1, surr2).mean()
            
            # Value loss
            value_loss = F.mse_loss(new_values, returns.unsqueeze(1))
            
            # Safety loss (encourage high safety scores)
            safety_loss = -new_safety_scores.mean()
            
            # Entropy bonus (for exploration)
            entropy_bonus = -0.01 * entropy.mean()
            
            # Total loss
            loss = policy_loss + 0.5 * value_loss + self.safety_penalty * safety_loss + entropy_bonus
            
            # Update
            self.optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.policy.parameters(), 0.5)
            self.optimizer.step()
        
        return {
            'episode_reward': episode_reward / batch_size,
            'policy_loss': policy_loss.item(),
            'value_loss': value_loss.item(),
            'safety_loss': safety_loss.item(),
            'avg_safety_score': torch.FloatTensor(safety_scores).mean().item()
        }


if __name__ == "__main__":
    # Example usage
    env = TrafficEnv(num_intersections=1)
    policy = SafetyConstrainedPolicy(state_dim=17, hidden_dim=256, action_dim=5)
    
    print(f"Policy created with {sum(p.numel() for p in policy.parameters())} parameters")
    
    # Test
    state, _ = env.reset()
    state_tensor = torch.FloatTensor(state).unsqueeze(0)
    action, log_prob, safety_score = policy.get_action(state_tensor)
    
    print(f"State shape: {state.shape}")
    print(f"Action: {action.cpu().numpy()}")
    print(f"Safety score: {safety_score.item():.3f}")

