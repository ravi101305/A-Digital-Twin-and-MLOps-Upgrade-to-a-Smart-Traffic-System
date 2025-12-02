"""
SUMO Digital Twin Integration
Microscopic traffic simulation for training and evaluation
"""
import os
import sys
import subprocess
from typing import Dict, List, Tuple, Optional
import numpy as np
import xml.etree.ElementTree as ET
from datetime import datetime
import structlog

# Try to import SUMO TraCI
try:
    if 'SUMO_HOME' in os.environ:
        tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
        sys.path.append(tools)
    import traci
    import sumolib
    SUMO_AVAILABLE = True
except ImportError:
    SUMO_AVAILABLE = False
    print("Warning: SUMO not available. Install SUMO and set SUMO_HOME environment variable.")

logger = structlog.get_logger()


class SUMODigitalTwin:
    """
    Digital Twin using SUMO microscopic simulator
    
    Provides:
    - Realistic traffic simulation
    - Corridor-level modeling
    - Training data generation
    - Policy evaluation
    """
    
    def __init__(
        self,
        network_file: str,
        route_file: str,
        config_file: Optional[str] = None,
        gui: bool = False,
        step_length: float = 1.0,
        random_seed: int = 42
    ):
        if not SUMO_AVAILABLE:
            raise RuntimeError("SUMO is not available. Please install SUMO.")
        
        self.network_file = network_file
        self.route_file = route_file
        self.config_file = config_file
        self.gui = gui
        self.step_length = step_length
        self.random_seed = random_seed
        
        self.sumo_binary = sumolib.checkBinary('sumo-gui' if gui else 'sumo')
        self.traci_connection = None
        self.step_count = 0
        
        # Load network
        self.network = sumolib.net.readNet(network_file)
        self.traffic_lights = []
        
        logger.info("SUMODigitalTwin initialized",
                   network=network_file,
                   route=route_file,
                   gui=gui)
    
    def start(self, port: Optional[int] = None):
        """Start SUMO simulation"""
        sumo_cmd = [
            self.sumo_binary,
            '--net-file', self.network_file,
            '--route-files', self.route_file,
            '--step-length', str(self.step_length),
            '--seed', str(self.random_seed),
            '--no-warnings', 'true',
            '--no-step-log', 'true',
            '--time-to-teleport', '-1',  # Disable teleporting
            '--waiting-time-memory', '1000'
        ]
        
        if self.config_file:
            sumo_cmd = [self.sumo_binary, '-c', self.config_file]
        
        if port:
            sumo_cmd.extend(['--remote-port', str(port)])
        
        logger.info("Starting SUMO", command=' '.join(sumo_cmd))
        
        traci.start(sumo_cmd)
        self.traci_connection = traci
        self.step_count = 0
        
        # Get traffic light IDs
        self.traffic_lights = list(traci.trafficlight.getIDList())
        
        logger.info("SUMO started", 
                   traffic_lights=len(self.traffic_lights),
                   vehicles=traci.vehicle.getIDCount())
    
    def stop(self):
        """Stop SUMO simulation"""
        if self.traci_connection:
            traci.close()
            self.traci_connection = None
            logger.info("SUMO stopped", total_steps=self.step_count)
    
    def step(self, action: Optional[Dict[str, Dict]] = None) -> Dict:
        """
        Execute one simulation step
        
        Args:
            action: Dict mapping traffic_light_id -> signal control
                   {'tl_id': {'phase': 0, 'duration': 30}}
        
        Returns:
            observations: Current state of all intersections
        """
        # Apply actions
        if action:
            for tl_id, control in action.items():
                self._apply_signal_control(tl_id, control)
        
        # Simulation step
        traci.simulationStep()
        self.step_count += 1
        
        # Collect observations
        observations = self._get_observations()
        
        return observations
    
    def _apply_signal_control(self, tl_id: str, control: Dict):
        """Apply signal control to traffic light"""
        if 'phase' in control:
            phase_index = int(control['phase'])
            traci.trafficlight.setPhase(tl_id, phase_index)
        
        if 'duration' in control:
            duration = control['duration']
            traci.trafficlight.setPhaseDuration(tl_id, duration)
    
    def _get_observations(self) -> Dict[str, Dict]:
        """Get current state observations for all intersections"""
        observations = {}
        
        for tl_id in self.traffic_lights:
            # Get controlled lanes
            controlled_lanes = traci.trafficlight.getControlledLanes(tl_id)
            
            # Get incoming links (approaches)
            incoming_links = self._get_incoming_links(tl_id)
            
            # Measure queue lengths and flows
            queues = {'north': 0, 'south': 0, 'east': 0, 'west': 0}
            flows = {'north': 0.0, 'south': 0.0, 'east': 0.0, 'west': 0.0}
            speeds = {'north': 0.0, 'south': 0.0, 'east': 0.0, 'west': 0.0}
            
            for lane_id in controlled_lanes:
                try:
                    # Queue (waiting vehicles)
                    queue = traci.lane.getLastStepHaltingNumber(lane_id)
                    
                    # Flow (vehicles passed)
                    flow = traci.lane.getLastStepVehicleNumber(lane_id)
                    
                    # Average speed
                    speed = traci.lane.getLastStepMeanSpeed(lane_id) * 3.6  # m/s to km/h
                    
                    # Map to approach direction (simplified)
                    direction = self._lane_to_direction(lane_id, tl_id)
                    queues[direction] += queue
                    flows[direction] += flow
                    if flow > 0:
                        speeds[direction] = speed
                    
                except Exception as e:
                    logger.warning("Failed to get lane data", lane=lane_id, error=str(e))
            
            # Current phase info
            current_phase = traci.trafficlight.getPhase(tl_id)
            phase_duration = traci.trafficlight.getPhaseDuration(tl_id)
            next_switch = traci.trafficlight.getNextSwitch(tl_id)
            phase_elapsed = phase_duration - (next_switch - traci.simulation.getTime())
            
            observations[tl_id] = {
                'timestamp': datetime.now(),
                'sim_time': traci.simulation.getTime(),
                'north_queue': queues['north'],
                'south_queue': queues['south'],
                'east_queue': queues['east'],
                'west_queue': queues['west'],
                'north_flow': flows['north'],
                'south_flow': flows['south'],
                'east_flow': flows['east'],
                'west_flow': flows['west'],
                'north_speed': speeds['north'],
                'south_speed': speeds['south'],
                'east_speed': speeds['east'],
                'west_speed': speeds['west'],
                'current_phase': current_phase,
                'phase_elapsed': phase_elapsed,
                'weather': 'Clear',
                'visibility': 100.0
            }
        
        return observations
    
    def _get_incoming_links(self, tl_id: str) -> List[str]:
        """Get incoming edges to traffic light"""
        tl_node = self.network.getNode(tl_id)
        if tl_node:
            return [edge.getID() for edge in tl_node.getIncoming()]
        return []
    
    def _lane_to_direction(self, lane_id: str, tl_id: str) -> str:
        """Map lane to cardinal direction (simplified)"""
        # This is simplified - in practice, use network geometry
        if '_0' in lane_id or '_1' in lane_id:
            return 'north'
        elif '_2' in lane_id or '_3' in lane_id:
            return 'south'
        elif '_4' in lane_id or '_5' in lane_id:
            return 'east'
        else:
            return 'west'
    
    def get_performance_metrics(self) -> Dict:
        """Calculate performance metrics"""
        # Total vehicles
        vehicle_ids = traci.vehicle.getIDList()
        num_vehicles = len(vehicle_ids)
        
        # Travel times and waiting times
        total_travel_time = 0
        total_waiting_time = 0
        total_speed = 0
        
        for veh_id in vehicle_ids:
            try:
                waiting_time = traci.vehicle.getWaitingTime(veh_id)
                speed = traci.vehicle.getSpeed(veh_id)
                
                total_waiting_time += waiting_time
                total_speed += speed
            except:
                pass
        
        avg_waiting_time = total_waiting_time / num_vehicles if num_vehicles > 0 else 0
        avg_speed = (total_speed / num_vehicles) * 3.6 if num_vehicles > 0 else 0  # m/s to km/h
        
        # Throughput (vehicles that completed trip)
        arrived_vehicles = traci.simulation.getArrivedNumber()
        
        # Emissions (if available)
        total_co2 = 0
        total_fuel = 0
        
        for veh_id in vehicle_ids:
            try:
                co2 = traci.vehicle.getCO2Emission(veh_id)
                fuel = traci.vehicle.getFuelConsumption(veh_id)
                total_co2 += co2
                total_fuel += fuel
            except:
                pass
        
        return {
            'simulation_time': traci.simulation.getTime(),
            'num_vehicles': num_vehicles,
            'arrived_vehicles': arrived_vehicles,
            'avg_waiting_time': avg_waiting_time,
            'avg_speed': avg_speed,
            'total_co2_mg': total_co2,
            'total_fuel_ml': total_fuel,
            'throughput': arrived_vehicles / (traci.simulation.getTime() / 3600) if traci.simulation.getTime() > 0 else 0
        }
    
    def run_episode(
        self,
        controller,
        duration: int = 3600,
        log_interval: int = 60
    ) -> Tuple[List[Dict], Dict]:
        """
        Run a full simulation episode with controller
        
        Args:
            controller: Function that takes observations and returns actions
            duration: Episode duration in seconds
            log_interval: How often to log metrics
        
        Returns:
            trajectory: List of (observation, action, reward) tuples
            final_metrics: Final performance metrics
        """
        self.start()
        
        trajectory = []
        metrics_history = []
        
        for step in range(int(duration / self.step_length)):
            # Get observations
            obs = self._get_observations()
            
            # Get controller action
            try:
                actions = controller(obs)
            except Exception as e:
                logger.exception("Controller failed", error=str(e))
                actions = {}
            
            # Execute step
            next_obs = self.step(actions)
            
            # Calculate reward (negative delay)
            total_waiting = sum(
                o.get('north_queue', 0) + o.get('south_queue', 0) +
                o.get('east_queue', 0) + o.get('west_queue', 0)
                for o in obs.values()
            )
            reward = -total_waiting * 0.1
            
            # Store trajectory
            trajectory.append({
                'observation': obs,
                'action': actions,
                'reward': reward,
                'next_observation': next_obs
            })
            
            # Log metrics
            if step % log_interval == 0:
                metrics = self.get_performance_metrics()
                metrics_history.append(metrics)
                logger.info("Simulation progress",
                           step=step,
                           vehicles=metrics['num_vehicles'],
                           avg_waiting=metrics['avg_waiting_time'],
                           avg_speed=metrics['avg_speed'])
        
        # Final metrics
        final_metrics = self.get_performance_metrics()
        final_metrics['metrics_history'] = metrics_history
        
        self.stop()
        
        logger.info("Episode completed",
                   duration=duration,
                   trajectory_length=len(trajectory),
                   final_throughput=final_metrics['throughput'])
        
        return trajectory, final_metrics


