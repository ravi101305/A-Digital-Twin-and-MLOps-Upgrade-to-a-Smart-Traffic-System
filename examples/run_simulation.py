"""
Example: Run a traffic corridor simulation locally
No Docker required - just Python
"""
import sys
from pathlib import Path
import numpy as np
import json
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("╔══════════════════════════════════════════════════════════════╗")
print("║  Traffic Corridor Simulation (Local)                        ║")
print("╚══════════════════════════════════════════════════════════════╝")
print()

# Simple traffic environment (no SUMO required)
class SimpleTrafficCorridor:
    """Simplified traffic simulator for local testing"""
    
    def __init__(self, num_intersections=4, duration=3600):
        self.num_intersections = num_intersections
        self.duration = duration
        self.time_step = 0
        
        # Initialize state
        self.queues = np.random.randint(10, 30, (num_intersections, 4))
        self.flows = np.random.uniform(400, 800, (num_intersections, 4))
        self.speeds = np.random.uniform(40, 60, (num_intersections, 4))
        
        print(f"Created corridor with {num_intersections} intersections")
        print(f"Simulation duration: {duration} seconds")
    
    def get_observations(self):
        """Get current state of all intersections"""
        observations = {}
        
        for i in range(self.num_intersections):
            observations[f'INT_{i+1}'] = {
                'intersection_id': f'INT_{i+1}',
                'timestamp': datetime.now(),
                'north_queue': int(self.queues[i, 0]),
                'south_queue': int(self.queues[i, 1]),
                'east_queue': int(self.queues[i, 2]),
                'west_queue': int(self.queues[i, 3]),
                'north_flow': float(self.flows[i, 0]),
                'south_flow': float(self.flows[i, 1]),
                'east_flow': float(self.flows[i, 2]),
                'west_flow': float(self.flows[i, 3]),
                'north_speed': float(self.speeds[i, 0]),
                'south_speed': float(self.speeds[i, 1]),
                'east_speed': float(self.speeds[i, 2]),
                'west_speed': float(self.speeds[i, 3]),
                'current_phase': 0,
                'phase_elapsed': self.time_step % 60
            }
        
        return observations
    
    def step(self, actions):
        """Execute one simulation step"""
        # Simple traffic dynamics
        for i in range(self.num_intersections):
            for j in range(4):
                # Arrivals
                arrival_rate = self.flows[i, j] / 3600
                arrivals = np.random.poisson(arrival_rate)
                
                # Departures (simplified)
                if actions and f'INT_{i+1}' in actions:
                    phase = actions[f'INT_{i+1}'].get('phase', 0)
                    is_green = (j == phase or j == (phase + 1) % 4)
                    departures = min(self.queues[i, j], np.random.poisson(0.5)) if is_green else 0
                else:
                    departures = 0
                
                # Update queue
                self.queues[i, j] = max(0, self.queues[i, j] + arrivals - departures)
                
                # Update speed
                if self.queues[i, j] > 40:
                    self.speeds[i, j] = max(20, self.speeds[i, j] - 1)
                else:
                    self.speeds[i, j] = min(60, self.speeds[i, j] + 0.5)
        
        self.time_step += 1
        
        return self.get_observations()
    
    def get_metrics(self):
        """Calculate performance metrics"""
        return {
            'avg_queue': float(np.mean(self.queues)),
            'max_queue': float(np.max(self.queues)),
            'avg_speed': float(np.mean(self.speeds)),
            'total_vehicles': float(np.sum(self.queues)),
            'throughput': float(np.mean(self.flows))
        }


