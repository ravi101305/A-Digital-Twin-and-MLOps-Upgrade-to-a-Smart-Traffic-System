# 🚀 Docker-Free Local Setup

**Perfect for thesis development without Docker!**

This setup lets you run the Smart Traffic Corridor System on your local machine without Docker. You get all the essential ML capabilities needed for your Grad 699 thesis.

---

## ✅ What You CAN Do (No Docker Needed)

- ✅ **Train ML Models** - Graph GNN + RL Controller
- ✅ **Run Simulations** - Traffic corridor simulation
- ✅ **Evaluate Performance** - Comprehensive metrics
- ✅ **Track Experiments** - Local MLflow tracking
- ✅ **Develop & Test Code** - Full development workflow
- ✅ **Generate Results** - Charts, reports, analysis

## ❌ What You Need Docker For

- ❌ Full production API (FastAPI with database)
- ❌ Live operator dashboard with real-time data
- ❌ Message queues (Kafka, MQTT)
- ❌ Production databases (PostgreSQL, Redis)
- ❌ Monitoring stack (Prometheus, Grafana)

**But you don't need these for thesis work!**

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Run Setup Script

```bash
cd /Users/anshika.gupta/Downloads/IOT

# Make executable and run
chmod +x setup_local.sh
./setup_local.sh
```

This will:
- ✅ Create Python virtual environment
- ✅ Install all ML dependencies (PyTorch, scikit-learn, etc.)
- ✅ Set up directory structure
- ✅ Configure local MLflow tracking
- ✅ Prepare training environment

### Step 2: Activate Environment

```bash
# Activate virtual environment
source venv/bin/activate

# You should see (venv) in your prompt
```

### Step 3: Train Your First Model

```bash
# Train both models (Graph GNN + RL)
python ml/training/train_models_local.py
```

This trains:
- 🧠 **Graph Neural Network** (queue prediction)
- 🤖 **RL Controller** (signal optimization with safety)

Training takes ~5-10 minutes and saves models to `models/checkpoints/`

### Step 4: Run a Simulation

```bash
# Run corridor simulation with different controllers
python examples/run_simulation.py
```

This simulates:
- 4-intersection corridor
- 30 minutes of traffic
- Compares Fixed Timing vs Webster's Method
- Saves results to `results/simulations/`

---

## 📊 View Your Results

### Option 1: MLflow UI

```bash
# Start MLflow UI
mlflow ui --backend-store-uri mlops/mlruns

# Open browser to: http://localhost:5000
```

View:
- 📈 Training metrics over time
- 📊 Compare different runs
- 💾 Download saved models
- 📝 Experiment parameters

### Option 2: Jupyter Notebook

```bash
# Start Jupyter
jupyter notebook

# Create a new notebook and explore results
```

Example notebook code:

```python
import pandas as pd
import matplotlib.pyplot as plt
import json

# Load simulation results
with open('results/simulations/simulation_results_*.json') as f:
    results = json.load(f)

# Plot comparison
for controller, data in results.items():
    metrics = data['final_metrics']
    print(f"{controller}:")
    print(f"  Avg Queue: {metrics['avg_queue']:.1f}")
    print(f"  Avg Speed: {metrics['avg_speed']:.1f}")
```

---

## 📁 File Structure (Local Setup)

```
IOT/
├── venv/                      # Python virtual environment
├── models/
│   └── checkpoints/           # Trained model files
│       ├── graph_predictor.pt
│       └── rl_controller.pt
├── mlops/
│   └── mlruns/                # MLflow experiments (local)
├── results/
│   ├── simulations/           # Simulation results
│   └── plots/                 # Generated charts
├── examples/
│   ├── run_simulation.py      # Example simulation
│   └── analyze_results.ipynb  # Analysis notebook
├── ml/
│   ├── models/                # Model definitions
│   └── training/
│       └── train_models_local.py  # Local training script
├── data/
│   ├── raw/                   # Your traffic data
│   └── processed/             # Processed data
└── setup_local.sh             # Setup script
```

---

## 🎯 Thesis Workflow (No Docker)

### Week 1-2: Get Familiar

```bash
# 1. Set up environment
./setup_local.sh
source venv/bin/activate

# 2. Train baseline models
python ml/training/train_models_local.py

# 3. Run simulations
python examples/run_simulation.py

# 4. Explore results
mlflow ui
jupyter notebook
```

### Week 3-5: Experiments

```python
# experiment_1.py - Compare different algorithms

from ml.models.rl_controller import SafetyConstrainedPolicy, TrafficEnv

# Train with different hyperparameters
learning_rates = [0.0001, 0.0003, 0.001]

for lr in learning_rates:
    print(f"Training with lr={lr}")
    # Train model
    # Save results
    # Compare performance
```

### Week 6-8: Evaluation

```python
# evaluate.py - Comprehensive evaluation

from ml.evaluation.evaluator import CorridorEvaluator

evaluator = CorridorEvaluator()

# Load your simulation trajectory
metrics = evaluator.evaluate_episode(trajectory)

# Generate report
report = evaluator.generate_report(
    metrics,
    output_file='results/thesis_evaluation.txt'
)
```

### Week 9-11: Analysis & Writing

```python
# analysis.py - Statistical analysis for thesis

import pandas as pd
from scipy import stats

# Load all experiment results
baseline_results = load_results('baseline')
rl_results = load_results('rl_controller')

# Statistical comparison
t_stat, p_value = stats.ttest_ind(
    baseline_results['travel_times'],
    rl_results['travel_times']
)

print(f"P-value: {p_value}")
print(f"Significant improvement: {p_value < 0.05}")
```

---

## 🔧 Common Tasks

