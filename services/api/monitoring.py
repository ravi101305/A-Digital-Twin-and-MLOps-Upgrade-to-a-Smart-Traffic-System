"""Metrics Collector - Track system performance metrics"""
from collections import deque
from datetime import datetime, timedelta
import numpy as np
import structlog

logger = structlog.get_logger()


class MetricsCollector:
    """Collects and aggregates system metrics"""
    
    def __init__(self, window_size: int = 1000):
        self.window_size = window_size
        
        # Time-series buffers
        self.latencies = deque(maxlen=window_size)
        self.request_times = deque(maxlen=window_size)
        self.error_times = deque(maxlen=window_size)
        
        # Counters
        self.total_requests = 0
        self.total_errors = 0
        
        logger.info("MetricsCollector initialized", window_size=window_size)
    
    def record_latency(self, latency_ms: float):
        """Record request latency"""
        self.latencies.append(latency_ms)
        self.request_times.append(datetime.now())
        self.total_requests += 1
    
    def record_error(self):
        """Record error"""
        self.error_times.append(datetime.now())
        self.total_errors += 1
    
    def get_summary(self, window_minutes: int = 5) -> dict:
        """Get summary metrics for recent window"""
        cutoff_time = datetime.now() - timedelta(minutes=window_minutes)
        
        # Filter recent latencies
        recent_latencies = []
        recent_requests = 0
        for latency, timestamp in zip(self.latencies, self.request_times):
            if timestamp > cutoff_time:
                recent_latencies.append(latency)
                recent_requests += 1
        
        # Calculate latency stats
        if recent_latencies:
            avg_latency = np.mean(recent_latencies)
            p50_latency = np.percentile(recent_latencies, 50)
            p95_latency = np.percentile(recent_latencies, 95)
            p99_latency = np.percentile(recent_latencies, 99)
        else:
            avg_latency = p50_latency = p95_latency = p99_latency = 0.0
        
        # Calculate requests per second
        elapsed_seconds = window_minutes * 60
        rps = recent_requests / elapsed_seconds if elapsed_seconds > 0 else 0.0
        
        # Calculate error rate
        recent_errors = sum(1 for t in self.error_times if t > cutoff_time)
        error_rate = recent_errors / recent_requests if recent_requests > 0 else 0.0
        
        return {
            'avg_latency_ms': avg_latency,
            'p50_latency_ms': p50_latency,
            'p95_latency_ms': p95_latency,
            'p99_latency_ms': p99_latency,
            'rps': rps,
            'recent_requests': recent_requests,
            'recent_errors': recent_errors,
            'error_rate': error_rate,
            'total_requests': self.total_requests,
            'total_errors': self.total_errors
        }
    
    def should_trigger_alert(self, threshold_latency_ms: float = 500.0, 
                           threshold_error_rate: float = 0.05) -> tuple:
        """Check if metrics exceed alert thresholds"""
        summary = self.get_summary()
        
        latency_alert = summary['p95_latency_ms'] > threshold_latency_ms
        error_alert = summary['error_rate'] > threshold_error_rate
        
        alerts = []
        if latency_alert:
            alerts.append(f"High latency: {summary['p95_latency_ms']:.1f}ms (threshold: {threshold_latency_ms}ms)")
        if error_alert:
            alerts.append(f"High error rate: {summary['error_rate']:.2%} (threshold: {threshold_error_rate:.2%})")
        
        return len(alerts) > 0, alerts

