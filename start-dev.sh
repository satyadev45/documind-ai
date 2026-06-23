#!/bin/bash

echo "🚀 Starting DocuMind AI..."

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

# Kill any existing processes on ports 3000 and 8000
echo -e "${BLUE}Cleaning up existing processes...${NC}"
lsof -ti:3000 | xargs kill -9 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Start backend
echo -e "${BLUE}Starting backend on port 8000...${NC}"
cd backend
source venv/bin/activate
python main.py &
BACKEND_PID=$!

# Start frontend
echo -e "${BLUE}Starting frontend on port 3000...${NC}"
cd ../frontend
npm start &
FRONTEND_PID=$!

echo -e "${GREEN}✅ Services started!${NC}"
echo -e "${BLUE}Backend PID: $BACKEND_PID${NC}"
echo -e "${BLUE}Frontend PID: $FRONTEND_PID${NC}"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for both processes
wait
