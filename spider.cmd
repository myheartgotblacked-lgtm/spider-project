@echo off
rem SPIDER PROJECT command line shortcut - created by Arian
rem Usage from CMD inside this folder:  spider --version  ^|  spider --status  ^|  spider --scan "path"
setlocal
cd /d "%~dp0"
where py >nul 2>nul && (py -3 main.py %* & exit /b) 
python main.py %*
