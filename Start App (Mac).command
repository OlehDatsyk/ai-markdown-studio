#!/bin/bash
# =========================================================
# AI Markdown Studio - macOS Launcher
# Double-click this file (or run `bash "Start App (Mac).command"`)
# to set up and launch the application.
# =========================================================
cd "$(dirname "$0")"

echo "================================================================="
echo "  AI Markdown Studio - macOS Launcher (Was made by Oleh Datsyk)"
echo "================================================================="
echo

# --- Check Python is installed ---
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 was not found."
    echo "Install it from https://www.python.org/downloads/ or via Homebrew:"
    echo "    brew install python@3.13"
    read -p "Press Enter to exit..."
    exit 1
fi

# --- Create virtual environment if missing ---
if [ ! -d "venv" ]; then
    echo "[1/4] Creating virtual environment..."
    python3 -m venv venv
else
    echo "[1/4] Virtual environment already exists, skipping."
fi

# --- Activate virtual environment ---
echo "[2/4] Activating virtual environment..."
source venv/bin/activate

# --- Install dependencies ---
echo "[3/4] Installing dependencies (this may take a minute)..."
pip install --upgrade pip > /dev/null
pip install -r requirements.txt

# --- Verify .env exists ---
if [ ! -f ".env" ]; then
    echo
    echo "[WARNING] No .env file found. Copying .env.example to .env."
    cp .env.example .env
    echo "Please edit .env and add your API keys, then re-run this script."
fi

# --- Launch the application ---
echo "[4/4] Starting AI Markdown Studio..."
echo
echo "The app will be available at http://localhost:3003"
echo "Press CTRL+C to stop the server."
echo
uvicorn app:app --host 0.0.0.0 --port 3003 --reload

read -p "Press Enter to close this window..."
