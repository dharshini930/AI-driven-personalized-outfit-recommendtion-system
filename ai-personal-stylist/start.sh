#!/bin/bash
# One-command startup script for AI Personal Stylist

echo "🚀 Starting AI Personal Stylist..."

# Start backend
cd backend
python -m venv venv 2>/dev/null || true
source venv/bin/activate
pip install -r requirements.txt -q
python manage.py makemigrations --no-input -q
python manage.py migrate --no-input -q
echo "✅ Backend ready — http://localhost:8000"
python manage.py runserver &
BACKEND_PID=$!

# Start frontend
cd ../frontend
npm install -q
echo "✅ Frontend ready — http://localhost:3000"
npm start &
FRONTEND_PID=$!

echo ""
echo "✦ AI Personal Stylist is running!"
echo "  Frontend: http://localhost:3000"
echo "  Backend:  http://localhost:8000"
echo "  Press Ctrl+C to stop both servers"

wait $BACKEND_PID $FRONTEND_PID
