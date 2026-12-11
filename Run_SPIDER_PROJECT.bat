@echo off
rem ============================================================
rem   SPIDER PROJECT launcher - created by Arian (ArianIsHere)
rem   Double-click to open the app, or run from CMD:
rem     Run_SPIDER_PROJECT.bat --version
rem     Run_SPIDER_PROJECT.bat --status
rem     Run_SPIDER_PROJECT.bat --scan "C:\Users\me\Downloads"
rem ============================================================
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo [SPIDER] Python was not found. Install Python 3.10+ and tick "Add Python to PATH".
    pause
    exit /b 1
)

rem Install dependencies only when they are missing (works offline after the first run).
%PY% -c "import PySide6, psutil" >nul 2>nul
if errorlevel 1 (
    echo [SPIDER] Installing dependencies...
    %PY% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [SPIDER] Dependency installation failed. Check your internet connection.
        pause
        exit /b 1
    )
)

rem The version always comes from core\version.py, so CMD and the app never disagree.
set "SPIDER_VERSION=?"
for /f "usebackq delims=" %%V in (`%PY% main.py --short-version`) do set "SPIDER_VERSION=%%V"
title SPIDER PROJECT v%SPIDER_VERSION% - by Arian

rem Any arguments go straight to the command line mode.
if "%~1"=="" goto gui
%PY% main.py %*
exit /b

:gui

echo ==========================================
echo      SPIDER PROJECT  v%SPIDER_VERSION%
echo      created by Arian
echo ==========================================
echo.
%PY% main.py
if errorlevel 1 (
    echo.
    echo [SPIDER] The app exited with an error. Read the message above.
    pause
)
endlocal
