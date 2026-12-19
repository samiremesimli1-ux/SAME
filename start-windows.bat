@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run setup-windows.bat first. & pause & exit /b 1)
.venv\Scripts\python.exe -X utf8 -m backend.launch
pause
