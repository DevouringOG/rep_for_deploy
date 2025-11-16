@echo off
echo.
echo ================================================================
echo   🌐 Starting Dreaimy AI Frontend
echo ================================================================
echo.

cd /d D:\PythonProjects\DreamBookAI\frontend

echo Current directory:
cd
echo.

echo Checking package.json...
if exist package.json (
    echo ✅ package.json found
) else (
    echo ❌ package.json NOT found!
    echo Wrong directory?
    pause
    exit /b 1
)
echo.

echo 🚀 Starting development server on port 5173...
echo.
echo Frontend will be available at: http://localhost:5173
echo Press Ctrl+C to stop
echo.
echo ================================================================
echo.

npm run dev -- --port 5173 --host

pause
