#!/bin/bash
# Setup script for Knowledge Map

set -e

cd "$(dirname "$0")"

echo "=== Knowledge Map Setup ==="

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
echo "Initializing database..."
python scripts/init_db.py

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start the server:"
echo "  source venv/bin/activate"
echo "  python run.py"
echo ""
echo "Then open http://127.0.0.1:8000"
