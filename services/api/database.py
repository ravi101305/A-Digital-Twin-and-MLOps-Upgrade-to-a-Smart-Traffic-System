"""Database Manager - PostgreSQL/TimescaleDB connection and operations"""
import asyncpg
from typing import Optional
import structlog
from datetime import datetime
import json

logger = structlog.get_logger()


class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.pool: Optional[asyncpg.Pool] = None
        logger.info("DatabaseManager initialized")
    
    async def connect(self):
        """Establish database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                self.database_url,
                min_size=5,
                max_size=20,
                command_timeout=60
            )
            logger.info("Database pool created")
            
            # Initialize schema if needed
            await self._initialize_schema()
            
        except Exception as e:
            logger.exception("Failed to connect to database", error=str(e))
            raise
    
    async def disconnect(self):
        """Close database connections"""
        if self.pool:
            await self.pool.close()
            logger.info("Database pool closed")
    
    async def health_check(self) -> bool:
        """Check database connectivity"""
        if not self.pool:
            return False
        
        try:
            async with self.pool.acquire() as conn:
                await conn.fetchval('SELECT 1')
            return True
        except Exception as e:
            logger.error("Database health check failed", error=str(e))
            return False
    
    async def _initialize_schema(self):
        """Initialize database schema"""
        async with self.pool.acquire() as conn:
            # Create tables if they don't exist
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS intersection_states (
                    id SERIAL PRIMARY KEY,
                    intersection_id VARCHAR(50) NOT NULL,
                    timestamp TIMESTAMPTZ NOT NULL,
                    north_queue INT,
                    south_queue INT,
                    east_queue INT,
                    west_queue INT,
                    north_flow FLOAT,
                    south_flow FLOAT,
                    east_flow FLOAT,
                    west_flow FLOAT,
                    north_speed FLOAT,
                    south_speed FLOAT,
                    east_speed FLOAT,
                    west_speed FLOAT,
                    current_phase INT,
                    phase_elapsed FLOAT,
                    weather VARCHAR(50),
                    visibility FLOAT,
                    emergency_vehicle BOOLEAN DEFAULT FALSE,
                    emergency_direction VARCHAR(10)
                )
            ''')
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id SERIAL PRIMARY KEY,
                    intersection_id VARCHAR(50) NOT NULL,
                    timestamp TIMESTAMPTZ NOT NULL,
                    predicted_phase INT,
                    predicted_duration FLOAT,
                    cycle_length FLOAT,
                    pedestrian_time FLOAT,
                    confidence FLOAT,
                    model_version VARCHAR(50),
                    reasoning TEXT
                )
            ''')
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS corridor_controls (
                    id SERIAL PRIMARY KEY,
                    corridor_id VARCHAR(50) NOT NULL,
                    timestamp TIMESTAMPTZ NOT NULL,
                    num_intersections INT,
                    signal_timings JSONB,
                    coordination_offsets JSONB,
                    model_version VARCHAR(50),
                    predicted_throughput FLOAT,
                    predicted_delay FLOAT,
                    spillback_risk FLOAT
                )
            ''')
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS emergency_events (
                    id SERIAL PRIMARY KEY,
                    intersection_id VARCHAR(50) NOT NULL,
                    timestamp TIMESTAMPTZ NOT NULL,
                    direction VARCHAR(10),
                    response_time_ms FLOAT
                )
            ''')
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS rollback_events (
                    id SERIAL PRIMARY KEY,
                    timestamp TIMESTAMPTZ NOT NULL,
                    target_version VARCHAR(50),
                    reason TEXT,
                    operator_id VARCHAR(100),
                    automatic BOOLEAN DEFAULT FALSE
                )
            ''')
            
            # Create TimescaleDB hypertables if extension exists
            try:
                await conn.execute('''
                    SELECT create_hypertable('intersection_states', 'timestamp', 
                                            if_not_exists => TRUE)
                ''')
                await conn.execute('''
                    SELECT create_hypertable('predictions', 'timestamp', 
                                            if_not_exists => TRUE)
                ''')
                await conn.execute('''
                    SELECT create_hypertable('corridor_controls', 'timestamp', 
                                            if_not_exists => TRUE)
                ''')
                logger.info("TimescaleDB hypertables created")
            except Exception as e:
                logger.warning("TimescaleDB extension not available", error=str(e))
            
            logger.info("Database schema initialized")
    
    async def log_prediction(self, state, timing):
        """Log prediction to database"""
        try:
            async with self.pool.acquire() as conn:
                # Log state
                await conn.execute('''
                    INSERT INTO intersection_states 
                    (intersection_id, timestamp, north_queue, south_queue, east_queue, west_queue,
                     north_flow, south_flow, east_flow, west_flow,
                     north_speed, south_speed, east_speed, west_speed,
                     current_phase, phase_elapsed, weather, visibility,
                     emergency_vehicle, emergency_direction)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14,
                            $15, $16, $17, $18, $19, $20)
                ''', state.intersection_id, state.timestamp,
                   state.north_queue, state.south_queue, state.east_queue, state.west_queue,
                   state.north_flow, state.south_flow, state.east_flow, state.west_flow,
                   state.north_speed, state.south_speed, state.east_speed, state.west_speed,
                   state.current_phase, state.phase_elapsed, state.weather, state.visibility,
                   state.emergency_vehicle_present, state.emergency_direction)
                
                # Log prediction
                await conn.execute('''
                    INSERT INTO predictions
                    (intersection_id, timestamp, predicted_phase, predicted_duration,
                     cycle_length, pedestrian_time, confidence, model_version, reasoning)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                ''', timing.intersection_id, datetime.now(), timing.phase, timing.duration,
                   timing.cycle_length, timing.pedestrian_time, timing.confidence,
                   "v2.0", timing.reasoning)
                
        except Exception as e:
            logger.exception("Failed to log prediction", error=str(e))
    
    async def log_corridor_prediction(self, corridor, control):
        """Log corridor prediction"""
        try:
            async with self.pool.acquire() as conn:
                # Convert signal timings to JSON
                signal_timings_json = json.dumps([
                    {
                        'intersection_id': t.intersection_id,
                        'phase': t.phase,
                        'duration': t.duration,
                        'cycle_length': t.cycle_length,
                        'confidence': t.confidence
                    }
                    for t in control.signal_timings
                ])
                
                await conn.execute('''
                    INSERT INTO corridor_controls
                    (corridor_id, timestamp, num_intersections, signal_timings,
                     coordination_offsets, model_version, predicted_throughput,
                     predicted_delay, spillback_risk)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                ''', control.corridor_id, datetime.now(), len(control.signal_timings),
                   signal_timings_json, json.dumps(control.coordination_offset),
                   control.model_version, control.predicted_throughput,
                   control.predicted_avg_delay, control.predicted_queue_spillback_risk)
                
        except Exception as e:
            logger.exception("Failed to log corridor prediction", error=str(e))
    
    async def log_emergency(self, intersection_id: str, direction: str, timestamp: datetime):
        """Log emergency vehicle event"""
        try:
            async with self.pool.acquire() as conn:
                await conn.execute('''
                    INSERT INTO emergency_events (intersection_id, timestamp, direction)
                    VALUES ($1, $2, $3)
                ''', intersection_id, timestamp, direction)
        except Exception as e:
            logger.exception("Failed to log emergency event", error=str(e))
    
    async def log_rollback_event(self, request):
        """Log rollback event"""
        try:
            async with self.pool.acquire() as conn:
                await conn.execute('''
                    INSERT INTO rollback_events (timestamp, target_version, reason, operator_id, automatic)
                    VALUES ($1, $2, $3, $4, $5)
                ''', datetime.now(), request.target_version, request.reason,
                   request.operator_id, False)
        except Exception as e:
            logger.exception("Failed to log rollback event", error=str(e))
    
    async def get_recent_metrics(self, intersection_id: str, hours: int = 24):
        """Get recent metrics for an intersection"""
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch('''
                    SELECT timestamp, north_queue, south_queue, east_queue, west_queue,
                           north_flow, south_flow, east_flow, west_flow
                    FROM intersection_states
                    WHERE intersection_id = $1 
                      AND timestamp > NOW() - INTERVAL '%s hours'
                    ORDER BY timestamp DESC
                    LIMIT 1000
                ''' % hours, intersection_id)
                
                return [dict(row) for row in rows]
        except Exception as e:
            logger.exception("Failed to get metrics", error=str(e))
            return []

