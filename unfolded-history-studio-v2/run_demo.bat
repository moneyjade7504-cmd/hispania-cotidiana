@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
where ffmpeg >nul 2>nul
if errorlevel 1 (
 echo Please install FFmpeg and add it to PATH.
 exit /b 1
)
.venv\Scripts\python.exe -m engine.render examples/project.json -o outputs/demo.mp4 --width 1280 --height 720 --fps 24
