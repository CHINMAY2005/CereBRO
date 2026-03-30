@echo off
setlocal
title AI Desktop Assistant - Installer
cd /d "%~dp0"

echo ==========================================
echo   AI Desktop Assistant Setup
echo ==========================================
echo.

:: 1. Check for Python
echo [1/4] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python 3.10 or newer from python.org and try again.
    pause
    exit /b 1
)
echo [OK] Python found.
echo.

:: 2. Create Virtual Environment
echo [2/4] Setting up Python virtual environment...
if not exist venv (
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created.
) else (
    echo [OK] Virtual environment already exists.
)
echo.

:: 3. Install Dependencies
echo [3/4] Installing required Python packages...
call venv\Scripts\activate.bat
pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies. Check requirements.txt.
    pause
    exit /b 1
)
echo [OK] Dependencies installed successfully.
echo.

:: 4. Check for Ollama & Download Models
echo [4/4] Checking Ollama installation and pulling models...
ollama --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Ollama is not installed or not running.
    echo The assistant requires Ollama to run local LLMs.
    echo Please download it from https://ollama.com/ and start it.
    echo Also ensure you pull the required models manually:
    echo ollama pull phi3:mini
    echo ollama pull nomic-embed-text
) else (
    echo [OK] Ollama is running.
    echo Pulling conversational model (phi3:mini)...
    ollama pull phi3:mini
    echo Pulling embedding model (nomic-embed-text) for documents...
    ollama pull nomic-embed-text
)
echo.

echo ==========================================
echo   Setup Complete!
echo ==========================================
echo You can now launch the application by double-clicking 'launch.bat'
echo.
pause
