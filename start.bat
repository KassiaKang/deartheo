@echo off
rem From Vincent, Dear Theo - double-click to start
rem 1) keeps copying new letters from ComfyUI\output\loop  2) serves the page  3) opens the browser
cd /d "%~dp0"
set PY=D:\AImotion\models_in_motion\python\python.exe

start "Dear Theo - sync (keep open)" cmd /k "%PY%" sync_loop.py --watch
start "Dear Theo - server (keep open)" cmd /k "%PY%" -m http.server 8000
timeout /t 3 >nul
start "" http://localhost:8000
