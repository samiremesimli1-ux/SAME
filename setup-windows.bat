@echo off
cd /d "%~dp0"
where ffmpeg >nul 2>nul || (echo Install FFmpeg and add ffmpeg and ffprobe to PATH. & pause & exit /b 1)
where ollama >nul 2>nul || (echo Install Ollama and add it to PATH. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
if errorlevel 1 (echo Install Python 3.12 from python.org. & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if errorlevel 1 (pause & exit /b 1)
ollama pull qwen3:4b
if errorlevel 1 (pause & exit /b 1)
ollama pull qwen2.5vl:3b
if errorlevel 1 (pause & exit /b 1)
echo Setup finished. Run start-windows.bat.
pause
