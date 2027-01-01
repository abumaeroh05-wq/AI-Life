@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul || (echo Python 3.11+ is required. & pause & exit /b 1)
where node >nul 2>nul || (echo Node.js 20+ is required. & pause & exit /b 1)
where npm >nul 2>nul || (echo npm is required. & pause & exit /b 1)
if not exist "backend\.venv\Scripts\python.exe" python -m venv backend\.venv
call backend\.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
if errorlevel 1 (echo Backend dependency installation failed. & pause & exit /b 1)
if not exist "frontend\node_modules" (
  cd frontend
  call npm install
  if errorlevel 1 (echo Frontend dependency installation failed. & pause & exit /b 1)
  cd ..
)
start "AI Life Backend" /D "%~dp0backend" "%~dp0backend\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
cd frontend
call npm run dev
