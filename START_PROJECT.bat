@echo off
setlocal
cd /d "%~dp0"
echo Starting Order Risk Intelligence...
echo.
start "Order Risk Backend - port 8000" "%ComSpec%" /k "cd /d ""%~dp0"" && python -m uvicorn backend:app --reload --port 8000"
start "Order Risk Frontend - port 5500" "%ComSpec%" /k "cd /d ""%~dp0frontend"" && python -m http.server 5500"
timeout /t 3 /nobreak >nul
start "" "http://127.0.0.1:5500"
echo Two server windows have been opened. Keep both running while using the site.
