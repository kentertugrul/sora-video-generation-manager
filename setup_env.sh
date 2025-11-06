#!/bin/bash
# Setup script for Sora Video Creation

# Set the API key in the current shell
# IMPORTANT: Replace with your actual API key from .env file or environment
export OPENAI_API_KEY="${OPENAI_API_KEY:-your-openai-api-key-here}"

echo "✅ API key set for this session"
echo ""
echo "To make it permanent, add this line to your ~/.zshrc:"
echo "export OPENAI_API_KEY=\"your-api-key-here\""
echo ""
echo "Or create a .env file in this directory with:"
echo "OPENAI_API_KEY=your-api-key-here"
echo ""
echo "Or use the .env.example file as a template:"
echo "cp .env.example .env"
echo "# Then edit .env with your actual API key"
