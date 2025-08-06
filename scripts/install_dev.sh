#!/bin/bash
# Development environment setup script

set -e

echo "Setting up CCPM development environment..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install development dependencies
echo "Installing development dependencies..."
pip install -r requirements/dev.txt
pip install -r requirements/test.txt

# Install package in editable mode
echo "Installing CCPM in editable mode..."
pip install -e .

echo "Development environment setup complete!"
echo "Activate the virtual environment with: source venv/bin/activate"