### Train Only Graph Predictor

```python
from ml.models.graph_predictor import GraphQueuePredictor
import torch

model = GraphQueuePredictor(input_dim=16, hidden_dim=128, output_dim=4)
# Your training loop
```

### Train Only RL Controller

```python
from ml.models.rl_controller import SafetyConstrainedPolicy, TrafficEnv

env = TrafficEnv(num_intersections=1)
policy = SafetyConstrainedPolicy(state_dim=17, hidden_dim=256, action_dim=5)
# Your training loop
```

### Load Pre-trained Model

```python
import torch
from ml.models.rl_controller import SafetyConstrainedPolicy

policy = SafetyConstrainedPolicy(state_dim=17, hidden_dim=256, action_dim=5)
policy.load_state_dict(torch.load('models/checkpoints/rl_controller.pt'))
policy.eval()

# Now use for inference
```

### Custom Controller for Simulation

```python
def my_custom_controller(observations):
    """Your custom traffic control logic"""
    actions = {}
    
    for intersection_id, obs in observations.items():
        # Your logic here
        total_queue = (obs['north_queue'] + obs['south_queue'] + 
                      obs['east_queue'] + obs['west_queue'])
        
        # Decide phase and duration
        phase = 0  # Your decision
        duration = min(90, max(30, total_queue * 0.5))
        
        actions[intersection_id] = {
            'phase': phase,
            'duration': duration
        }
    
    return actions

# Run simulation with your controller
python examples/run_simulation.py  # Modify to use your controller
```

---

## 📊 Generate Thesis Figures

```python
import matplotlib.pyplot as plt
import seaborn as sns

# Example: Compare travel times
fig, ax = plt.subplots(figsize=(10, 6))

controllers = ['Fixed', 'Webster', 'RL']
travel_times = [45.2, 38.7, 32.1]  # Your actual data

ax.bar(controllers, travel_times, color=['red', 'orange', 'green'])
ax.set_ylabel('Average Travel Time (seconds)')
ax.set_title('Controller Comparison - Travel Time')
plt.savefig('results/plots/travel_time_comparison.png', dpi=300)

# Include this figure in your thesis!
```

---

## 🆘 Troubleshooting

### "Module not found"

```bash
# Make sure venv is activated
source venv/bin/activate

# Check if it's activated (should see (venv) in prompt)
which python  # Should point to venv/bin/python

# Reinstall dependencies if needed
pip install -r requirements-local.txt
```

### "Training is slow"

```bash
# Check if you have GPU (if available)
python -c "import torch; print(torch.cuda.is_available())"

# Reduce training size for faster iteration
python ml/training/train_models_local.py  # Edit to reduce epochs/episodes
```

### "Out of memory"

```python
# In training script, reduce batch size
# Line in train_models_local.py:
batch_size = 16  # Instead of 32
hidden_dim = 64  # Instead of 128
```

---

## 📚 Learn More

### Understand the Models

```bash
# Read the model code
code ml/models/graph_predictor.py    # Graph Neural Network
code ml/models/rl_controller.py      # RL Controller
```

### Example Notebooks

Create `notebooks/explore_models.ipynb`:

```python
# Cell 1: Load model
from ml.models.graph_predictor import GraphQueuePredictor
import torch

model = GraphQueuePredictor(input_dim=16, hidden_dim=128, output_dim=4)
print(f"Parameters: {sum(p.numel() for p in model.parameters())}")

# Cell 2: Test prediction
import torch
from torch_geometric.data import Data

# Create dummy data
x = torch.randn(4, 16)  # 4 intersections, 16 features each
edge_index = torch.tensor([[0,1,1,2,2,3], [1,0,2,1,3,2]])

data = Data(x=x, edge_index=edge_index)
queue_pred, risk_pred = model(data)

print(f"Predicted queues: {queue_pred}")
print(f"Spillback risk: {risk_pred}")
```

---

## 🎓 For Your Thesis

### What to Include

1. **System Architecture** ✅
   - Use diagrams from `README_GRAD699.md`
   - Explain Graph GNN + RL approach

2. **Experimental Setup** ✅
   - Describe your simulation environment
   - List hyperparameters (check MLflow logs)

3. **Results** ✅
   - Use `results/` directory
   - Include comparison charts
   - Statistical significance tests

4. **Code Availability** ✅
   - Your code is well-documented
   - Can include GitHub link
   - Or submit as supplementary material

### Key Points to Highlight

- ✅ **Safety-Constrained RL**: Hard constraints enforced
- ✅ **Corridor Coordination**: Multi-intersection optimization
- ✅ **Production-Ready**: Not just research code
- ✅ **Comprehensive Evaluation**: 15+ metrics

---

## 🚀 Next Steps

1. ✅ Run `./setup_local.sh`
2. ✅ Train models: `python ml/training/train_models_local.py`
3. ✅ Run simulation: `python examples/run_simulation.py`
4. ✅ View results: `mlflow ui`
5. ✅ Start experimenting with your own controllers!

---

## 💡 When to Consider Docker

Consider installing Docker later if you want:
- Full production API with database
- Live operator dashboard
- Real-time monitoring (Prometheus/Grafana)
- Multi-service deployment
- Production-like environment

But for **thesis development and experiments**, this local setup is perfect! ✨

---

## 📞 Need Help?

1. **Check MLflow**: `mlflow ui` shows all training runs
2. **View logs**: Training scripts print detailed logs
3. **Explore code**: Everything is documented
4. **Start simple**: Run examples first, then customize

---

**You're all set to develop your Grad 699 thesis without Docker!** 🎉

*Train models → Run simulations → Collect results → Write thesis* 📝

