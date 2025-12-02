#!/bin/bash
# Start the complete Smart Traffic Corridor System

set -e

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  Starting Smart Traffic Corridor System                     ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# Check if infrastructure is running
if ! docker ps | grep -q postgres; then
    echo "Infrastructure not running. Starting infrastructure..."
    ./scripts/setup/setup_infrastructure.sh
    echo ""
fi

# Start all services
echo "Starting application services..."
docker-compose -f docker-compose-full.yml up -d

echo ""
echo "Waiting for services to be healthy..."
sleep 10

# Health check
echo ""
echo "Performing health checks..."

check_service() {
    local service=$1
    local url=$2
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -sf $url > /dev/null 2>&1; then
            echo "✓ $service is healthy"
            return 0
        fi
        sleep 2
        attempt=$((attempt + 1))
    done
    
    echo "✗ $service failed to start"
    return 1
}

check_service "API" "http://localhost:8000/health"
check_service "Dashboard" "http://localhost:8501"
check_service "MLflow" "http://localhost:5000"
check_service "Prometheus" "http://localhost:9090"
check_service "Grafana" "http://localhost:3000"

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  System Started Successfully!                                ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "Access the system:"
echo "  • Operator Dashboard: http://localhost:8501"
echo "  • API Documentation: http://localhost:8000/api/docs"
echo "  • MLflow UI: http://localhost:5000"
echo "  • Grafana: http://localhost:3000 (admin/admin)"
echo "  • Prometheus: http://localhost:9090"
echo ""
echo "View logs:"
echo "  docker-compose -f docker-compose-full.yml logs -f [service]"
echo ""
echo "Stop system:"
echo "  docker-compose -f docker-compose-full.yml down"
echo ""

