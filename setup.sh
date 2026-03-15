#!/bin/bash

echo "Installing Stock SIP Calculator..."
echo ""

echo "Step 1: Installing React dependencies..."
cd frontend
npm install
if [ $? -ne 0 ]; then
    echo "Failed to install npm packages. Make sure Node.js is installed."
    exit 1
fi

cd ..

echo ""
echo "Installation complete!"
echo ""
echo "To run the application:"
echo "1. In terminal 1: npm run dev (in the frontend folder)"
echo "2. In terminal 2: python app.py (in the main folder)"
echo ""
echo "Then open http://localhost:3000 in your browser"
