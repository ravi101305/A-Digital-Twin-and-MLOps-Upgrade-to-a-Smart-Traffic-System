"""Safety Validator - Enforces timing constraints and safety bounds"""
from typing import Tuple, List
import structlog

logger = structlog.get_logger()


class SafetyValidator:
    """Validates signal timing decisions against safety constraints"""
    
    def __init__(self, settings):
        self.settings = settings
        self.min_pedestrian_time = settings.MIN_PEDESTRIAN_TIME
        self.max_cycle_length = settings.MAX_CYCLE_LENGTH
        self.min_green_time = settings.MIN_GREEN_TIME
        self.max_green_time = settings.MAX_GREEN_TIME
        self.all_red_time = settings.ALL_RED_TIME
        
        logger.info("SafetyValidator initialized",
                   min_ped_time=self.min_pedestrian_time,
                   max_cycle=self.max_cycle_length)
    
    def validate_timing(self, timing) -> Tuple[bool, List[str]]:
        """
        Validate a signal timing decision
        
        Returns:
            (is_safe, violations): Tuple of safety status and list of violations
        """
        violations = []
        
        # Check pedestrian time
        if timing.pedestrian_time < self.min_pedestrian_time:
            violations.append(f"pedestrian_time_too_short:{timing.pedestrian_time}s < {self.min_pedestrian_time}s")
        
        # Check green time bounds
        if timing.duration < self.min_green_time:
            violations.append(f"green_time_too_short:{timing.duration}s < {self.min_green_time}s")
        elif timing.duration > self.max_green_time:
            violations.append(f"green_time_too_long:{timing.duration}s > {self.max_green_time}s")
        
        # Check cycle length
        if timing.cycle_length > self.max_cycle_length:
            violations.append(f"cycle_length_exceeded:{timing.cycle_length}s > {self.max_cycle_length}s")
        
        # Check all-red time
        if timing.all_red_time < 2.0:
            violations.append(f"all_red_too_short:{timing.all_red_time}s < 2.0s")
        
        # Check phase validity
        if timing.phase < 0 or timing.phase > 7:
            violations.append(f"invalid_phase:{timing.phase}")
        
        # Verify cycle consistency
        min_cycle = timing.duration + timing.pedestrian_time + timing.all_red_time
        if timing.cycle_length < min_cycle:
            violations.append(f"cycle_length_inconsistent:{timing.cycle_length}s < {min_cycle}s")
        
        is_safe = len(violations) == 0
        
        if not is_safe:
            logger.warning("Safety validation failed",
                         intersection=timing.intersection_id,
                         violations=violations)
        
        return is_safe, violations
    
    def apply_fallback(self, state):
        """Apply safe fallback timing based on current state"""
        from services.api.main import SignalTiming
        
        # Simple fallback: balanced timing with safety margins
        avg_queue = (state.north_queue + state.south_queue + 
                    state.east_queue + state.west_queue) / 4
        
        # Scale green time based on queue length
        if avg_queue > 50:
            duration = 60.0
        elif avg_queue > 20:
            duration = 45.0
        else:
            duration = 30.0
        
        # Ensure within bounds
        duration = max(self.min_green_time, min(self.max_green_time, duration))
        
        fallback_timing = SignalTiming(
            intersection_id=state.intersection_id,
            phase=(state.current_phase + 1) % 8,  # Advance to next phase
            duration=duration,
            cycle_length=120.0,  # Standard safe cycle
            pedestrian_time=self.min_pedestrian_time,
            all_red_time=self.all_red_time,
            confidence=0.0,  # Zero confidence for fallback
            reasoning="Safety fallback - standard timing applied"
        )
        
        logger.info("Fallback timing applied",
                   intersection=state.intersection_id,
                   duration=duration)
        
        return fallback_timing
    
    def clip_to_safe_range(self, timing) -> 'SignalTiming':
        """Clip timing values to safe ranges"""
        from services.api.main import SignalTiming
        
        safe_timing = SignalTiming(
            intersection_id=timing.intersection_id,
            phase=max(0, min(7, timing.phase)),
            duration=max(self.min_green_time, min(self.max_green_time, timing.duration)),
            cycle_length=min(self.max_cycle_length, timing.cycle_length),
            pedestrian_time=max(self.min_pedestrian_time, timing.pedestrian_time),
            all_red_time=max(2.0, timing.all_red_time),
            confidence=timing.confidence,
            reasoning=f"Clipped to safe ranges. Original: {timing.reasoning or 'N/A'}"
        )
        
        return safe_timing

