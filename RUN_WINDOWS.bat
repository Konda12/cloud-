@echo off
setlocal
cd /d "%~dp0"
if not exist .env (
  copy .env.example .env
  echo Created .env. Edit it with your NEW API keys, then run this file again.
  pause
  exit /b 1
)
if not exist .venv (
  py -3 -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
start "AI HomeChef API" cmd /k "call .venv\Scripts\activate.bat ^& python -m uvicorn voice_video.backend.main:app --reload --port 8000"
cd voice_video\frontend
if not exist node_modules npm install
npm run dev
