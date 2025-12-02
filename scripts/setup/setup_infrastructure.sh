#!/bin/bash
# Setup infrastructure for Smart Traffic Corridor System

set -e

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  Smart Traffic Corridor - Infrastructure Setup              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# Check prerequisites
echo "Checking prerequisites..."

command -v docker >/dev/null 2>&1 || { echo "Error: Docker is required but not installed."; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "Error: Docker Compose is required but not installed."; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "Error: Python 3 is required but not installed."; exit 1; }

echo "✓ Prerequisites satisfied"
echo ""

# Create directories
echo "Creating directories..."
mkdir -p data/raw data/processed data/synthetic
mkdir -p mlops/experiments mlops/deployment mlops/monitoring
mkdir -p infrastructure/docker/mosquitto/{config,data,log}
mkdir -p infrastructure/docker/postgres/init
mkdir -p infrastructure/docker/prometheus
mkdir -p infrastructure/docker/grafana/{provisioning,dashboards}
echo "✓ Directories created"
echo ""

# Create MQTT Mosquitto config
echo "Creating MQTT broker configuration..."
cat > infrastructure/docker/mosquitto/config/mosquitto.conf << EOF
listener 1883
allow_anonymous true
persistence true
persistence_location /mosquitto/data/
log_dest file /mosquitto/log/mosquitto.log
EOF
echo "✓ MQTT config created"
echo ""

# Create PostgreSQL init script
echo "Creating PostgreSQL initialization script..."
cat > infrastructure/docker/postgres/init/01_init.sql << EOF
-- Initialize TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Create MLflow database
CREATE DATABASE mlflow_db;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE traffic_db TO traffic_user;
GRANT ALL PRIVILEGES ON DATABASE mlflow_db TO traffic_user;
EOF
echo "✓ PostgreSQL init script created"
echo ""

# Create Prometheus config
echo "Creating Prometheus configuration..."
cat > infrastructure/docker/prometheus/prometheus.yml << EOF
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'traffic-api'
    static_configs:
      - targets: ['api:8000']
        labels:
          service: 'api'
  
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']
EOF
echo "✓ Prometheus config created"
echo ""

# Create environment file
echo "Creating environment configuration..."
cat > .env << EOF
# Smart Traffic Corridor - Environment Configuration
# Generated: $(date)

# ============================================================================
# Service Configuration
# ============================================================================
ENVIRONMENT=development
LOG_LEVEL=INFO
SERVICE_NAME=smart-traffic-corridor

# ============================================================================
# API Service
# ============================================================================
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4
API_RELOAD=true

# ============================================================================
# Database Configuration
# ============================================================================
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=traffic_db
POSTGRES_USER=traffic_user
POSTGRES_PASSWORD=traffic_pass_dev
DATABASE_URL=postgresql://traffic_user:traffic_pass_dev@postgres:5432/traffic_db

# ============================================================================
# Redis Configuration
# ============================================================================
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
REDIS_URL=redis://redis:6379/0

# ============================================================================
# MQTT Configuration
# ============================================================================
MQTT_BROKER_HOST=mqtt-broker
MQTT_BROKER_PORT=1883

# ============================================================================
# Kafka Configuration
# ============================================================================
KAFKA_BOOTSTRAP_SERVERS=kafka:9092
KAFKA_TOPIC_SENSOR_EVENTS=sensor-events

# ============================================================================
# MLflow Configuration
# ============================================================================
MLFLOW_TRACKING_URI=http://mlflow:5000
MLFLOW_EXPERIMENT_NAME=traffic-corridor-optimization

# ============================================================================
# Safety Constraints
# ============================================================================
MIN_PEDESTRIAN_TIME=7
MAX_CYCLE_LENGTH=180
MIN_GREEN_TIME=5
MAX_GREEN_TIME=90
ALL_RED_TIME=3

# ============================================================================
# Health & Rollback
# ============================================================================
HEALTH_CHECK_INTERVAL_SECONDS=30
HEALTH_CHECK_FAILURE_THRESHOLD=3
AUTO_ROLLBACK_ENABLED=true
ROLLBACK_LATENCY_THRESHOLD_MS=500
ROLLBACK_ERROR_RATE_THRESHOLD=0.05
EOF
echo "✓ Environment file created"
echo ""

# Start infrastructure
echo "Starting infrastructure services..."
docker-compose -f docker-compose-full.yml up -d postgres redis mqtt-broker kafka mlflow prometheus grafana

echo ""
echo "Waiting for services to be ready..."
sleep 15

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  Infrastructure Setup Complete!                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "Services are running:"
echo "  • PostgreSQL (TimescaleDB): localhost:5432"
echo "  • Redis: localhost:6379"
echo "  • MQTT Broker: localhost:1883"
echo "  • Kafka: localhost:9092"
echo "  • MLflow: http://localhost:5000"
echo "  • Prometheus: http://localhost:9090"
echo "  • Grafana: http://localhost:3000 (admin/admin)"
echo ""
echo "Next steps:"
echo "  1. Install Python dependencies: pip install -r requirements-dev.txt"
echo "  2. Run database migrations: python scripts/setup/init_database.py"
echo "  3. Train initial models: python ml/training/train_models.py"
echo "  4. Start API service: docker-compose -f docker-compose-full.yml up api"
echo "  5. Start dashboard: docker-compose -f docker-compose-full.yml up dashboard"
echo ""

