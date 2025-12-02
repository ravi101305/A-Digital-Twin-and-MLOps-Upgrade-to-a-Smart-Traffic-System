# Getting Started - Smart Traffic Corridor Management System

This guide will help you set up and run the production-grade smart traffic corridor system for your Grad 699 project.

## Prerequisites

### Required Software
- **Docker** (v20.10+) and **Docker Compose** (v2.0+)
- **Python** 3.11+
- **Git**
- **SUMO** (optional, for digital twin simulation)
  - Download from: https://sumo.dlr.de/docs/Downloads.php
  - Set `SUMO_HOME` environment variable

### System Requirements
- **RAM**: 8GB minimum, 16GB recommended
- **Disk Space**: 10GB free
- **CPU**: 4 cores minimum
- **OS**: Linux, macOS, or Windows (with WSL2)

## Quick Start (5 minutes)

### 1. Clone and Enter Directory
```bash
cd dir
```

### 2. Set Up Infrastructure
```bash
# Run automated setup script
./scripts/setup/setup_infrastructure.sh

# This will:
# - Create necessary directories
# - Generate configuration files
# - Start PostgreSQL, Redis, Kafka, MQTT, MLflow, Prometheus, Grafana
```

### 3. Install Python Dependencies
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-dev.txt
```

### 4. Train Initial Models
```bash
# Train both Graph Predictor and RL Controller
python ml/training/train_models.py --model both --epochs 50 --episodes 100

# This will:
# - Train graph neural network for queue prediction
# - Train PPO-based RL controller with safety constraints
# - Register models in MLflow
```

### 5. Start the System
```bash
# Start all services
./scripts/deployment/start_system.sh

# Or manually:
docker-compose -f docker-compose-full.yml up -d
```

### 6. Access the System

**Operator Dashboard** (Main Interface)
- URL: http://localhost:8501
- Features: Live corridor view, KPIs, alerts, model management, rollback controls

**API Documentation** (Interactive API)
- URL: http://localhost:8000/api/docs
- Test endpoints, view schemas, try predictions

**MLflow** (Model Registry & Experiments)
- URL: http://localhost:5000
- Track experiments, manage model versions, compare runs

**Grafana** (System Monitoring)
- URL: http://localhost:3000
- Default credentials: admin/admin
- Dashboards for latency, throughput, errors

**Prometheus** (Metrics)
- URL: http://localhost:9090
- Raw metrics, query interface

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      Edge Sensors (MQTT)                         │
│                             ↓                                    │
│                    MQTT → Kafka Bridge                           │
│                             ↓                                    │
│                    Stream Processor                              │
│                             ↓                                    │
│        ┌────────────────────┼────────────────────┐              │
│        ↓                    ↓                    ↓              │
│  PostgreSQL/         Redis Cache        FastAPI Service         │
│  TimescaleDB                                     ↓              │
│                                          ML Models               │
│                                    (Graph GNN + RL PPO)          │
│                                                  ↓              │
│                                    Corridor Coordinator          │
│                                    Safety Validator              │
│                                                  ↓              │
│                                         Signal Control           │
└─────────────────────────────────────────────────────────────────┘
                                ↓
                    Observability & Monitoring
            (OpenTelemetry → Prometheus → Grafana)
```

## Core Features

### 1. Multi-Intersection Coordination
- Supports 2-4 intersections in a corridor
- Graph neural network models queue propagation
- Coordinated signal timing for "green waves"
- Emergency vehicle preemption

### 2. Advanced ML Models

**Graph Queue Predictor**
- Predicts queue propagation across intersections
- Uses Graph Attention Networks (GAT)
- Accounts for spatial dependencies
- Located: `ml/models/graph_predictor.py`

**Constrained RL Controller**
- PPO-based signal optimization
- Hard safety constraints enforced
- Minimum pedestrian time: 7s
- Maximum cycle length: 180s
- Located: `ml/models/rl_controller.py`

### 3. Safety Guarantees
- Explicit timing constraints validated at inference time
- Automatic fallback on safety violations
- Pedestrian crossing time always respected
- All-red clearance intervals enforced

### 4. MLOps Pipeline
- Experiment tracking with MLflow
- Model versioning and registry
- Canary deployments (A/B testing)
- Automatic rollback on degraded performance
- Health monitoring (latency, error rate, drift)

### 5. Production Operations
- FastAPI inference service
- Structured logging (JSON)
- OpenTelemetry instrumentation
- Prometheus metrics
- Grafana dashboards
- Operator dashboard with one-click rollback

## Usage Examples

### Example 1: Predict Signal Timing for Single Intersection

