"""Corridor Coordinator - Multi-intersection coordination and control"""
import numpy as np
from typing import List, Dict
from datetime import datetime
import structlog

logger = structlog.get_logger()


class CorridorCoordinator:
    """Coordinates signal timing across multiple intersections"""
    
    def __init__(self, model_registry, safety_validator, cache):
        self.model_registry = model_registry
        self.safety_validator = safety_validator
        self.cache = cache
        
        # Coordination parameters
        self.wave_speed_kmh = 45.0  # Target green wave speed
        self.min_offset = 0
        self.max_offset = 120
        
        logger.info("CorridorCoordinator initialized", wave_speed=self.wave_speed_kmh)
    
    async def predict_single(self, state):
        """Predict timing for single intersection"""
        from services.api.main import SignalTiming
        
        # Prepare features
        features = self._extract_features(state)
        
        # Get prediction from RL controller
        try:
            prediction = self.model_registry.rl_controller.predict(features)
            
            timing = SignalTiming(
                intersection_id=state.intersection_id,
                phase=prediction.get('phase', (state.current_phase + 1) % 8),
                duration=prediction.get('duration', 45.0),
                cycle_length=prediction.get('cycle_length', 120.0),
                pedestrian_time=max(7.0, prediction.get('pedestrian_time', 7.0)),
                all_red_time=3.0,
                confidence=prediction.get('confidence', 0.8),
                reasoning="RL controller prediction"
            )
            
        except Exception as e:
            logger.exception("Prediction failed, using fallback", error=str(e))
            timing = self.safety_validator.apply_fallback(state)
        
        return timing
    
    async def predict_corridor(self, corridor):
        """Predict coordinated timing for entire corridor"""
        from services.api.main import CorridorControl, SignalTiming
        
        # Extract features for all intersections
        corridor_features = [self._extract_features(state) for state in corridor.intersections]
        
        # Use graph predictor to estimate queue propagation
        try:
            graph_prediction = self.model_registry.graph_predictor.predict({
                'intersections': corridor_features,
                'corridor_id': corridor.corridor_id
            })
        except Exception as e:
            logger.warning("Graph predictor failed", error=str(e))
            graph_prediction = None
        
        # Generate timing for each intersection
        signal_timings = []
        for i, state in enumerate(corridor.intersections):
            timing = await self.predict_single(state)
            signal_timings.append(timing)
        
        # Calculate coordination offsets for green wave
        offsets = self._calculate_green_wave_offsets(corridor.intersections, signal_timings)
        
        # Estimate performance
        predicted_throughput = self._estimate_corridor_throughput(corridor.intersections, signal_timings)
        predicted_delay = self._estimate_avg_delay(corridor.intersections, signal_timings)
        spillback_risk = self._estimate_spillback_risk(graph_prediction) if graph_prediction else 0.0
        
        control = CorridorControl(
            corridor_id=corridor.corridor_id,
            signal_timings=signal_timings,
            coordination_offset=offsets,
            model_version=self.model_registry.active_version,
            predicted_throughput=predicted_throughput,
            predicted_avg_delay=predicted_delay,
            predicted_queue_spillback_risk=spillback_risk
        )
        
        logger.info("Corridor control computed",
                   corridor=corridor.corridor_id,
                   num_intersections=len(signal_timings),
                   predicted_throughput=predicted_throughput,
                   predicted_delay=predicted_delay)
        
        return control
    
    async def emergency_preemption(self, state):
        """Handle emergency vehicle preemption for single intersection"""
        from services.api.main import SignalTiming
        
        # Map direction to phase
        direction_to_phase = {
            'north': 0,
            'south': 1,
            'east': 2,
            'west': 3
        }
        
        emergency_phase = direction_to_phase.get(state.emergency_direction, 0)
        
        timing = SignalTiming(
            intersection_id=state.intersection_id,
            phase=emergency_phase,
            duration=90.0,  # Extended green for emergency
            cycle_length=100.0,
            pedestrian_time=7.0,
            all_red_time=3.0,
            confidence=1.0,
            reasoning=f"Emergency preemption: {state.emergency_direction} direction"
        )
        
        logger.warning("Emergency preemption activated",
                      intersection=state.intersection_id,
                      direction=state.emergency_direction,
                      phase=emergency_phase)
        
        return timing
    
    async def emergency_corridor_control(self, corridor):
        """Handle emergency vehicle in corridor - create green wave"""
        from services.api.main import CorridorControl
        
        # Find emergency vehicle location and direction
        emergency_states = [s for s in corridor.intersections if s.emergency_vehicle_present]
        
        signal_timings = []
        for state in corridor.intersections:
            if state.emergency_vehicle_present:
                timing = await self.emergency_preemption(state)
            else:
                # Coordinate other intersections to create green wave
                timing = await self.predict_single(state)
                timing.duration = 90.0  # Extended green for emergency corridor
            
            signal_timings.append(timing)
        
        # Calculate offsets for emergency green wave
        offsets = [0.0] * len(corridor.intersections)
        for i in range(1, len(corridor.intersections)):
            # Assume 400m spacing, calculate travel time at wave speed
            travel_time = (400.0 / 1000.0) / (self.wave_speed_kmh / 3600.0)
            offsets[i] = offsets[i-1] + travel_time
        
        control = CorridorControl(
            corridor_id=corridor.corridor_id,
            signal_timings=signal_timings,
            coordination_offset=offsets,
            model_version=f"{self.model_registry.active_version}_emergency"
        )
        
        logger.critical("Emergency corridor control activated",
                       corridor=corridor.corridor_id,
                       emergency_count=len(emergency_states))
        
        return control
    
    def apply_corridor_fallback(self, corridor):
        """Apply safe fallback to entire corridor"""
        from services.api.main import CorridorControl
        
        signal_timings = []
        for state in corridor.intersections:
            timing = self.safety_validator.apply_fallback(state)
            signal_timings.append(timing)
        
        # Simple offsets for fallback
        offsets = [i * 30.0 for i in range(len(corridor.intersections))]
        
        control = CorridorControl(
            corridor_id=corridor.corridor_id,
            signal_timings=signal_timings,
            coordination_offset=offsets,
            model_version="fallback"
        )
        
        return control
    
    async def reload_models(self):
        """Reload models after rollback"""
        await self.model_registry.load_production_models()
        logger.info("Models reloaded after rollback")
    
    def _extract_features(self, state) -> Dict:
        """Extract features from intersection state"""
        return {
            'queues': [state.north_queue, state.south_queue, state.east_queue, state.west_queue],
            'flows': [state.north_flow, state.south_flow, state.east_flow, state.west_flow],
            'speeds': [state.north_speed, state.south_speed, state.east_speed, state.west_speed],
            'current_phase': state.current_phase,
            'phase_elapsed': state.phase_elapsed,
            'hour': state.timestamp.hour if state.timestamp else 12,
            'weather': state.weather,
            'visibility': state.visibility
        }
    
    def _calculate_green_wave_offsets(self, intersections, timings) -> List[float]:
        """Calculate phase offsets to create green wave"""
        offsets = [0.0]  # First intersection is reference
        
        # Assume fixed spacing (in reality, use actual distances from map)
        spacing_meters = 400.0
        wave_speed_ms = (self.wave_speed_kmh * 1000.0) / 3600.0
        
        for i in range(1, len(intersections)):
            travel_time = spacing_meters / wave_speed_ms
            # Offset relative to cycle length
            cycle = timings[i].cycle_length
            offset = (offsets[-1] + travel_time) % cycle
            offsets.append(offset)
        
        return offsets
    
    def _estimate_corridor_throughput(self, intersections, timings) -> float:
        """Estimate vehicles per hour through corridor"""
        # Simplified: sum of green ratios * capacity
        total_throughput = 0.0
        for timing in timings:
            green_ratio = timing.duration / timing.cycle_length
            # Assume saturation flow of 1800 veh/hour
            throughput = green_ratio * 1800.0
            total_throughput += throughput
        
        return total_throughput / len(intersections)
    
    def _estimate_avg_delay(self, intersections, timings) -> float:
        """Estimate average vehicle delay in seconds"""
        # Webster's formula approximation
        total_delay = 0.0
        for state, timing in zip(intersections, timings):
            cycle = timing.cycle_length
            green = timing.duration
            red = cycle - green
            # Uniform delay
            delay = (red ** 2) / (2 * cycle)
            total_delay += delay
        
        return total_delay / len(intersections)
    
    def _estimate_spillback_risk(self, graph_prediction) -> float:
        """Estimate risk of queue spillback"""
        # Use graph predictor output
        try:
            predicted_queues = graph_prediction.get('predicted_queues', [])
            max_queue = max(predicted_queues) if predicted_queues else 0
            # Risk increases as queue approaches capacity (assume 100)
            risk = min(1.0, max_queue / 100.0)
            return risk
        except:
            return 0.0

