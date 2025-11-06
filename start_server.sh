#!/bin/bash
# Quick start script for the Flask web application

echo "🚀 Starting Sora Video Generation Manager..."
echo ""

# Check if API key is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  Warning: OPENAI_API_KEY not set"
    echo "   Set it with: export OPENAI_API_KEY='your-key-here'"
    echo ""
fi

# Install dependencies if needed
if ! python -c "import flask" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    echo ""
fi

# Start the server
echo "🌐 Starting web server on http://localhost:5001"
echo "   (Using port 5001 to avoid conflict with macOS AirPlay)"
echo "   Press Ctrl+C to stop"
echo ""
python app.py