Using the API:
```bash
curl -X POST "http://localhost:8000/predict/intersection" \
  -H "Content-Type: application/json" \
  -d '{
    "intersection_id": "INT_1",
    "north_queue": 25,
    "south_queue": 18,
    "east_queue": 10,
    "west_queue": 15,
    "north_flow": 600,
    "south_flow": 550,
    "east_flow": 400,
    "west_flow": 450,
    "north_speed": 45,
    "south_speed": 48,
    "east_speed": 40,
    "west_speed": 42,
    "current_phase": 0,
    "phase_elapsed": 30,
    "weather": "Clear",
    "visibility": 100,
    "emergency_vehicle_present": false
  }'
```

Response:
```json
{
  "intersection_id": "INT_1",
  "phase": 1,
  "duration": 52.3,
  "cycle_length": 120.0,
  "pedestrian_time": 7.0,
  "all_red_time": 3.0,
  "confidence": 0.89,
  "reasoning": "RL controller prediction"
}
```

### Example 2: Predict Corridor Coordination

```python
import requests

corridor_state = {
    "corridor_id": "CORRIDOR_01",
    "intersections": [
        {
            "intersection_id": "INT_1",
            "north_queue": 25, "south_queue": 20, 
            "east_queue": 12, "west_queue": 15,
            "north_flow": 600, "south_flow": 550,
            "east_flow": 400, "west_flow": 450,
            "north_speed": 45, "south_speed": 48,
            "east_speed": 40, "west_speed": 42,
            "current_phase": 0, "phase_elapsed": 30
        },
        {
            "intersection_id": "INT_2",
            "north_queue": 18, "south_queue": 22,
            "east_queue": 10, "west_queue": 14,
            "north_flow": 580, "south_flow": 600,
            "east_flow": 380, "west_flow": 420,
            "north_speed": 48, "south_speed": 45,
            "east_speed": 42, "west_speed": 40,
            "current_phase": 1, "phase_elapsed": 45
        }
    ]
}

response = requests.post(
    "http://localhost:8000/predict/corridor",
    json=corridor_state
)

control = response.json()
print(f"Predicted throughput: {control['predicted_throughput']} veh/h")
print(f"Predicted avg delay: {control['predicted_avg_delay']} seconds")
print(f"Coordination offsets: {control['coordination_offset']}")
```

### Example 3: Emergency Vehicle Preemption

```python
emergency_state = {
    "intersection_id": "INT_2",
    "north_queue": 15, "south_queue": 12,
    "east_queue": 8, "west_queue": 10,
    "north_flow": 500, "south_flow": 480,
    "east_flow": 350, "west_flow": 380,
    "north_speed": 35, "south_speed": 38,
    "east_speed": 30, "west_speed": 32,
    "current_phase": 2, "phase_elapsed": 20,
    "emergency_vehicle_present": true,
    "emergency_direction": "north"
}

response = requests.post(
    "http://localhost:8000/predict/intersection",
    json=emergency_state
)

timing = response.json()
# Automatically extends green time for emergency direction
print(f"Emergency phase: {timing['phase']}")
print(f"Extended duration: {timing['duration']} seconds")
```

### Example 4: Manual Rollback via Dashboard

1. Open Operator Dashboard: http://localhost:8501
2. Navigate to "Model Management" tab
3. Select target version from dropdown
4. Enter rollback reason (minimum 10 characters)
5. Confirm and execute rollback
6. System immediately switches to selected version

### Example 5: Run Digital Twin Simulation

```python
from digital_twin.sumo_simulator import SUMODigitalTwin, create_corridor_network

# Create network
network_file, route_file = create_corridor_network(
    output_dir='./digital-twin/sumo/networks',
    num_intersections=4,
    spacing=400.0
)

# Initialize digital twin
twin = SUMODigitalTwin(network_file, route_file, gui=False)

# Define controller
def my_controller(observations):
    actions = {}
    for tl_id, obs in observations.items():
        # Simple Webster's formula
        total_queue = sum([obs[f'{dir}_queue'] for dir in ['north', 'south', 'east', 'west']])
        duration = min(90, max(30, total_queue * 0.8))
        actions[tl_id] = {'phase': 0, 'duration': duration}
    return actions

# Run episode
trajectory, metrics = twin.run_episode(my_controller, duration=3600)

print(f"Throughput: {metrics['throughput']:.1f} veh/h")
print(f"Avg waiting time: {metrics['avg_waiting_time']:.1f} seconds")
print(f"CO2 emissions: {metrics['total_co2_mg']/1e6:.2f} kg")
```

## Development Workflow

### 1. Local Development

```bash
# Activate environment
source venv/bin/activate

# Start only infrastructure (not application services)
docker-compose -f docker-compose-full.yml up -d postgres redis kafka mqtt-broker mlflow

# Run API locally for development
cd services/api
python main.py

# Run dashboard locally
cd services/dashboard
streamlit run app.py
```

### 2. Running Tests

