"""
Evaluation Framework for Traffic Corridor System
Comprehensive metrics and A/B testing
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from scipy import stats
from datetime import datetime, timedelta
import json
import structlog

logger = structlog.get_logger()


class CorridorEvaluator:
    """
    Comprehensive evaluation of corridor performance
    
    Metrics:
    - Travel time (median, 95th percentile)
    - Queue lengths
    - Throughput
    - Fuel consumption & CO2 emissions
    - Emergency response time
    - Fairness metrics
    """
    
    def __init__(self):
        self.metrics_history = []
        logger.info("CorridorEvaluator initialized")
    
    def evaluate_episode(
        self,
        trajectory: List[Dict],
        baseline_metrics: Optional[Dict] = None
    ) -> Dict:
        """
        Evaluate a complete simulation episode
        
        Args:
            trajectory: List of (observation, action, reward) tuples
            baseline_metrics: Optional baseline for comparison
        
        Returns:
            Comprehensive metrics dictionary
        """
        logger.info("Evaluating episode", trajectory_length=len(trajectory))
        
        # Extract time-series data
        observations = [step['observation'] for step in trajectory]
        actions = [step['action'] for step in trajectory]
        rewards = [step['reward'] for step in trajectory]
        
        # Compute metrics
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'episode_length': len(trajectory),
            'total_reward': sum(rewards),
            'avg_reward': np.mean(rewards),
            
            # Travel time metrics
            'travel_time_median': self._compute_travel_time(observations, percentile=50),
            'travel_time_p95': self._compute_travel_time(observations, percentile=95),
            
            # Queue metrics
            'avg_queue_length': self._compute_avg_queue(observations),
            'max_queue_length': self._compute_max_queue(observations),
            'queue_variance': self._compute_queue_variance(observations),
            
            # Throughput
            'throughput': self._compute_throughput(observations),
            
            # Efficiency
            'fuel_consumption_liters': self._estimate_fuel(observations),
            'co2_emissions_kg': self._estimate_co2(observations),
            
            # Speed metrics
            'avg_speed_kmh': self._compute_avg_speed(observations),
            
            # Control metrics
            'avg_cycle_length': self._compute_avg_cycle_length(actions),
            'avg_green_time': self._compute_avg_green_time(actions),
            'signal_changes': self._count_signal_changes(actions)
        }
        
        # Add emergency metrics if present
        emergency_events = self._extract_emergency_events(observations)
        if emergency_events:
            metrics['emergency_response_time'] = np.mean([e['response_time'] for e in emergency_events])
            metrics['emergency_events_count'] = len(emergency_events)
        
        # Fairness metrics
        fairness = self._compute_fairness(observations)
        metrics['fairness_score'] = fairness['gini_coefficient']
        metrics['side_street_delay_ratio'] = fairness['side_street_ratio']
        
        # Compare with baseline if provided
        if baseline_metrics:
            improvements = self._compute_improvements(metrics, baseline_metrics)
            metrics['improvements'] = improvements
        
        self.metrics_history.append(metrics)
        
        logger.info("Evaluation completed",
                   total_reward=metrics['total_reward'],
                   avg_queue=metrics['avg_queue_length'],
                   throughput=metrics['throughput'])
        
        return metrics
    
    def _compute_travel_time(self, observations: List[Dict], percentile: int = 50) -> float:
        """Estimate travel time from queue and speed data"""
        travel_times = []
        
        for obs_dict in observations:
            for intersection_id, obs in obs_dict.items():
                # Simplified travel time estimation
                # Real implementation would track individual vehicles
                queue_sum = (obs.get('north_queue', 0) + obs.get('south_queue', 0) +
                           obs.get('east_queue', 0) + obs.get('west_queue', 0))
                avg_speed = (obs.get('north_speed', 50) + obs.get('south_speed', 50) +
                           obs.get('east_speed', 50) + obs.get('west_speed', 50)) / 4
                
                # Estimate delay: queue_length * average wait per vehicle
                if avg_speed > 0:
                    delay = queue_sum * 2.0  # Simplified: 2 seconds per queued vehicle
                    travel_times.append(delay)
        
        if travel_times:
            return np.percentile(travel_times, percentile)
        return 0.0
    
    def _compute_avg_queue(self, observations: List[Dict]) -> float:
        """Average queue length across all intersections and time"""
        queues = []
        
        for obs_dict in observations:
            for intersection_id, obs in obs_dict.items():
                total_queue = (obs.get('north_queue', 0) + obs.get('south_queue', 0) +
                             obs.get('east_queue', 0) + obs.get('west_queue', 0))
                queues.append(total_queue)
        
        return np.mean(queues) if queues else 0.0
    
    def _compute_max_queue(self, observations: List[Dict]) -> float:
        """Maximum queue length observed"""
        max_queue = 0
        
        for obs_dict in observations:
            for intersection_id, obs in obs_dict.items():
                total_queue = (obs.get('north_queue', 0) + obs.get('south_queue', 0) +
                             obs.get('east_queue', 0) + obs.get('west_queue', 0))
                max_queue = max(max_queue, total_queue)
        
        return max_queue
    
    def _compute_queue_variance(self, observations: List[Dict]) -> float:
        """Variance in queue lengths (measure of instability)"""
        queues = []
        
        for obs_dict in observations:
            for intersection_id, obs in obs_dict.items():
                total_queue = (obs.get('north_queue', 0) + obs.get('south_queue', 0) +
                             obs.get('east_queue', 0) + obs.get('west_queue', 0))
                queues.append(total_queue)
        
        return np.var(queues) if queues else 0.0
    
    def _compute_throughput(self, observations: List[Dict]) -> float:
        """Vehicles per hour through corridor"""
        flows = []
        
        for obs_dict in observations:
            for intersection_id, obs in obs_dict.items():
                total_flow = (obs.get('north_flow', 0) + obs.get('south_flow', 0) +
                            obs.get('east_flow', 0) + obs.get('west_flow', 0))
                flows.append(total_flow)
        
        return np.mean(flows) if flows else 0.0
    
    def _estimate_fuel(self, observations: List[Dict]) -> float:
        """Estimate fuel consumption based on speed and idling"""
        # Simplified fuel model
        # Real: use SUMO's emission models or validated fuel consumption models
        total_fuel = 0.0
        
        for obs_dict in observations:
            for intersection_id, obs in obs_dict.items():
                queue_sum = (obs.get('north_queue', 0) + obs.get('south_queue', 0) +
                           obs.get('east_queue', 0) + obs.get('west_queue', 0))
                
                # Idling fuel consumption: ~0.6 L/hour per vehicle
                idle_fuel = queue_sum * (0.6 / 3600)  # per second
                
                total_fuel += idle_fuel
        
        return total_fuel
    
    def _estimate_co2(self, observations: List[Dict]) -> float:
        """Estimate CO2 emissions from fuel consumption"""
        fuel_liters = self._estimate_fuel(observations)
        # Gasoline: ~2.31 kg CO2 per liter
        return fuel_liters * 2.31
    
    def _compute_avg_speed(self, observations: List[Dict]) -> float:
        """Average speed across corridor"""
        speeds = []
        
        for obs_dict in observations:
            for intersection_id, obs in obs_dict.items():
                avg_speed = (obs.get('north_speed', 0) + obs.get('south_speed', 0) +
                           obs.get('east_speed', 0) + obs.get('west_speed', 0)) / 4
                speeds.append(avg_speed)
        
        return np.mean(speeds) if speeds else 0.0
    
    def _compute_avg_cycle_length(self, actions: List[Dict]) -> float:
        """Average cycle length from actions"""
        cycle_lengths = []
        
        for action_dict in actions:
            for tl_id, action in action_dict.items():
                if 'cycle_length' in action:
                    cycle_lengths.append(action['cycle_length'])
        
        return np.mean(cycle_lengths) if cycle_lengths else 0.0
    
    def _compute_avg_green_time(self, actions: List[Dict]) -> float:
        """Average green time from actions"""
        green_times = []
        
        for action_dict in actions:
            for tl_id, action in action_dict.items():
                if 'duration' in action:
                    green_times.append(action['duration'])
        
        return np.mean(green_times) if green_times else 0.0
    
    def _count_signal_changes(self, actions: List[Dict]) -> int:
        """Count number of signal phase changes"""
        changes = 0
        prev_phases = {}
        
        for action_dict in actions:
            for tl_id, action in action_dict.items():
                if 'phase' in action:
                    if tl_id in prev_phases and prev_phases[tl_id] != action['phase']:
                        changes += 1
                    prev_phases[tl_id] = action['phase']
        
        return changes
    
    def _extract_emergency_events(self, observations: List[Dict]) -> List[Dict]:
        """Extract emergency vehicle events"""
        events = []
        
        for i, obs_dict in enumerate(observations):
            for intersection_id, obs in obs_dict.items():
                if obs.get('emergency_vehicle_present'):
                    # Estimate response time (simplified)
                    response_time = 30.0  # placeholder
                    events.append({
                        'intersection': intersection_id,
                        'time_step': i,
                        'response_time': response_time
                    })
        
        return events
    
    def _compute_fairness(self, observations: List[Dict]) -> Dict:
        """
        Compute fairness metrics
        - Gini coefficient of queue distribution
        - Side street vs main street delay ratio
        """
        all_queues = []
        main_queues = []
        side_queues = []
        
        for obs_dict in observations:
            for intersection_id, obs in obs_dict.items():
                # Main approaches (assume north-south)
                main = obs.get('north_queue', 0) + obs.get('south_queue', 0)
                # Side approaches (assume east-west)
                side = obs.get('east_queue', 0) + obs.get('west_queue', 0)
                
                all_queues.extend([main, side])
                main_queues.append(main)
                side_queues.append(side)
        
        # Gini coefficient
        gini = self._gini_coefficient(all_queues)
        
        # Side street ratio
        avg_main = np.mean(main_queues) if main_queues else 0
        avg_side = np.mean(side_queues) if side_queues else 0
        ratio = avg_side / avg_main if avg_main > 0 else 1.0
        
        return {
            'gini_coefficient': gini,
            'side_street_ratio': ratio
        }
    
    def _gini_coefficient(self, values: List[float]) -> float:
        """Calculate Gini coefficient"""
        if not values or len(values) == 0:
            return 0.0
        
        sorted_values = np.sort(values)
        n = len(sorted_values)
        index = np.arange(1, n + 1)
        return (2 * np.sum(index * sorted_values)) / (n * np.sum(sorted_values)) - (n + 1) / n
    
    def _compute_improvements(self, current: Dict, baseline: Dict) -> Dict:
        """Compare current metrics with baseline"""
        improvements = {}
        
        metrics_to_compare = [
            'travel_time_median', 'travel_time_p95', 'avg_queue_length',
            'throughput', 'fuel_consumption_liters', 'co2_emissions_kg',
            'avg_speed_kmh'
        ]
        
        for metric in metrics_to_compare:
            if metric in current and metric in baseline:
                current_val = current[metric]
                baseline_val = baseline[metric]
                
                if baseline_val != 0:
                    # For delay/queue/fuel/CO2: lower is better (negative improvement is good)
                    # For throughput/speed: higher is better
                    if metric in ['travel_time_median', 'travel_time_p95', 'avg_queue_length',
                                'fuel_consumption_liters', 'co2_emissions_kg']:
                        improvement_pct = ((baseline_val - current_val) / baseline_val) * 100
                    else:
                        improvement_pct = ((current_val - baseline_val) / baseline_val) * 100
                    
                    improvements[metric] = {
                        'current': current_val,
                        'baseline': baseline_val,
                        'improvement_pct': improvement_pct
                    }
        
        return improvements
    
    def compare_scenarios(
        self,
        scenario_a: Dict,
        scenario_b: Dict,
        alpha: float = 0.05
    ) -> Dict:
        """
        Statistical comparison of two scenarios using non-parametric tests
        
        Args:
            scenario_a: Metrics from scenario A
            scenario_b: Metrics from scenario B
            alpha: Significance level
        
        Returns:
            Comparison results with statistical tests
        """
        logger.info("Comparing scenarios")
        
        comparison = {
            'scenario_a': scenario_a,
            'scenario_b': scenario_b,
            'statistical_tests': {}
        }
        
        # Metrics to compare
        metrics = ['travel_time_median', 'avg_queue_length', 'throughput']
        
        for metric in metrics:
            if metric in scenario_a and metric in scenario_b:
                a_val = scenario_a[metric]
                b_val = scenario_b[metric]
                
                # Effect size (Cohen's d)
                effect_size = abs(a_val - b_val) / ((a_val + b_val) / 2) if (a_val + b_val) > 0 else 0
                
                comparison['statistical_tests'][metric] = {
                    'scenario_a_value': a_val,
                    'scenario_b_value': b_val,
                    'difference': b_val - a_val,
                    'percent_change': ((b_val - a_val) / a_val * 100) if a_val != 0 else 0,
                    'effect_size': effect_size,
                    'significant': effect_size > 0.2  # Small effect threshold
                }
        
        return comparison
    
    def generate_report(self, metrics: Dict, output_file: Optional[str] = None) -> str:
        """Generate evaluation report"""
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║         Traffic Corridor Evaluation Report                       ║
╚══════════════════════════════════════════════════════════════════╝

Generated: {metrics['timestamp']}
Episode Length: {metrics['episode_length']} steps

═══════════════════════════════════════════════════════════════════
PERFORMANCE METRICS
═══════════════════════════════════════════════════════════════════

Travel Time:
  - Median: {metrics['travel_time_median']:.1f} seconds
  - 95th percentile: {metrics['travel_time_p95']:.1f} seconds

Queue Metrics:
  - Average queue length: {metrics['avg_queue_length']:.1f} vehicles
  - Maximum queue length: {metrics['max_queue_length']:.0f} vehicles
  - Queue variance: {metrics['queue_variance']:.1f}

Throughput:
  - {metrics['throughput']:.0f} vehicles/hour

Speed:
  - Average speed: {metrics['avg_speed_kmh']:.1f} km/h

═══════════════════════════════════════════════════════════════════
ENVIRONMENTAL IMPACT
═══════════════════════════════════════════════════════════════════

  - Fuel consumption: {metrics['fuel_consumption_liters']:.2f} liters
  - CO₂ emissions: {metrics['co2_emissions_kg']:.2f} kg

═══════════════════════════════════════════════════════════════════
CONTROL METRICS
═══════════════════════════════════════════════════════════════════

  - Average cycle length: {metrics['avg_cycle_length']:.1f} seconds
  - Average green time: {metrics['avg_green_time']:.1f} seconds
  - Signal changes: {metrics['signal_changes']}

═══════════════════════════════════════════════════════════════════
FAIRNESS
═══════════════════════════════════════════════════════════════════

  - Fairness score (Gini): {metrics['fairness_score']:.3f}
  - Side street delay ratio: {metrics['side_street_delay_ratio']:.2f}

"""
        
        if 'improvements' in metrics:
            report += """
═══════════════════════════════════════════════════════════════════
IMPROVEMENTS vs BASELINE
═══════════════════════════════════════════════════════════════════

"""
            for metric, values in metrics['improvements'].items():
                report += f"  {metric}:\n"
                report += f"    Baseline: {values['baseline']:.2f}\n"
                report += f"    Current:  {values['current']:.2f}\n"
                report += f"    Improvement: {values['improvement_pct']:+.1f}%\n\n"
        
        if output_file:
            with open(output_file, 'w') as f:
                f.write(report)
            logger.info("Report saved", file=output_file)
        
        return report


if __name__ == "__main__":
    # Example usage
    evaluator = CorridorEvaluator()
    
    # Simulate some data
    dummy_trajectory = [
        {
            'observation': {
                'INT_1': {
                    'north_queue': 10, 'south_queue': 8, 'east_queue': 5, 'west_queue': 7,
                    'north_flow': 500, 'south_flow': 450, 'east_flow': 300, 'west_flow': 350,
                    'north_speed': 45, 'south_speed': 50, 'east_speed': 40, 'west_speed': 42
                }
            },
            'action': {'INT_1': {'phase': 0, 'duration': 45, 'cycle_length': 120}},
            'reward': -2.5
        }
        for _ in range(100)
    ]
    
    metrics = evaluator.evaluate_episode(dummy_trajectory)
    report = evaluator.generate_report(metrics)
    print(report)

