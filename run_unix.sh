#!/bin/bash
# Chatbot System - Linux/macOS Startup Script

echo "================================"
echo "AI Chatbot System - Startup"
echo "================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org"
    exit 1
fi

echo "[1/4] Checking virtual environment..."
if [ ! -d "venv" ]; then
    echo "[2/4] Creating virtual environment..."
    python3 -m venv venv
else
    echo "[2/4] Virtual environment exists"
fi

echo "[3/4] Activating virtual environment..."
source venv/bin/activate

echo "[4/4] Installing/verifying dependencies..."
pip install -r requirements.txt > /dev/null 2>&1

echo ""
echo "================================"
echo "Starting Chatbot Server..."
echo "================================"
echo ""
echo "Note: First run may take 30 seconds to load AI model..."
echo ""

# Run the Flask server
python app.py
