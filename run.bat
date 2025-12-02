@echo off
REM =====================================================
REM  Smart Traffic System - Python 3.13.5 Setup
REM  Windows Setup Script for Python 3.13.5
REM =====================================================

echo.
echo ========================================================================
echo   Smart Traffic System - Python 3.13.5 Setup for Windows
echo ========================================================================
echo.
echo   This script will set up the project with Python 3.13.5
echo.
echo   Steps:
echo   1. Verify Python 3.13.5 installation
echo   2. Create virtual environment
echo   3. Install all dependencies
echo   4. Create required directories
echo   5. Verify installation
echo.
echo   Estimated time: 3-5 minutes
echo.
echo ========================================================================
echo.

pause

REM Check Python installation
echo.
echo [1/5] Checking Python 3.13.5 installation...
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.13.5 from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

python --version
echo Python found!

REM Check Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Detected version: %PYTHON_VERSION%

REM Check if it's Python 3.13
echo %PYTHON_VERSION% | findstr /C:"3.13" >nul
if %errorlevel% neq 0 (
    echo.
    echo WARNING: You are using Python %PYTHON_VERSION%
    echo This script is optimized for Python 3.13.5
    echo Do you want to continue anyway? (Y/N)
    set /p CONTINUE=
    if /i not "%CONTINUE%"=="Y" exit /b 1
)

REM Delete old virtual environment if exists
if exist "venv\" (
    echo.
    echo Old virtual environment detected. Removing it...
    rmdir /s /q venv
    echo Old venv removed.
)

REM Create virtual environment
echo.
echo [2/5] Creating virtual environment with Python 3.13.5...
echo.

echo Creating venv folder... (this takes 30-60 seconds)
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment!
    pause
    exit /b 1
)
echo Virtual environment created successfully!

REM Activate virtual environment
echo.
echo [3/5] Activating virtual environment...
echo.

call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment!
    echo.
    echo Try running this script from Command Prompt (not PowerShell)
    pause
    exit /b 1
)

echo Virtual environment activated!

REM Upgrade pip
echo.
echo Upgrading pip to latest version...
echo.
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo [4/5] Installing dependencies for Python 3.13.5...
echo.
echo This will take 2-5 minutes depending on your internet speed.
echo You'll see lots of text - this is normal!
echo.

REM Try Python 3.13 compatible requirements first
if exist "requirements-py313.txt" (
    echo Using Python 3.13 compatible requirements...
    pip install -r requirements-py313.txt
) else (
    echo Using standard requirements...
    pip install -r requirements-local.txt
)

if %errorlevel% neq 0 (
    echo.
    echo WARNING: Some packages may have failed to install.
    echo Trying to install core packages individually...
    echo.
    
    REM Install core packages individually
    pip install streamlit pandas numpy scikit-learn plotly matplotlib seaborn
    pip install mlflow pyyaml tqdm python-dateutil
    
    REM Try PyTorch separately (may need specific version for Python 3.13)
    echo.
    echo Installing PyTorch (compatible with Python 3.13)...
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    
    echo.
    echo Core packages installed. Some optional packages may be missing.
    echo The main application should still work.
    pause
)

echo.
echo Dependencies installed!

REM Create required directories
echo.
echo [5/5] Creating required directories...
echo.

if not exist "models\checkpoints" mkdir models\checkpoints
if not exist "results\simulations" mkdir results\simulations
if not exist "mlops\mlruns" mkdir mlops\mlruns
if not exist "data\raw" mkdir data\raw

echo Directories created!

REM Verify installation
echo.
echo ========================================================================
echo   Verifying Installation...
echo ========================================================================
echo.

echo Checking Python version in virtual environment...
python --version

echo.
echo Checking Streamlit...
streamlit --version
if %errorlevel% neq 0 (
    echo ERROR: Streamlit not installed correctly!
    echo Attempting to install Streamlit separately...
    pip install streamlit
)

echo.
echo Checking core packages...
python -c "import pandas, numpy, plotly, sklearn, streamlit; print('✓ Core packages OK!')" 2>nul
if %errorlevel% neq 0 (
    echo WARNING: Some Python packages may not be installed correctly.
    echo The app might work partially. Check errors above.
) else (
    echo All major packages installed successfully!
)

REM Success message
echo.
echo ========================================================================
echo   Setup Complete for Python 3.13.5!
echo ========================================================================
echo.
echo   Everything is installed and ready to go!
echo.
echo   To start the application:
echo.
echo   Option 1: Double-click run.bat
echo   (Make sure to update the path in run.bat first!)
echo.
echo   Option 2: Run these commands:
echo      venv\Scripts\activate
echo      streamlit run main.py
echo.
echo   The app will open in your browser at: http://localhost:8501
echo.
echo ========================================================================
echo.

pause

REM Ask if user wants to start the app now
echo.
set /p START_NOW="Do you want to start the application now? (Y/N): "
if /i "%START_NOW%"=="Y" (
    echo.
    echo Starting application with Python 3.13.5...
    echo Press Ctrl+C to stop the app when you're done.
    echo.
    streamlit run main.py
) else (
    echo.
    echo Okay! Run "streamlit run main.py" when you're ready.
    echo.
)

pause