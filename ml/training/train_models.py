"""
Training script for Graph Predictor and RL Controller
Trains models in SUMO digital twin and registers in MLflow
"""
import os
import sys
import argparse
from datetime import datetime
import torch
import mlflow
import mlflow.pytorch
import numpy as np
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from ml.models.graph_predictor import GraphQueuePredictor, QueuePropagationLoss, create_training_batch
from ml.models.rl_controller import SafetyConstrainedPolicy, TrafficEnv, PPOTrainer
from digital_twin.sumo_simulator import SUMODigitalTwin, create_corridor_network
import structlog

logger = structlog.get_logger()


def train_graph_predictor(
    num_epochs: int = 50,
    batch_size: int = 32,
    learning_rate: float = 0.001,
    experiment_name: str = "graph-predictor-training"
):
    """Train Graph Neural Network for queue prediction"""
    logger.info("Starting graph predictor training", epochs=num_epochs)
    
    # Initialize MLflow
    mlflow.set_experiment(experiment_name)
    
    with mlflow.start_run(run_name=f"graph_predictor_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
        # Log parameters
        mlflow.log_param("model_type", "GNN")
        mlflow.log_param("num_epochs", num_epochs)
        mlflow.log_param("batch_size", batch_size)
        mlflow.log_param("learning_rate", learning_rate)
        mlflow.log_param("hidden_dim", 128)
        mlflow.log_param("num_layers", 3)
        
        # Create model
        model = GraphQueuePredictor(
            input_dim=16,
            hidden_dim=128,
            output_dim=4,
            num_layers=3
        )
        
        # Optimizer and loss
        optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
        criterion = QueuePropagationLoss()
        
        # Training loop (with synthetic data for now)
        logger.info("Training model...")
        
        for epoch in range(num_epochs):
            # Generate synthetic training batch
            # In production: load from SUMO simulation or historical data
            synthetic_batch = _generate_synthetic_corridor_data(batch_size)
            batch = create_training_batch(synthetic_batch)
            
            # Forward pass
            queue_pred, spillback_pred = model(batch)
            
            # Compute loss (simplified)
            target_queues = batch.y
            loss = torch.nn.functional.mse_loss(queue_pred, target_queues)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            # Log metrics
            if epoch % 10 == 0:
                logger.info(f"Epoch {epoch}/{num_epochs}", loss=loss.item())
                mlflow.log_metric("train_loss", loss.item(), step=epoch)
        
        # Save model
        model_path = "models/graph_predictor"
        os.makedirs(model_path, exist_ok=True)
        torch.save(model.state_dict(), f"{model_path}/model.pt")
        
        # Log model to MLflow
        mlflow.pytorch.log_model(model, "model")
        
        # Register model
        model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
        mlflow.register_model(model_uri, "graph_queue_predictor")
        
        logger.info("Graph predictor training completed", final_loss=loss.item())
        
        return model


def train_rl_controller(
    num_episodes: int = 100,
    steps_per_episode: int = 2048,
    learning_rate: float = 3e-4,
    experiment_name: str = "rl-controller-training"
):
    """Train Reinforcement Learning signal controller"""
    logger.info("Starting RL controller training", episodes=num_episodes)
    
    # Initialize MLflow
    mlflow.set_experiment(experiment_name)
    
    with mlflow.start_run(run_name=f"rl_controller_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
        # Log parameters
        mlflow.log_param("algorithm", "PPO")
        mlflow.log_param("num_episodes", num_episodes)
        mlflow.log_param("steps_per_episode", steps_per_episode)
        mlflow.log_param("learning_rate", learning_rate)
        mlflow.log_param("hidden_dim", 256)
        
        # Create environment
        env = TrafficEnv(num_intersections=1, max_steps=3600)
        
        # Create policy
        policy = SafetyConstrainedPolicy(
            state_dim=17,
            hidden_dim=256,
            action_dim=5,
            min_green=5.0,
            max_green=90.0,
            min_ped_time=7.0,
            max_cycle=180.0
        )
        
        # Create trainer
        trainer = PPOTrainer(
            policy=policy,
            env=env,
            learning_rate=learning_rate
        )
        
        # Training loop
        logger.info("Training RL controller...")
        
        best_reward = -float('inf')
        
        for episode in range(num_episodes):
            # Train for one episode
            metrics = trainer.train_step(batch_size=steps_per_episode, n_epochs=10)
            
            # Log metrics
            mlflow.log_metric("episode_reward", metrics['episode_reward'], step=episode)
            mlflow.log_metric("policy_loss", metrics['policy_loss'], step=episode)
            mlflow.log_metric("value_loss", metrics['value_loss'], step=episode)
            mlflow.log_metric("safety_score", metrics['avg_safety_score'], step=episode)
            
            # Save best model
            if metrics['episode_reward'] > best_reward:
                best_reward = metrics['episode_reward']
                model_path = "models/rl_controller"
                os.makedirs(model_path, exist_ok=True)
                torch.save(policy.state_dict(), f"{model_path}/best_model.pt")
            
            if episode % 10 == 0:
                logger.info(f"Episode {episode}/{num_episodes}",
                           reward=metrics['episode_reward'],
                           safety=metrics['avg_safety_score'])
        
        # Log final model
        mlflow.pytorch.log_model(policy, "model")
        
        # Register model
        model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
        mlflow.register_model(model_uri, "rl_signal_controller")
        
        logger.info("RL controller training completed", best_reward=best_reward)
        
        return policy


def _generate_synthetic_corridor_data(batch_size: int):
    """Generate synthetic training data"""
    samples = []
    
    for _ in range(batch_size):
        num_intersections = np.random.randint(2, 5)
        
        states = []
        targets = []
        
        for i in range(num_intersections):
            state = {
                'north_queue': np.random.randint(0, 50),
                'south_queue': np.random.randint(0, 50),
                'east_queue': np.random.randint(0, 50),
                'west_queue': np.random.randint(0, 50),
                'north_flow': np.random.uniform(200, 800),
                'south_flow': np.random.uniform(200, 800),
                'east_flow': np.random.uniform(200, 800),
                'west_flow': np.random.uniform(200, 800),
                'north_speed': np.random.uniform(20, 60),
                'south_speed': np.random.uniform(20, 60),
                'east_speed': np.random.uniform(20, 60),
                'west_speed': np.random.uniform(20, 60),
                'current_phase': np.random.randint(0, 8),
                'phase_elapsed': np.random.uniform(0, 90),
                'hour': np.random.randint(0, 24),
                'visibility': np.random.uniform(80, 100)
            }
            
            # Target: predicted queues after 5 minutes
            target = {
                'north_queue': state['north_queue'] + np.random.randint(-5, 10),
                'south_queue': state['south_queue'] + np.random.randint(-5, 10),
                'east_queue': state['east_queue'] + np.random.randint(-5, 10),
                'west_queue': state['west_queue'] + np.random.randint(-5, 10),
            }
            
            states.append(state)
            targets.append(target)
        
        samples.append({
            'states': states,
            'targets': targets
        })
    
    return samples


def main():
    parser = argparse.ArgumentParser(description="Train Traffic Control Models")
    parser.add_argument('--model', type=str, choices=['graph', 'rl', 'both'], default='both',
                       help='Which model to train')
    parser.add_argument('--epochs', type=int, default=50, help='Number of epochs for graph model')
    parser.add_argument('--episodes', type=int, default=100, help='Number of episodes for RL')
    parser.add_argument('--mlflow-uri', type=str, default='http://localhost:5000',
                       help='MLflow tracking URI')
    
    args = parser.parse_args()
    
    # Configure MLflow
    mlflow.set_tracking_uri(args.mlflow_uri)
    
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║  Smart Traffic Corridor - Model Training                    ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    
    if args.model in ['graph', 'both']:
        print("Training Graph Queue Predictor...")
        train_graph_predictor(num_epochs=args.epochs)
        print("✓ Graph predictor trained")
        print()
    
    if args.model in ['rl', 'both']:
        print("Training RL Signal Controller...")
        train_rl_controller(num_episodes=args.episodes)
        print("✓ RL controller trained")
        print()
    
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║  Training Complete!                                          ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    print("Models registered in MLflow:")
    print(f"  • MLflow UI: {args.mlflow_uri}")
    print()
    print("Next steps:")
    print("  1. Evaluate models: python ml/evaluation/evaluate.py")
    print("  2. Promote to production: Use MLflow UI or API")
    print("  3. Deploy: docker-compose -f docker-compose-full.yml up")
    print()


if __name__ == "__main__":
    main()

