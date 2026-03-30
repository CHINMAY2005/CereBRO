@echo off
title CereBro Learning Companion
cd /d "%~dp0"
call venv\Scripts\activate.bat
venv\Scripts\python.exe -m app.main
pause
