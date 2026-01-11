#!/bin/bash
# Helper script to launch the Visual UI

# Ensure dependencies are installed
# uv sync

# Run the app
echo "Starting Quantify Stock UI..."
uv run streamlit run src/quantify_stock/ui/app.py
