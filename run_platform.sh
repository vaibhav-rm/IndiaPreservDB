#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

# Detect Local IP Address
LOCAL_IP=$(hostname -I | awk '{print $1}')
if [ -z "$LOCAL_IP" ]; then
  LOCAL_IP="127.0.0.1"
fi

echo "=========================================================="
echo "          ScanSafe Platform Orchestrator                  "
echo "=========================================================="
echo "Detected Local LAN IP: $LOCAL_IP"
echo ""

# Terminate existing services on our ports to prevent conflicts
echo "[1/4] Stopping existing services on ports 8000, 5173, and 8081..."
fuser -k 8000/tcp 2>/dev/null || true
fuser -k 5173/tcp 2>/dev/null || true
fuser -k 8081/tcp 2>/dev/null || true
sleep 1

# Start Backend API
echo "[2/4] Starting FastAPI Backend (Port 8000)..."
cd backend
export PYTHONPATH=$PYTHONPATH:$(pwd)/..
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Start Web Client
echo "[3/4] Starting React Web App (Port 5173)..."
cd web
npm run dev -- --host 0.0.0.0 --port 5173 > web.log 2>&1 &
WEB_PID=$!
cd ..

# Start Mobile App Metro Bundler
echo "[4/4] Starting Expo Mobile App (Port 8081)..."
cd app
npx expo start --clear > expo.log 2>&1 &
EXPO_PID=$!
cd ..

# Trap shutdown signals
cleanup() {
    echo ""
    echo "=========================================================="
    echo "Shutting down all ScanSafe services..."
    echo "=========================================================="
    kill $BACKEND_PID $WEB_PID $EXPO_PID 2>/dev/null || true
    echo "Done!"
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT

echo ""
echo "=========================================================="
echo "🎉 ScanSafe Platform is fully operational!"
echo "----------------------------------------------------------"
echo "🌐 Web Dashboard: http://localhost:5173"
echo "🔌 Backend API:   http://$LOCAL_IP:8000"
echo "📱 Mobile App:    exp://$LOCAL_IP:8081"
echo "=========================================================="
echo "Press Ctrl+C to shut down all processes."
echo "=========================================================="
echo ""

# Keep running
wait
