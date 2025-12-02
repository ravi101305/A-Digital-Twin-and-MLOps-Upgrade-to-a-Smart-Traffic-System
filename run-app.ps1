# Smart Traffic System - App Launcher (PowerShell)
Write-Host "Activating virtual environment and starting app..." -ForegroundColor Cyan
& ".\venv\Scripts\Activate.ps1"
Write-Host "Starting Streamlit app..." -ForegroundColor Yellow
streamlit run main.py
