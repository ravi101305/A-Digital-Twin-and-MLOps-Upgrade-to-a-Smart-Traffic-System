# Smart Traffic Corridor Management System - Grad 699

## From Single Intersection to Smart Corridors: A Digital-Twin and MLOps Upgrade

### Project Overview
This system upgrades the Grad 695 single-intersection prototype to a production-grade, corridor-level intelligent traffic management platform with explicit safety bounds, canary deployments, and continuous learning.

### Key Enhancements
- **Corridor-Level Coordination**: 2-4 adjacent intersections with queue propagation
- **Digital Twin**: Calibrated microscopic simulation using SUMO
- **Advanced ML**: Graph-based predictor + Constrained RL controller
- **MLOps Pipeline**: Experiment tracking, model registry, canary rollout, A/B testing
- **Production Operations**: Health checks, automatic rollback, drift monitoring
- **Security**: TLS, OAuth2, secret management
- **Observability**: OpenTelemetry, Prometheus, Grafana

### Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Edge Layer (MQTT)                            │
│  Intersection Sensors → MQTT Broker → Kafka/Pub Sub                │
└─────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────┐
│                     Ingestion & Feature Pipeline                     │
│  Stream Processor → TimescaleDB → Feature Store (Redis)             │
└─────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      ML Inference Service (FastAPI)                  │
│  Graph Predictor → RL Controller → Safety Validator → Actuator      │
│              MLflow Model Registry (versioned)                       │
└─────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    Observability & Control Plane                     │
│  OpenTelemetry → Prometheus → Grafana                               │
│  Operator Dashboard (Live KPIs, Rollback, Override)                 │
└─────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      Digital Twin (SUMO)                             │
│  Scenario Library → Simulation → Evaluation → Model Training        │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Core Services:**
- Python 3.11, FastAPI (inference), Streamlit (dashboard)
- Docker, Docker Compose, Kubernetes-ready

**Data Infrastructure:**
- MQTT (edge messaging)
- Apache Kafka / Confluent (event streaming)
- PostgreSQL + TimescaleDB (time-series storage)
- Redis (feature cache, session store)

**ML & MLOps:**
- MLflow (model registry, experiment tracking)
- PyTorch / TensorFlow (RL training)
- PyTorch Geometric / DGL (graph neural networks)
- scikit-learn (baseline models)

**Simulation:**
- SUMO (microscopic traffic simulator)
- TraCI (SUMO Python API)

**Observability:**
- OpenTelemetry (traces, metrics, logs)
- Prometheus (metrics collection)
- Grafana (visualization)

**Security:**
- OAuth2 / JWT (authentication)
- TLS/SSL (encryption in transit)
- HashiCorp Vault / Cloud Secret Manager

**CI/CD:**
- GitHub Actions
- Docker Registry
- Automated testing (pytest, integration tests)

### Directory Structure

```
IOT/
├── services/
│   ├── api/                    # FastAPI inference service
│   ├── stream-processor/       # Kafka consumer & feature engineering
│   ├── dashboard/              # Operator control panel
│   └── mqtt-bridge/            # MQTT to Kafka bridge
├── ml/
│   ├── models/                 # Model definitions
│   │   ├── graph_predictor.py
│   │   ├── rl_controller.py
│   │   └── safety_validator.py
│   ├── training/               # Training scripts
│   └── evaluation/             # Metrics & evaluation
├── digital-twin/
│   ├── sumo/                   # SUMO scenarios & configs
│   │   ├── networks/
│   │   ├── routes/
│   │   └── scenarios/
│   └── calibration/            # Calibration scripts
├── infrastructure/
│   ├── docker/                 # Dockerfiles
│   ├── k8s/                    # Kubernetes manifests
│   └── terraform/              # Infrastructure as code
├── mlops/
│   ├── experiments/            # MLflow experiments
│   ├── deployment/             # Canary & A/B configs
│   └── monitoring/             # Drift detection
├── data/
│   ├── raw/                    # Raw sensor data
│   ├── processed/              # Processed features
│   └── synthetic/              # Simulated data
├── tests/
│   ├── unit/
│   ├── integration/
│   └── safety/                 # Safety constraint tests
├── docs/
│   ├── api/
│   ├── architecture/
│   └── operations/
└── scripts/
    ├── setup/
    ├── deployment/
    └── evaluation/
```

### Implementation Timeline

**Weeks 1-2: Calibration & Baselining**
- Set up infrastructure (Docker Compose stack)
- Build SUMO digital twin of pilot corridor
- Calibrate simulation with historical data
- Establish baseline metrics

**Weeks 3-5: ML Development & Safety**
- Implement graph-based predictor (GNN for queue propagation)
- Build constrained RL controller (PPO/SAC with safety bounds)
- Create safety validator (min pedestrian intervals, max cycle lengths)
- Train models in simulation with reproducible experiments (MLflow)

**Weeks 6-8: Canary & Hardening**
- Deploy FastAPI inference service
- Implement health checks & automatic rollback
- Run canary trials at single intersection
- Add drift monitoring & alerting

**Weeks 9-11: Corridor A/B Testing**
- Deploy corridor-wide coordination
- Run A/B windows with paired comparisons
- Collect evaluation metrics (travel time, queue length, emissions)
- Measure emergency vehicle response improvements

**Weeks 12-14: Analysis & Documentation**
- Statistical analysis (non-parametric tests)
- Fairness evaluation (side street delays)
- Operator documentation & runbooks
- Final presentation materials

### Key Metrics

**Performance:**
- Median & 95th percentile travel times
- Approach-level queue lengths
- Intersection throughput (vehicles/hour)
- Fuel consumption & CO₂ estimates

**Emergency Response:**
- Time-to-clear per intersection
- End-to-end response time vs baseline
- Preemption success rate

**Operations:**
- Model inference latency (p50, p95, p99)
- System uptime & availability
- Rollback frequency & reasons
- Drift detection alerts

**Fairness:**
- Side street delay distribution
- Pedestrian wait time compliance
- Service equity across intersections

### Safety Guarantees

1. **Timing Constraints:**
   - Minimum pedestrian crossing time: 7s
   - Maximum cycle length: 180s
   - Minimum green time: 5s
   - Maximum green time: 90s

2. **Edge Validation:**
   - Sensor data range checks
   - Missing data imputation
   - Noise filtering (Kalman filter)

3. **Inference Guardrails:**
   - Output clipping to safe ranges
   - Sanity checks on signal commands
   - Conflict detection (no simultaneous greens)

4. **Operational Safeguards:**
   - Health check failures → fallback to baseline
   - Manual operator override always available
   - Automatic rollback on degraded metrics
   - Rate limiting on control updates

### Getting Started

```bash
# 1. Set up environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements-dev.txt

# 2. Start infrastructure
docker-compose up -d

# 3. Run digital twin calibration
python scripts/setup/calibrate_digital_twin.py

# 4. Train baseline models
python ml/training/train_graph_predictor.py
python ml/training/train_rl_controller.py

# 5. Start inference service
python services/api/main.py

# 6. Launch operator dashboard
streamlit run services/dashboard/app.py

# 7. Run evaluation
python scripts/evaluation/run_experiment.py --scenario corridor_test_01
```

### License & Citation
This work builds on the Grad 695 prototype and is developed for academic purposes as part of Grad 699 coursework.

