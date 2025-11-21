#!/bin/bash

# Todo Task Management Dashboard - Setup Script

echo "🚀 Setting up Todo Task Management Dashboard..."

# Check if Python is installed
if ! command -v python &> /dev/null
then
    echo "❌ Python is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python found: $(python --version)"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv .venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/Scripts/activate 2>/dev/null || source .venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
python -m pip install --upgrade pip

# Install requirements
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create templates directory if it doesn't exist
if [ ! -d "templates" ]; then
    echo "📁 Creating templates directory..."
    mkdir templates
fi

# Create data file if it doesn't exist
if [ ! -f "tasks.jsonl" ]; then
    echo "📝 Creating tasks data file..."
    touch tasks.jsonl
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "   1. Activate the virtual environment:"
echo "      - Windows: .venv\\Scripts\\activate"
echo "      - Linux/Mac: source .venv/bin/activate"
echo ""
echo "   2. Run the application:"
echo "      python app.py"
echo ""
echo "   3. Open your browser and navigate to:"
echo "      http://localhost:5000"
echo ""
echo "   4. To run tests:"
echo "      bash run_test.sh"
echo ""
