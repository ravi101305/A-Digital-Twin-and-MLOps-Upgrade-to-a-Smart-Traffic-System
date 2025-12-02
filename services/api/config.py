"""Configuration management using Pydantic Settings"""
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # Application
    VERSION: str = "2.0.0-grad699"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    SERVICE_NAME: str = "smart-traffic-corridor"
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    API_RELOAD: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql://traffic_user:traffic_pass@localhost:5432/traffic_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL_SECONDS: int = 300
    FEATURE_CACHE_TTL_SECONDS: int = 60
    
    # Kafka
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_TOPIC_SENSOR_EVENTS: str = "sensor-events"
    KAFKA_TOPIC_PREDICTIONS: str = "predictions"
    KAFKA_TOPIC_CONTROL_DECISIONS: str = "control-decisions"
    
    # MLflow
    MLFLOW_TRACKING_URI: str = "http://localhost:5000"
    MLFLOW_EXPERIMENT_NAME: str = "traffic-corridor-optimization"
    ACTIVE_MODEL_VERSION: str = "production"
    CANARY_MODEL_VERSION: Optional[str] = None
    CANARY_TRAFFIC_PERCENTAGE: int = 10
    
    # Safety Constraints
    MIN_PEDESTRIAN_TIME: float = 7.0  # seconds
    MAX_CYCLE_LENGTH: float = 180.0
    MIN_GREEN_TIME: float = 5.0
    MAX_GREEN_TIME: float = 90.0
    ALL_RED_TIME: float = 3.0
    
    # Health & Rollback
    HEALTH_CHECK_INTERVAL_SECONDS: int = 30
    HEALTH_CHECK_FAILURE_THRESHOLD: int = 3
    AUTO_ROLLBACK_ENABLED: bool = True
    ROLLBACK_LATENCY_THRESHOLD_MS: float = 500.0
    ROLLBACK_ERROR_RATE_THRESHOLD: float = 0.05
    
    # A/B Testing
    AB_TEST_ENABLED: bool = False
    AB_TEST_CONTROL_PERCENTAGE: int = 50
    
    # Observability
    OTEL_SERVICE_NAME: str = "smart-traffic-api"
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://localhost:4318"
    PROMETHEUS_PORT: int = 8001
    
    # Security
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    @property
    def CANARY_ENABLED(self) -> bool:
        return self.CANARY_MODEL_VERSION is not None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance"""
    return Settings()

