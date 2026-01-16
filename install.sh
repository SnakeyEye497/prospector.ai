#!/bin/bash
# Prospector Installation Script for macOS/Linux
# Run this to set up the complete environment

echo "===================================================="
echo "   PROSPECTOR - Installation Script"
echo "===================================================="
echo ""

# Check Python installation
echo "[1/5] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python not found. Please install Python 3.10 or higher."
    exit 1
fi
python3 --version
echo ""

# Create virtual environment
echo "[2/5] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    echo "Virtual environment created successfully!"
fi
echo ""

# Activate virtual environment and install dependencies
echo "[3/5] Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies."
    exit 1
fi
echo "Dependencies installed successfully!"
echo ""

# Run setup script
echo "[4/5] Running setup script..."
python setup.py
if [ $? -ne 0 ]; then
    echo "ERROR: Setup failed."
    exit 1
fi
echo ""

# Create sample data
echo "[5/5] Creating sample data..."
python main.py create-sample
echo ""

echo "===================================================="
echo "   Installation Complete!"
echo "===================================================="
echo ""
echo "Next steps:"
echo "  1. Activate environment: source venv/bin/activate"
echo "  2. View app info: python main.py info"
echo "  3. Test validation: python main.py validate data/input/sample_companies.csv"
echo "  4. Read QUICKSTART.md for detailed usage"
echo ""
