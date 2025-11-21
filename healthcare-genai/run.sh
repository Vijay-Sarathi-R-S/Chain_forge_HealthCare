#!/bin/bash

echo "Starting Healthcare GenAI Application..."
echo ""
echo "Make sure you have:"
echo "1. Created a .env file with GEMINI_API_KEY"
echo "2. Installed all dependencies: pip install -r requirements.txt"
echo "3. Activated your virtual environment (if using one)"
echo ""
read -p "Press Enter to continue..."

streamlit run app.py

