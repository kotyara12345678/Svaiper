#!/bin/bash

echo "[Svaiper Bot] Starting Dating Bot..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created."
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt -q

# Check if BOT_TOKEN is set
if [ -z "$BOT_TOKEN" ]; then
    echo ""
    echo "WARNING: BOT_TOKEN environment variable is not set!"
    echo "Please set it: export BOT_TOKEN=your_token_here"
    echo "Or edit config.py with your token"
    echo ""
fi

# Run the bot
echo ""
echo "[Svaiper Bot] Bot is starting..."
python main.py