def fixed_timing_controller(observations):
    """Simple fixed-timing controller"""
    actions = {}
    for intersection_id, obs in observations.items():
        # Switch phase every 60 seconds
        phase = (obs['phase_elapsed'] // 60) % 4
        actions[intersection_id] = {
            'phase': phase,
            'duration': 45,
            'cycle_length': 120
        }
    return actions


def webster_controller(observations):
    """Webster's method - adaptive to traffic"""
    actions = {}
    for intersection_id, obs in observations.items():
        # Calculate total queue
        total_queue = (obs['north_queue'] + obs['south_queue'] + 
                      obs['east_queue'] + obs['west_queue'])
        
        # Determine which approach has most vehicles
        queues = [obs['north_queue'], obs['south_queue'], 
                 obs['east_queue'], obs['west_queue']]
        max_phase = queues.index(max(queues))
        
        # Duration based on queue length
        duration = min(90, max(30, total_queue * 0.8))
        
        actions[intersection_id] = {
            'phase': max_phase,
            'duration': duration,
            'cycle_length': 120
        }
    return actions


def run_simulation(controller, controller_name, duration=1800):
    """Run simulation with a controller"""
    print(f"\n{'='*60}")
    print(f"Running simulation: {controller_name}")
    print(f"{'='*60}")
    
    # Create corridor
    corridor = SimpleTrafficCorridor(num_intersections=4, duration=duration)
    
    # Storage for results
    trajectory = []
    metrics_history = []
    
    # Simulation loop
    steps = duration
    print(f"Simulating {steps} time steps...")
    
    for step in range(steps):
        # Get observations
        obs = corridor.get_observations()
        
        # Get controller action
        actions = controller(obs)
        
        # Execute step
        next_obs = corridor.step(actions)
        
        # Store trajectory
        trajectory.append({
            'step': step,
            'observation': obs,
            'action': actions
        })
        
        # Collect metrics every 60 steps
        if step % 60 == 0:
            metrics = corridor.get_metrics()
            metrics['step'] = step
            metrics_history.append(metrics)
            
            if step % 300 == 0:  # Print every 5 minutes
                print(f"  Step {step}/{steps} - "
                      f"Avg Queue: {metrics['avg_queue']:.1f}, "
                      f"Avg Speed: {metrics['avg_speed']:.1f} km/h")
    
    # Final metrics
    final_metrics = corridor.get_metrics()
    
    print(f"\n✓ Simulation complete")
    print(f"  Average queue length: {final_metrics['avg_queue']:.1f} vehicles")
    print(f"  Maximum queue length: {final_metrics['max_queue']:.1f} vehicles")
    print(f"  Average speed: {final_metrics['avg_speed']:.1f} km/h")
    
    return trajectory, metrics_history, final_metrics


def main():
    """Run multiple simulations and compare"""
    
    results_dir = project_root / 'results' / 'simulations'
    results_dir.mkdir(parents=True, exist_ok=True)
    
    print("Running corridor simulations with different controllers...")
    print()
    
    # Run with different controllers
    controllers = [
        (fixed_timing_controller, "Fixed Timing"),
        (webster_controller, "Webster's Method")
    ]
    
    all_results = {}
    
    for controller, name in controllers:
        trajectory, history, metrics = run_simulation(controller, name, duration=1800)
        
        all_results[name] = {
            'final_metrics': metrics,
            'metrics_history': history,
            'trajectory_length': len(trajectory)
        }
    
    # Save results
    results_file = results_dir / f'simulation_results_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    
    # Convert numpy types to Python types for JSON serialization
    def convert_types(obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {k: convert_types(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_types(i) for i in obj]
        return obj
    
    all_results = convert_types(all_results)
    
    with open(results_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    
    print(f"\n{'='*60}")
    print("Comparison Summary")
    print(f"{'='*60}")
    print()
    
    for name, result in all_results.items():
        metrics = result['final_metrics']
        print(f"{name}:")
        print(f"  Avg Queue:  {metrics['avg_queue']:.1f} vehicles")
        print(f"  Max Queue:  {metrics['max_queue']:.1f} vehicles")
        print(f"  Avg Speed:  {metrics['avg_speed']:.1f} km/h")
        print(f"  Throughput: {metrics['throughput']:.1f} veh/h")
        print()
    
    print(f"✓ Results saved to: {results_file}")
    print()
    print("Next steps:")
    print("  • View detailed results in results/simulations/")
    print("  • Train RL model: python ml/training/train_models_local.py")
    print("  • Compare with RL: Add RL controller to this script")
    print()


if __name__ == "__main__":
    main()

