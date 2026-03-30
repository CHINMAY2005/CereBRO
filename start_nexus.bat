@echo off
title CereBro Launcher

echo =========================================
echo       Starting CereBro Learning App
echo =========================================

echo.
echo Starting FastAPI Backend Server...
start "CereBro Backend" cmd /k "cd /d "%~dp0" && .\venv\Scripts\activate.bat && python -m uvicorn app.backend.main:app --host 0.0.0.0 --port 8000 --reload"

echo Waiting for backend to start...
timeout /t 3 /nobreak >nul

echo Starting Next.js Web UI...
start "CereBro Web UI" cmd /k "cd /d "%~dp0\web-ui" && npm run dev"

echo Waiting for frontend to start...
timeout /t 5 /nobreak >nul

echo Opening browser...
start http://localhost:3000

echo.
echo =========================================
echo   CereBro is running!
echo   Web UI: http://localhost:3000
echo =========================================
echo.
echo Keep the terminal windows open.
pause
