#!/bin/bash
set -e

echo "🚀 Starting DocuMind AI Development Environment..."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Install system dependencies
echo -e "${BLUE}📦 Installing system dependencies...${NC}"
apt-get update
apt-get install -y tesseract-ocr

# Setup backend
echo -e "${BLUE}🔧 Setting up backend...${NC}"
cd backend

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install -r requirements.txt

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✅ Created .env file. Please update with your OpenAI API key.${NC}"
fi

cd ..

# Setup frontend
echo -e "${BLUE}🔧 Setting up frontend...${NC}"
cd frontend

if [ ! -d "node_modules" ]; then
    npm install
fi

if [ ! -f ".env" ]; then
    cp .env.example .env
fi

cd ..

echo -e "${GREEN}✅ Setup complete!${NC}"
echo -e "${BLUE}📝 Next steps:${NC}"
echo "1. Update backend/.env with your OpenAI API key"
echo "2. Run: ./start-dev.sh"
