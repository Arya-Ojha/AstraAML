@echo off
echo Starting AML Detection System...
echo.
echo This will start both the backend API and frontend UI
echo Backend will run on: http://localhost:8000
echo Frontend will run on: http://localhost:3000
echo.
echo Starting backend API...
start "AML Backend" cmd /k "cd /d "%~dp0backend" && python -m uvicorn src.api.main:app --reload --port 8000"
timeout /t 5 /nobreak >nul
echo Starting frontend UI...
start "AML Frontend" cmd /k "cd /d "%~dp0\frontend" && python server.py"
echo.
echo Both services are starting...
echo Backend API: http://localhost:8000
echo Frontend UI: http://localhost:3000
echo.
echo Check the opened terminal windows for status
pause
