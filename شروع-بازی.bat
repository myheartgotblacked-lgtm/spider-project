@echo off
cd /d "%~dp0"
echo Starting the spider co-op game server on port 3180...
echo Keep this window open while you play.
node server.js
echo.
echo The game server has stopped. Press any key to close this window.
pause >nul
