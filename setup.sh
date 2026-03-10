#!/bin/bash
# Quick Start Script for AI Document Chatbot
# This script helps you get started with the AI Document Chatbot

# Color codes for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}AI Document Chatbot - Quick Start${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Step 1: Check Python version
echo -e "${YELLOW}[1/4] Checking Python version...${NC}"
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "Python version: ${GREEN}${python_version}${NC}"
echo ""

# Step 2: Install dependencies
echo -e "${YELLOW}[2/4] Installing Python dependencies...${NC}"
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Step 3: Check for Ollama
echo -e "${YELLOW}[3/4] Checking Ollama installation...${NC}"
if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✓ Ollama is installed${NC}"
    echo "Start Ollama with: ollama serve"
else
    echo -e "${RED}✗ Ollama not found${NC}"
    echo "Download from: https://ollama.ai"
fi
echo ""

# Step 4: Information
echo -e "${YELLOW}[4/4] Setup summary${NC}"
echo -e "${BLUE}========================================${NC}"
echo -e "Backend:  uvicorn backend.main:app --reload"
echo -e "Frontend: streamlit run frontend/app.py"
echo -e "Ollama:   ollama serve"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${GREEN}Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Start Ollama: ollama serve"
echo "2. In another terminal, start backend: uvicorn backend.main:app --reload"
echo "3. In another terminal, start frontend: streamlit run frontend/app.py"
echo "4. Open browser: http://localhost:8501"
echo ""