def create_corridor_network(
    output_dir: str,
    num_intersections: int = 4,
    spacing: float = 400.0
) -> Tuple[str, str]:
    """
    Create a simple corridor network XML for SUMO
    
    Args:
        output_dir: Directory to save network files
        num_intersections: Number of intersections in corridor
        spacing: Distance between intersections (meters)
    
    Returns:
        network_file, route_file paths
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Create nodes XML
    nodes_file = os.path.join(output_dir, 'corridor.nod.xml')
    edges_file = os.path.join(output_dir, 'corridor.edg.xml')
    connections_file = os.path.join(output_dir, 'corridor.con.xml')
    network_file = os.path.join(output_dir, 'corridor.net.xml')
    
    # Generate nodes
    nodes_root = ET.Element('nodes')
    
    for i in range(num_intersections):
        x = i * spacing
        y = 0
        node = ET.SubElement(nodes_root, 'node', id=f'intersection_{i}', x=str(x), y=str(y), type='traffic_light')
    
    # Write nodes
    tree = ET.ElementTree(nodes_root)
    tree.write(nodes_file, encoding='utf-8', xml_declaration=True)
    
    # Generate edges
    edges_root = ET.Element('edges')
    
    for i in range(num_intersections - 1):
        # Main corridor (east-west)
        ET.SubElement(edges_root, 'edge', id=f'main_{i}_{i+1}',
                     attrib={'from': f'intersection_{i}', 'to': f'intersection_{i+1}',
                            'numLanes': '2', 'speed': '13.89'})  # 50 km/h
        ET.SubElement(edges_root, 'edge', id=f'main_{i+1}_{i}',
                     attrib={'from': f'intersection_{i+1}', 'to': f'intersection_{i}',
                            'numLanes': '2', 'speed': '13.89'})
    
    # Write edges
    tree = ET.ElementTree(edges_root)
    tree.write(edges_file, encoding='utf-8', xml_declaration=True)
    
    # Build network using netconvert
    netconvert_cmd = [
        'netconvert',
        '--node-files', nodes_file,
        '--edge-files', edges_file,
        '--output-file', network_file,
        '--no-turnarounds', 'false'
    ]
    
    try:
        subprocess.run(netconvert_cmd, check=True, capture_output=True)
        logger.info("Network created", network_file=network_file)
    except subprocess.CalledProcessError as e:
        logger.error("Failed to create network", error=e.stderr.decode())
        raise
    
    # Create simple route file
    route_file = os.path.join(output_dir, 'corridor.rou.xml')
    routes_root = ET.Element('routes')
    
    # Add vehicle types
    ET.SubElement(routes_root, 'vType', id='car', accel='2.6', decel='4.5', sigma='0.5', length='5', maxSpeed='70')
    
    # Add flows (simplified)
    for i in range(num_intersections - 1):
        ET.SubElement(routes_root, 'flow', id=f'flow_{i}_{i+1}',
                     attrib={'from': f'main_{i}_{i+1}', 'to': f'main_{i+1}_{i}',
                            'begin': '0', 'end': '3600', 'vehsPerHour': '600', 'type': 'car'})
    
    tree = ET.ElementTree(routes_root)
    tree.write(route_file, encoding='utf-8', xml_declaration=True)
    
    logger.info("Route file created", route_file=route_file)
    
    return network_file, route_file


if __name__ == "__main__":
    # Example: Create and run digital twin
    output_dir = "./digital-twin/sumo/networks"
    
    if SUMO_AVAILABLE:
        # Create network
        network_file, route_file = create_corridor_network(output_dir, num_intersections=4)
        
        # Initialize digital twin
        twin = SUMODigitalTwin(network_file, route_file, gui=False)
        
        # Simple controller (fixed timing)
        def fixed_controller(observations):
            actions = {}
            for tl_id in observations:
                actions[tl_id] = {'phase': 0, 'duration': 30}
            return actions
        
        # Run episode
        trajectory, metrics = twin.run_episode(fixed_controller, duration=300)
        
        print(f"Episode completed: {len(trajectory)} steps")
        print(f"Final metrics: {metrics}")
    else:
        print("SUMO not available. Please install SUMO to use digital twin.")

