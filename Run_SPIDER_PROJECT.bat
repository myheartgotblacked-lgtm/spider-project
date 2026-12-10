@echo off
setlocal
title SPIDER PROJECT 2.0
cd /d "%~dp0"

echo ==========================================
echo          SPIDER PROJECT 2.0
echo ==========================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 -m pip install -r requirements.txt
    if errorlevel 1 goto install_error
    py -3 main.py
    goto finished
)

where python >nul 2>nul
if %errorlevel%==0 (
    python -m pip install -r requirements.txt
    if errorlevel 1 goto install_error
    python main.py
    goto finished
)

echo Python was not found. Install Python and enable PATH.
goto end

:install_error
echo Dependency installation failed. Check your internet connection and Python setup.
goto end

:finished
if errorlevel 1 echo SPIDER PROJECT exited with an error.

:end
echo.
pause
endlocal
