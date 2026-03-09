@echo off
:: SCOPE – double-click this file on Windows to start the app.

cd /d "%~dp0"

set PYTHON=venv\Scripts\python.exe

:: First-time setup if venv doesn't exist
if not exist "%PYTHON%" (
    echo First-time setup: creating virtual environment...
    python -m venv venv
    venv\Scripts\pip install -q -r requirements.txt
    echo Setup complete.
)

echo.
echo Starting SCOPE...
echo Open your browser to: http://127.0.0.1:8050
echo Close this window to stop the server.
echo.

:: Open browser after a delay
start "" /b cmd /c "timeout /t 3 >nul && start http://127.0.0.1:8050"

:: Run app
"%PYTHON%" app.py
pause
