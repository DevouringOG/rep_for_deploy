@echo off
echo.
echo ================================================================
echo   🌙 Dreaimy AI - Frontend Launch Script
echo ================================================================
echo.

REM Check if we're in the right directory
if not exist "package.json" (
    echo ❌ Error: package.json not found
    echo    Please run this script from the frontend/ directory
    echo.
    pause
    exit /b 1
)

echo ✅ Found package.json
echo.

REM Check if Node.js is installed
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js is not installed!
    echo.
    echo 📥 Please install Node.js from https://nodejs.org/
    echo    Download version 18 or higher
    echo.
    pause
    exit /b 1
)

echo ✅ Node.js is installed
node --version
echo.

REM Check if npm is available
where npm >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ npm is not available
    pause
    exit /b 1
)

echo ✅ npm is available
npm --version
echo.

REM Check if node_modules exists
if not exist "node_modules" (
    echo 📦 Installing dependencies...
    echo    This will take 1-2 minutes on first run
    echo.
    call npm install
    if %errorlevel% neq 0 (
        echo.
        echo ❌ npm install failed
        pause
        exit /b 1
    )
    echo.
    echo ✅ Dependencies installed successfully!
    echo.
) else (
    echo ✅ Dependencies already installed
    echo.
)

echo ================================================================
echo   🚀 Starting Development Server...
echo ================================================================
echo.
echo   Frontend will be available at: http://localhost:3000
echo   API (backend) should be at:     http://localhost:8000
echo.
echo   Press Ctrl+C to stop the server
echo.
echo ================================================================
echo.

REM Start the dev server
npm run dev