```bash
# Unit tests
pytest tests/unit -v

# Integration tests (requires infrastructure)
pytest tests/integration -v

# Coverage report
pytest --cov=services --cov=ml --cov-report=html
open htmlcov/index.html
```

### 3. Code Quality

```bash
# Format code
black services/ ml/

# Sort imports
isort services/ ml/

# Lint
flake8 services/ ml/

# Type checking
mypy services/api
```

## Monitoring & Observability

### Key Metrics to Monitor

**System Health**
- API latency (p50, p95, p99)
- Request rate (requests/second)
- Error rate
- Database connection pool
- Redis cache hit rate

**Traffic Performance**
- Average corridor travel time
- Queue lengths (current, max, variance)
- Throughput (vehicles/hour)
- Emergency response time

**ML Models**
- Prediction confidence scores
- Safety constraint violations
- Model inference latency
- Drift detection alerts

### Grafana Dashboards

Pre-configured dashboards include:
1. **System Overview**: Health, latency, throughput
2. **Traffic KPIs**: Travel times, queues, emissions
3. **ML Performance**: Model latency, confidence, violations
4. **Infrastructure**: Database, cache, message queues

## Troubleshooting

### Issue: API not responding

```bash
# Check service status
docker-compose -f docker-compose-full.yml ps

# View logs
docker-compose -f docker-compose-full.yml logs api

# Restart service
docker-compose -f docker-compose-full.yml restart api
```

### Issue: Models not loading

```bash
# Check MLflow
curl http://localhost:5000/api/2.0/mlflow/registered-models/list

# Re-train and register models
python ml/training/train_models.py --model both

# Check API logs for model loading errors
docker-compose -f docker-compose-full.yml logs api | grep -i "model"
```

### Issue: High latency

1. Check Prometheus metrics: http://localhost:9090
2. Query: `api_request_duration_seconds_bucket`
3. Check database performance: `pg_stat_activity` in PostgreSQL
4. Verify cache is working: Redis `INFO stats`
5. Consider canary deployment with optimized model

### Issue: Safety violations

```bash
# Check violation metrics
curl http://localhost:8000/metrics | grep safety_violations

# Review logs for violation details
docker-compose -f docker-compose-full.yml logs api | grep -i "safety"

# Adjust safety constraints in .env if needed
# Then restart: docker-compose -f docker-compose-full.yml restart api
```

## Project Timeline & Milestones

### Weeks 1-2: Calibration & Baselining ✓
- [x] Infrastructure setup
- [x] Digital twin network creation
- [x] Baseline data collection

### Weeks 3-5: ML Development ✓
- [x] Graph predictor implementation
- [x] RL controller with safety bounds
- [x] Training pipeline with MLflow

### Weeks 6-8: Canary & Hardening
- [ ] Deploy to staging environment
- [ ] Run canary trials
- [ ] Implement drift monitoring
- [ ] Stress testing

### Weeks 9-11: Corridor A/B Testing
- [ ] Full corridor deployment
- [ ] A/B experiment setup
- [ ] Data collection
- [ ] Statistical analysis

### Weeks 12-14: Analysis & Documentation
- [ ] Final evaluation report
- [ ] Performance comparison
- [ ] Documentation finalization
- [ ] Presentation preparation

## Next Steps

1. **Calibrate Digital Twin**
   ```bash
   python digital-twin/calibration/calibrate.py \
     --historical-data data/raw/iot_traffic_data.csv \
     --network digital-twin/sumo/networks/corridor_01.net.xml
   ```

2. **Run Baseline Experiments**
   ```bash
   python scripts/evaluation/run_experiment.py \
     --scenario baseline \
     --duration 3600 \
     --output results/baseline_metrics.json
   ```

3. **Compare Algorithms**
   ```bash
   python scripts/evaluation/compare_controllers.py \
     --baseline fixed_timing \
     --treatment rl_controller \
     --num-episodes 10
   ```

4. **Generate Reports**
   ```python
   from ml.evaluation.evaluator import CorridorEvaluator
   
   evaluator = CorridorEvaluator()
   metrics = evaluator.evaluate_episode(trajectory, baseline)
   report = evaluator.generate_report(metrics, output_file='results/report.txt')
   ```

## Additional Resources

- **Project Documentation**: `docs/`
- **API Reference**: http://localhost:8000/api/docs
- **SUMO Documentation**: https://sumo.dlr.de/docs/
- **MLflow Documentation**: https://mlflow.org/docs/latest/index.html
- **FastAPI Documentation**: https://fastapi.tiangolo.com/

## Support & Contact

For issues or questions:
- Check existing logs: `docker-compose logs [service]`
- Review documentation in `docs/` directory
- Check GitHub issues (if applicable)

---

**Built for Grad 699 - From Smart Signals to Smart Corridors**

