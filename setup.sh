#!/bin/bash
# Unified setup script for Hands-Free Media Control
# This script sets up the environment and installs all required dependencies

set -e  # Exit on error

echo "=========================================="
echo "Hands-Free Media Control Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

echo "Found Python $PYTHON_VERSION"

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 9 ]); then
    echo "ERROR: Python 3.9 or higher is required."
    echo "Please install Python 3.9+ and try again."
    exit 1
fi

# Create virtual environment
echo ""
echo "Setting up virtual environment..."
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip --quiet
echo "✓ pip upgraded"

# Install dependencies based on Python version
echo ""
echo "Installing dependencies..."

if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -eq 9 ]; then
    echo "Python 3.9 detected - using compatibility mode (excluding JAX)..."
    echo ""
    echo "Installing base packages..."
    pip install opencv-python>=4.8.0 --quiet
    pip install numpy>=1.24.0 --quiet
    echo "✓ OpenCV and NumPy installed"
    
    echo ""
    echo "Installing MediaPipe (without JAX dependencies)..."
    pip install mediapipe==0.10.14 --no-deps --quiet
    pip install absl-py attrs flatbuffers protobuf --quiet
    echo "✓ MediaPipe installed"
else
    echo "Python 3.10+ detected - using standard installation..."
    pip install -r requirements.txt --quiet
    echo "✓ All dependencies installed"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "IMPORTANT: Activate the virtual environment before running the application:"
echo ""
echo "  source venv/bin/activate"
echo ""
echo "Then you can run the application:"
echo "  python src/main.py --video path/to/video.mp4"
echo ""
echo "Or test gesture detection only:"
echo "  python src/main.py"
echo ""
echo "To deactivate the virtual environment later:"
echo "  deactivate"
echo ""

