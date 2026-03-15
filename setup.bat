@echo off
echo Installing Stock SIP Calculator...
echo.

echo Step 1: Installing React dependencies...
cd frontend
call npm install
if errorlevel 1 (
    echo Failed to install npm packages. Make sure Node.js is installed.
    pause
    exit /b 1
)

cd ..

echo.
echo Installation complete!
echo.
echo To run the application:
echo 1. In terminal 1: npm run dev (in the frontend folder)
echo 2. In terminal 2: python app.py (in the main folder)
echo.
echo Then open http://localhost:3000 in your browser
pause
