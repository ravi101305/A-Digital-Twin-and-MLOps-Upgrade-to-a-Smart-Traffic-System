#!/bin/bash
# Docker-Free Local Setup for Smart Traffic Corridor System
# Perfect for development and thesis work

set -e

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  Smart Traffic Corridor - Local Setup (No Docker)           ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# Check Python
echo "Checking prerequisites..."
command -v python3 >/dev/null 2>&1 || { echo "Error: Python 3 is required but not installed."; exit 1; }
echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip --quiet
echo "✓ pip upgraded"
echo ""

# Install core dependencies (without heavy infrastructure packages)
echo "Installing Python dependencies..."
echo "This may take a few minutes..."

# Create a minimal requirements file for local development
cat > requirements-local.txt << EOF
# Core ML & Scientific Computing
torch==2.2.0
torch-geometric==2.5.0
scikit-learn==1.4.0
numpy==1.26.4
pandas==2.2.0
scipy==1.12.0

# RL Environment
gymnasium==0.29.1
stable-baselines3==2.2.1

# Training & Evaluation
mlflow==2.10.2
matplotlib==3.8.4
seaborn==0.13.2

# Utilities
pyyaml==6.0.1
structlog==24.1.0
python-dateutil==2.8.2
tqdm==4.66.1

# Notebook support
jupyter==1.0.0
ipykernel==6.29.2

# Optional: SUMO (requires SUMO_HOME environment variable)
# traci==1.19.0
# sumolib==1.19.0
EOF

pip install -r requirements-local.txt --quiet
echo "✓ Python dependencies installed"
echo ""

# Create directories
echo "Creating directories..."
mkdir -p data/raw data/processed data/synthetic
mkdir -p mlops/experiments mlops/models
mkdir -p results/experiments results/plots
mkdir -p models/checkpoints
echo "✓ Directories created"
echo ""

# Create local MLflow tracking directory
echo "Setting up local MLflow tracking..."
mkdir -p mlops/mlruns
export MLFLOW_TRACKING_URI="file://$(pwd)/mlops/mlruns"
echo "✓ MLflow tracking configured (local file storage)"
echo ""

# Copy training data
if [ -f "iot_traffic_data.csv" ]; then
    cp iot_traffic_data.csv data/raw/
    echo "✓ Training data copied"
fi
echo ""

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  Setup Complete! (Docker-Free Mode)                         ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "Your system is ready for:"
echo "  ✓ ML model training (GNN + RL)"
echo "  ✓ Digital twin simulation"
echo "  ✓ Evaluation & experiments"
echo "  ✓ Code development"
echo ""
echo "Quick Start:"
echo "  1. Activate environment: source venv/bin/activate"
echo "  2. Train models:        python ml/training/train_models_local.py"
echo "  3. Run simulation:      python examples/run_simulation.py"
echo "  4. View results:        jupyter notebook examples/analyze_results.ipynb"
echo ""
echo "MLflow tracking: file://$(pwd)/mlops/mlruns"
echo "Results directory: $(pwd)/results/"
echo ""
echo "Note: For full production features (API, dashboard, databases),"
echo "      install Docker and run ./scripts/setup/setup_infrastructure.sh"
echo ""

