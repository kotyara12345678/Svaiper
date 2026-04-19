@echo off
echo [Svaiper Bot] Starting Dating Bot...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created.
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install/update dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt -q

REM Check if BOT_TOKEN is set
if not defined BOT_TOKEN (
    echo.
    echo WARNING: BOT_TOKEN environment variable is not set!
    echo Please set it: set BOT_TOKEN=your_token_here
    echo Or edit config.py with your token
    echo.
)

REM Run the bot
echo.
echo [Svaiper Bot] Bot is starting...
python main.py

pause
