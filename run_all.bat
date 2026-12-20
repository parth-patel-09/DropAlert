@echo off
TITLE Automated Price Drop Alert Tracker Runner
echo =========================================================
echo   Starting Automated Price Drop Alert Tracker
echo =========================================================
echo.
echo [1/2] Launching FastAPI server (http://127.0.0.1:8000)...
start "Price Tracker API" cmd /k "uvicorn main:app --reload --port 8000"

timeout /t 2 /nobreak >nul

echo [2/2] Launching Background Worker...
start "Price Tracker Worker" cmd /k "python worker.py"

echo.
echo Both API and Worker are running in their respective windows!
echo To view API documentation, open: http://127.0.0.1:8000/docs
echo =========================================================
pause
