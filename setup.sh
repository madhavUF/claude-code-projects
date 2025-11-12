#!/bin/bash

# Setup script for Indian History YouTube Automation

echo "=================================================="
echo "Indian History YouTube Automation - Setup"
echo "=================================================="
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Found Python: $python_version"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your API key!"
    echo "   Open .env and add your ANTHROPIC_API_KEY or OPENAI_API_KEY"
else
    echo "✓ .env file already exists"
fi

# Create logs directory
mkdir -p logs

echo ""
echo "=================================================="
echo "Setup Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Edit .env and add your API key:"
echo "   nano .env  # or use your preferred editor"
echo ""
echo "3. Test the installation:"
echo "   python main.py list"
echo ""
echo "4. Generate your first script:"
echo "   python main.py generate"
echo ""
echo "For more information, see README.md"
echo "=================================================="
