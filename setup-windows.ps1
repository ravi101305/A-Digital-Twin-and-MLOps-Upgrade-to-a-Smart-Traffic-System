# Smart Traffic System - Windows Setup Script (PowerShell)
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host "  Smart Traffic System - Windows PowerShell Setup" -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "✓ $pythonVersion found" -ForegroundColor Green

# Remove old venv if it exists
if (Test-Path "venv") {
    Write-Host ""
    Write-Host "[2/5] Removing old virtual environment..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "venv"
    Write-Host "✓ Old venv removed" -ForegroundColor Green
}
else {
    Write-Host ""
    Write-Host "[2/5] Skipping venv removal (no existing venv)" -ForegroundColor Yellow
}

# Create virtual environment
Write-Host ""
Write-Host "[3/5] Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv
Write-Host "✓ Virtual environment created" -ForegroundColor Green

# Activate and upgrade pip
Write-Host ""
Write-Host "[4/5] Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip setuptools wheel 2>&1 | Out-Null
Write-Host "✓ Virtual environment ready" -ForegroundColor Green

# Install dependencies
Write-Host ""
Write-Host "[5/5] Installing dependencies..." -ForegroundColor Yellow
Write-Host "This may take 3-5 minutes..." -ForegroundColor Gray
pip install --prefer-binary -r requirements-dev.txt

# Create required directories
Write-Host ""
Write-Host "Creating required directories..." -ForegroundColor Gray
New-Item -ItemType Directory -Force -Path "models\checkpoints" | Out-Null
New-Item -ItemType Directory -Force -Path "results\simulations" | Out-Null
New-Item -ItemType Directory -Force -Path "mlops\mlruns" | Out-Null
New-Item -ItemType Directory -Force -Path "data\raw" | Out-Null
Write-Host "✓ Directories created" -ForegroundColor Green

# Verify installation
Write-Host ""
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Python version:" -ForegroundColor Yellow
python --version
Write-Host ""
Write-Host "To start the application:" -ForegroundColor Green
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "  streamlit run main.py" -ForegroundColor White
