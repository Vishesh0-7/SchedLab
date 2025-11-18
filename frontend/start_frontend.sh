#!/bin/bash

echo "Starting OS Scheduler Frontend..."
echo

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed or not in PATH"
    echo "Please install Node.js 16+ and try again"
    exit 1
fi

# Check if we're in the frontend directory
if [ ! -f "package.json" ]; then
    echo "ERROR: package.json not found"
    echo "Please run this script from the frontend directory"
    exit 1
fi

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to install dependencies"
        exit 1
    fi
fi

# Start the development server
echo
echo "Starting React development server..."
echo "Frontend will be available at: http://localhost:5173"
echo "Backend should be running at: http://localhost:8000"
echo
echo "Press Ctrl+C to stop the server"
echo

npm run dev