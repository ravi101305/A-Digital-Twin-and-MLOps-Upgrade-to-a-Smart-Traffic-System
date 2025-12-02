"""
Smart Traffic Corridor Management - FastAPI Inference Service
Production-grade API with multi-intersection coordination, safety validation, and MLOps
"""
import asyncio
from contextlib import asynccontextmanager
from typing import List, Optional
import logging

from fastapi import FastAPI, HTTPException, Depends, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from datetime import datetime
import structlog

from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from prometheus_client import Counter, Histogram, Gauge, generate_latest

from .config import Settings, get_settings
from .models import ModelRegistry
from .safety import SafetyValidator
from .corridor import CorridorCoordinator
from .database import DatabaseManager
from .cache import CacheManager
from .monitoring import MetricsCollector

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()
tracer = trace.get_tracer(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('api_request_duration_seconds', 'Request duration', ['method', 'endpoint'])
PREDICTION_LATENCY = Histogram('prediction_latency_seconds', 'ML prediction latency', ['model_type'])
ACTIVE_INTERSECTIONS = Gauge('active_intersections_total', 'Number of active intersections')
SAFETY_VIOLATIONS = Counter('safety_violations_total', 'Safety constraint violations', ['violation_type'])
MODEL_VERSION = Gauge('active_model_version', 'Active model version', ['model_name'])


# ============================================================================
# Pydantic Models
# ============================================================================

class IntersectionState(BaseModel):
    """Current state of a single intersection"""
    intersection_id: str = Field(..., description="Unique intersection identifier")
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # Traffic measurements
    north_queue: int = Field(..., ge=0, le=100, description="North approach queue length")
    south_queue: int = Field(..., ge=0, le=100)
    east_queue: int = Field(..., ge=0, le=100)
    west_queue: int = Field(..., ge=0, le=100)
    
    north_flow: float = Field(..., ge=0, le=2000, description="Vehicles per hour")
    south_flow: float = Field(..., ge=0, le=2000)
    east_flow: float = Field(..., ge=0, le=2000)
    west_flow: float = Field(..., ge=0, le=2000)
    
    north_speed: float = Field(..., ge=0, le=120, description="Average speed (km/h)")
    south_speed: float = Field(..., ge=0, le=120)
    east_speed: float = Field(..., ge=0, le=120)
    west_speed: float = Field(..., ge=0, le=120)
    
    # Current signal state
    current_phase: int = Field(..., ge=0, le=7, description="Current signal phase")
    phase_elapsed: float = Field(..., ge=0, description="Seconds elapsed in current phase")
    
    # Environmental factors
    weather: Optional[str] = Field(default="Clear", description="Weather condition")
    visibility: Optional[float] = Field(default=100, ge=0, le=100, description="Visibility %")
    
    # Emergency status
    emergency_vehicle_present: bool = Field(default=False)
    emergency_direction: Optional[str] = Field(default=None, description="north/south/east/west")

    @validator('emergency_direction')
    def validate_emergency_direction(cls, v, values):
        if values.get('emergency_vehicle_present') and not v:
            raise ValueError("emergency_direction required when emergency vehicle present")
        if v and v not in ['north', 'south', 'east', 'west']:
            raise ValueError("emergency_direction must be north/south/east/west")
        return v


class CorridorState(BaseModel):
    """State of multiple coordinated intersections"""
    corridor_id: str = Field(..., description="Corridor identifier")
    intersections: List[IntersectionState] = Field(..., min_items=1, max_items=4)
    timestamp: datetime = Field(default_factory=datetime.now)
    
    @validator('intersections')
    def validate_intersections(cls, v):
        if len(v) != len(set(i.intersection_id for i in v)):
            raise ValueError("Duplicate intersection IDs detected")
        return v


class SignalTiming(BaseModel):
    """Signal timing decision for a single intersection"""
    intersection_id: str
    phase: int = Field(..., ge=0, le=7)
    duration: float = Field(..., ge=5, le=90, description="Green time in seconds")
    cycle_length: float = Field(..., ge=30, le=180, description="Total cycle length")
    pedestrian_time: float = Field(..., ge=7, le=30, description="Pedestrian crossing time")
    all_red_time: float = Field(default=3, ge=2, le=5)
    
    confidence: float = Field(..., ge=0, le=1, description="Model confidence")
    reasoning: Optional[str] = Field(default=None, description="Explanation for decision")


class CorridorControl(BaseModel):
    """Coordinated control decisions for corridor"""
    corridor_id: str
    signal_timings: List[SignalTiming]
    coordination_offset: List[float] = Field(..., description="Phase offsets for green wave")
    timestamp: datetime = Field(default_factory=datetime.now)
    model_version: str
    
    # Performance predictions
    predicted_throughput: Optional[float] = Field(default=None)
    predicted_avg_delay: Optional[float] = Field(default=None)
    predicted_queue_spillback_risk: Optional[float] = Field(default=None)


class HealthCheck(BaseModel):
    """System health status"""
    status: str
    timestamp: datetime
    version: str
    uptime_seconds: float
    
    # Component health
    database_healthy: bool
    cache_healthy: bool
    ml_models_loaded: bool
    
    # Performance metrics
    avg_prediction_latency_ms: float
    requests_per_second: float
    error_rate: float
    
    # Active configuration
    active_model_version: str
    canary_enabled: bool
    canary_traffic_percentage: Optional[float]


class RollbackRequest(BaseModel):
    """Manual rollback request"""
    target_version: str = Field(..., description="Model version to rollback to")
    reason: str = Field(..., min_length=10, description="Reason for rollback")
    operator_id: str = Field(..., description="Operator initiating rollback")


# ============================================================================
# Application Lifecycle
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    settings = get_settings()
    logger.info("Starting Smart Traffic Corridor API", version=settings.VERSION)
    
    # Initialize components
    app.state.db = DatabaseManager(settings.DATABASE_URL)
    await app.state.db.connect()
    
    app.state.cache = CacheManager(settings.REDIS_URL)
    await app.state.cache.connect()
    
    app.state.model_registry = ModelRegistry(settings.MLFLOW_TRACKING_URI)
    await app.state.model_registry.load_production_models()
    
    app.state.safety_validator = SafetyValidator(settings)
    app.state.corridor_coordinator = CorridorCoordinator(
        model_registry=app.state.model_registry,
        safety_validator=app.state.safety_validator,
        cache=app.state.cache
    )
    
    app.state.metrics = MetricsCollector()
    app.state.start_time = datetime.now()
    
    # Start background health monitoring
    app.state.health_monitor_task = asyncio.create_task(health_monitor_loop(app))
    
    ACTIVE_INTERSECTIONS.set(0)
    logger.info("API startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down API")
    app.state.health_monitor_task.cancel()
    await app.state.db.disconnect()
    await app.state.cache.disconnect()
    logger.info("API shutdown complete")


# ============================================================================
# FastAPI Application
# ============================================================================

app = FastAPI(
    title="Smart Traffic Corridor Management API",
    description="Production-grade traffic signal optimization with MLOps",
    version="2.0.0-grad699",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instrument with OpenTelemetry
FastAPIInstrumentor.instrument_app(app)


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/health", response_model=HealthCheck, tags=["System"])
async def health_check():
    """Comprehensive health check endpoint"""
    with tracer.start_as_current_span("health_check"):
        settings = get_settings()
        uptime = (datetime.now() - app.state.start_time).total_seconds()
        
        # Check components
        db_healthy = await app.state.db.health_check()
        cache_healthy = await app.state.cache.health_check()
        models_loaded = app.state.model_registry.models_loaded
        
        # Get metrics
        metrics = app.state.metrics.get_summary()
        
        health_status = "healthy" if all([db_healthy, cache_healthy, models_loaded]) else "degraded"
        
        return HealthCheck(
            status=health_status,
            timestamp=datetime.now(),
            version=settings.VERSION,
            uptime_seconds=uptime,
            database_healthy=db_healthy,
            cache_healthy=cache_healthy,
            ml_models_loaded=models_loaded,
            avg_prediction_latency_ms=metrics['avg_latency_ms'],
            requests_per_second=metrics['rps'],
            error_rate=metrics['error_rate'],
            active_model_version=app.state.model_registry.active_version,
            canary_enabled=settings.CANARY_ENABLED,
            canary_traffic_percentage=settings.CANARY_TRAFFIC_PERCENTAGE if settings.CANARY_ENABLED else None
        )


@app.post("/predict/intersection", response_model=SignalTiming, tags=["Prediction"])
async def predict_single_intersection(
    state: IntersectionState,
    background_tasks: BackgroundTasks,
    settings: Settings = Depends(get_settings)
):
    """Predict optimal signal timing for a single intersection"""
    with tracer.start_as_current_span("predict_intersection") as span:
        span.set_attribute("intersection_id", state.intersection_id)
        
        REQUEST_COUNT.labels(method='POST', endpoint='/predict/intersection', status='processing').inc()
        start_time = datetime.now()
        
        try:
            # Check cache
            cached = await app.state.cache.get_prediction(state.intersection_id, state.timestamp)
            if cached:
                logger.info("Cache hit", intersection_id=state.intersection_id)
                return cached
            
            # Emergency preemption
            if state.emergency_vehicle_present:
                logger.warning("Emergency vehicle detected", 
                             intersection=state.intersection_id,
                             direction=state.emergency_direction)
                timing = await app.state.corridor_coordinator.emergency_preemption(state)
                background_tasks.add_task(log_emergency_event, state)
                return timing
            
            # Get model prediction
            timing = await app.state.corridor_coordinator.predict_single(state)
            
            # Safety validation
            is_safe, violations = app.state.safety_validator.validate_timing(timing)
            if not is_safe:
                logger.error("Safety violation detected", violations=violations)
                for violation in violations:
                    SAFETY_VIOLATIONS.labels(violation_type=violation).inc()
                timing = app.state.safety_validator.apply_fallback(state)
                timing.reasoning = f"Safety fallback applied: {violations}"
            
            # Cache result
            await app.state.cache.set_prediction(state.intersection_id, timing)
            
            # Log to database
            background_tasks.add_task(app.state.db.log_prediction, state, timing)
            
            # Update metrics
            latency = (datetime.now() - start_time).total_seconds()
            PREDICTION_LATENCY.labels(model_type='single_intersection').observe(latency)
            REQUEST_COUNT.labels(method='POST', endpoint='/predict/intersection', status='success').inc()
            
            logger.info("Prediction completed", 
                       intersection=state.intersection_id,
                       phase=timing.phase,
                       duration=timing.duration,
                       confidence=timing.confidence,
                       latency_ms=latency*1000)
            
            return timing
            
        except Exception as e:
            REQUEST_COUNT.labels(method='POST', endpoint='/predict/intersection', status='error').inc()
            logger.exception("Prediction failed", intersection=state.intersection_id, error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Prediction failed: {str(e)}"
            )


@app.post("/predict/corridor", response_model=CorridorControl, tags=["Prediction"])
async def predict_corridor(
    corridor: CorridorState,
    background_tasks: BackgroundTasks,
    settings: Settings = Depends(get_settings)
):
    """Predict coordinated signal timing for entire corridor"""
    with tracer.start_as_current_span("predict_corridor") as span:
        span.set_attribute("corridor_id", corridor.corridor_id)
        span.set_attribute("num_intersections", len(corridor.intersections))
        
        REQUEST_COUNT.labels(method='POST', endpoint='/predict/corridor', status='processing').inc()
        start_time = datetime.now()
        
        try:
            ACTIVE_INTERSECTIONS.set(len(corridor.intersections))
            
            # Check for any emergency vehicles
            emergency_present = any(i.emergency_vehicle_present for i in corridor.intersections)
            if emergency_present:
                logger.warning("Emergency vehicle in corridor", corridor=corridor.corridor_id)
                control = await app.state.corridor_coordinator.emergency_corridor_control(corridor)
                background_tasks.add_task(log_emergency_corridor_event, corridor)
                return control
            
            # Coordinated prediction
            control = await app.state.corridor_coordinator.predict_corridor(corridor)
            
            # Validate all timings
            all_safe = True
            for timing in control.signal_timings:
                is_safe, violations = app.state.safety_validator.validate_timing(timing)
                if not is_safe:
                    all_safe = False
                    logger.error("Safety violation in corridor", 
                               intersection=timing.intersection_id,
                               violations=violations)
                    for violation in violations:
                        SAFETY_VIOLATIONS.labels(violation_type=violation).inc()
            
            if not all_safe:
                # Apply fallback to entire corridor
                control = app.state.corridor_coordinator.apply_corridor_fallback(corridor)
                logger.warning("Corridor fallback applied", corridor=corridor.corridor_id)
            
            # Log to database
            background_tasks.add_task(app.state.db.log_corridor_prediction, corridor, control)
            
            # Update metrics
            latency = (datetime.now() - start_time).total_seconds()
            PREDICTION_LATENCY.labels(model_type='corridor').observe(latency)
            REQUEST_COUNT.labels(method='POST', endpoint='/predict/corridor', status='success').inc()
            
            logger.info("Corridor prediction completed",
                       corridor=corridor.corridor_id,
                       intersections=len(corridor.intersections),
                       confidence=sum(t.confidence for t in control.signal_timings)/len(control.signal_timings),
                       latency_ms=latency*1000)
            
            return control
            
        except Exception as e:
            REQUEST_COUNT.labels(method='POST', endpoint='/predict/corridor', status='error').inc()
            logger.exception("Corridor prediction failed", corridor=corridor.corridor_id, error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Corridor prediction failed: {str(e)}"
            )


@app.post("/rollback", tags=["Operations"])
async def manual_rollback(
    request: RollbackRequest,
    settings: Settings = Depends(get_settings)
):
    """Manually rollback to a previous model version"""
    with tracer.start_as_current_span("manual_rollback"):
        logger.warning("Manual rollback initiated",
                      target_version=request.target_version,
                      reason=request.reason,
                      operator=request.operator_id)
        
        try:
            # Verify target version exists
            available = await app.state.model_registry.list_versions()
            if request.target_version not in available:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Model version {request.target_version} not found"
                )
            
            # Perform rollback
            await app.state.model_registry.rollback_to_version(request.target_version)
            await app.state.corridor_coordinator.reload_models()
            
            # Log rollback event
            await app.state.db.log_rollback_event(request)
            
            logger.info("Rollback completed successfully",
                       version=request.target_version,
                       operator=request.operator_id)
            
            return {
                "status": "success",
                "message": f"Rolled back to version {request.target_version}",
                "active_version": app.state.model_registry.active_version,
                "timestamp": datetime.now()
            }
            
        except Exception as e:
            logger.exception("Rollback failed", error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Rollback failed: {str(e)}"
            )


@app.get("/metrics", tags=["Observability"])
async def metrics():
    """Prometheus metrics endpoint"""
    return generate_latest()


@app.get("/models/active", tags=["Models"])
async def get_active_models():
    """Get currently active model versions"""
    return {
        "production": app.state.model_registry.active_version,
        "canary": app.state.model_registry.canary_version,
        "graph_predictor_version": app.state.model_registry.graph_predictor_version,
        "rl_controller_version": app.state.model_registry.rl_controller_version,
        "loaded_at": app.state.model_registry.loaded_at
    }


# ============================================================================
# Background Tasks
# ============================================================================

async def health_monitor_loop(app: FastAPI):
    """Continuous health monitoring with automatic rollback"""
    settings = get_settings()
    failure_count = 0
    
    while True:
        try:
            await asyncio.sleep(settings.HEALTH_CHECK_INTERVAL_SECONDS)
            
            # Check system health
            metrics = app.state.metrics.get_summary()
            
            # Check rollback conditions
            should_rollback = False
            rollback_reason = None
            
            if metrics['avg_latency_ms'] > settings.ROLLBACK_LATENCY_THRESHOLD_MS:
                should_rollback = True
                rollback_reason = f"Latency threshold exceeded: {metrics['avg_latency_ms']}ms"
            
            if metrics['error_rate'] > settings.ROLLBACK_ERROR_RATE_THRESHOLD:
                should_rollback = True
                rollback_reason = f"Error rate threshold exceeded: {metrics['error_rate']}"
            
            if should_rollback and settings.AUTO_ROLLBACK_ENABLED:
                failure_count += 1
                if failure_count >= settings.HEALTH_CHECK_FAILURE_THRESHOLD:
                    logger.critical("Automatic rollback triggered", reason=rollback_reason)
                    await app.state.model_registry.automatic_rollback(rollback_reason)
                    await app.state.corridor_coordinator.reload_models()
                    failure_count = 0
            else:
                failure_count = 0
                
        except Exception as e:
            logger.exception("Health monitor error", error=str(e))


async def log_emergency_event(state: IntersectionState):
    """Log emergency vehicle event"""
    try:
        await app.state.db.log_emergency(
            intersection_id=state.intersection_id,
            direction=state.emergency_direction,
            timestamp=state.timestamp
        )
    except Exception as e:
        logger.exception("Failed to log emergency event", error=str(e))


async def log_emergency_corridor_event(corridor: CorridorState):
    """Log emergency corridor event"""
    try:
        for intersection in corridor.intersections:
            if intersection.emergency_vehicle_present:
                await log_emergency_event(intersection)
    except Exception as e:
        logger.exception("Failed to log emergency corridor event", error=str(e))


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        workers=settings.API_WORKERS if not settings.API_RELOAD else 1,
        log_level=settings.LOG_LEVEL.lower()
    )

