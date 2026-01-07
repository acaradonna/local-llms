#!/bin/bash
# Setup script for local LLM environment

set -e

echo "=================================="
echo "Local LLM Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python found"
echo ""

# Create virtual environment (optional but recommended)
read -p "Create a virtual environment? (recommended) [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
    echo ""
    echo "To activate it, run:"
    echo "  source venv/bin/activate"
    echo ""
    read -p "Activate now and continue? [y/N] " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        source venv/bin/activate
    fi
fi

# Install dependencies
echo "Installing dependencies..."
echo "This may take 5-10 minutes..."
echo ""

pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "✅ Dependencies installed successfully!"
echo ""

# Check hardware
echo "Checking hardware capabilities..."
python3 scripts/check_hardware.py

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "  1. Check available models: python scripts/list_models.py"
echo "  2. Run your first model: python scripts/run_mistral.py"
echo "  3. Start chatting: python scripts/chat.py"
echo "  4. Read QUICKSTART.md for more info"
echo ""
echo "Happy experimenting! 🚀"


