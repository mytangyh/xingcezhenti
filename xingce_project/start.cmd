@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto missing
".venv\Scripts\python.exe" start_workbench.py --open-browser %*
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" pause
exit /b %RESULT%
:missing
echo Run setup.cmd first. See QUICKSTART.md for private content recovery.
pause
exit /b 2
