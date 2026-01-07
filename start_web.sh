#!/bin/bash
# Convenience script to start both backend and frontend servers

echo "Starting Local LLM Web Interface..."
echo ""

# Check if Python dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "❌ FastAPI not found. Installing dependencies..."
    pip install -r requirements.txt
fi

# Check if Node modules are installed
if [ ! -d "web/node_modules" ]; then
    echo "❌ Node modules not found. Installing..."
    cd web && npm install && cd ..
fi

echo "✅ Dependencies ready"
echo ""
echo "Starting backend server on http://localhost:8000"
echo "Starting frontend server on http://localhost:5173"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Start backend in background
python -m uvicorn server.main:app --reload --port 8000 &
BACKEND_PID=$!

# Start frontend in background
cd web && npm run dev &
FRONTEND_PID=$!

# Wait for Ctrl+C
trap "echo ''; echo 'Stopping servers...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT

# Keep script running
wait

