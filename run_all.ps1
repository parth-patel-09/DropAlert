# PowerShell runner for running FastAPI and Worker simultaneously
Write-Host "=========================================================" -ForegroundColor Cyan
Write-Host "  Starting Automated Price Drop Alert Tracker" -ForegroundColor Cyan
Write-Host "=========================================================" -ForegroundColor Cyan

Write-Host "`n[1/2] Starting FastAPI Server on http://127.0.0.1:8000..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Write-Host 'Price Tracker API Server' -ForegroundColor Cyan; uvicorn main:app --reload --port 8000"

Start-Sleep -Seconds 2

Write-Host "[2/2] Starting Background Worker..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Write-Host 'Price Tracker Automation Worker' -ForegroundColor Green; python worker.py"

Write-Host "`nBoth API and Worker have been launched in separate PowerShell windows!" -ForegroundColor Green
Write-Host "API Swagger Documentation: http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host "=========================================================" -ForegroundColor Cyan
