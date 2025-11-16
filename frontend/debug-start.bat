@echo off
cd /d D:\PythonProjects\DreamBookAI\frontend

echo Testing npm and node...
node --version
npm --version
echo.

echo Starting dev server with verbose output...
npm run dev -- --debug

pause
