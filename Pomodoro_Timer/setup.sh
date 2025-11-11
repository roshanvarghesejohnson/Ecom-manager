#!/bin/bash
# Setup script for Pomodoro Timer

echo "🍅 Setting up Pomodoro Timer..."
echo ""
echo "Note: Tkinter must be installed separately as a system package."
echo "Run: sudo apt-get install python3-tk"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "To run the GUI application:"
echo "  ./launch.sh"
echo ""
echo "Or manually:"
echo "  source venv/bin/activate"
echo "  python3 pomodoro_gui.py"
echo ""
