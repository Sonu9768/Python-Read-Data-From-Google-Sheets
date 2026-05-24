@echo off
title Local Dashboard - Google Sheets Reader

echo Checking Frontend Dependencies...
cd dashboard-ui
if not exist "node_modules\" (
    echo Installing React dependencies, please wait...
    call npm install
)
cd ..

echo Starting Local API...
start "Local Backend API" cmd /c "python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000"

echo Starting Local React Frontend...
cd dashboard-ui
start "Local React Frontend" cmd /c "npm run dev -- --open"

echo.
echo Dashboard is starting!
pause
