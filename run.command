#!/bin/bash
# SCOPE – double-click this file to start the app.
# It opens your browser automatically and uses the venv without any setup.

# Change to the directory containing this script
cd "$(dirname "$0")"

PYTHON="$(pwd)/venv/bin/python"

# If venv doesn't exist yet, build it first
if [ ! -f "$PYTHON" ]; then
    echo "First-time setup: creating virtual environment..."
    python3 -m venv venv
    venv/bin/pip install -q -r requirements.txt
    echo "Setup complete."
fi

echo ""
echo "Starting SCOPE..."
echo "Open your browser to: http://127.0.0.1:8050"
echo "Press Ctrl+C in this window to stop the server."
echo ""

# Open browser after a short delay (gives Flask time to start)
(sleep 3 && open "http://127.0.0.1:8050") &

# Run the app using the venv Python directly – no 'source' needed
"$PYTHON" app.py
