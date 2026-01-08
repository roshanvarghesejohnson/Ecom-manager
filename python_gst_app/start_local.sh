#!/bin/bash
# Local hosting setup script for Python GST App
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Setting up local hosting for Python GST App..."

# Check if .env exists, if not create from example
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from env.example..."
    cp env.example .env
    echo "✅ .env file created. Please review and update if needed."
else
    echo "✅ .env file already exists."
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

echo ""
echo "🐳 Starting backend and database with Docker Compose..."
cd backend
docker compose up --build -d

echo ""
echo "⏳ Waiting for database to be ready..."
sleep 5

echo ""
echo "✅ Backend is starting up!"
echo ""
echo "📋 Service URLs:"
echo "   - Backend API: http://localhost:8000"
echo "   - API Health: http://localhost:8000/api/health"
echo "   - Database: localhost:5433"
echo ""
echo "📝 To view logs:"
echo "   cd backend && docker compose logs -f"
echo ""
echo "🌐 To start the frontend (in a new terminal):"
echo "   cd ../client && npm install && npm run dev"
echo ""
echo "🎉 Setup complete! Backend is running in the background."

