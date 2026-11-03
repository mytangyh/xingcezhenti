@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto python
py -3.12 setup_workbench.py %*
goto finish
:python
where python >nul 2>nul
if errorlevel 1 goto missing
python setup_workbench.py %*
goto finish
:missing
echo Python 3.12 is required. Install it, then reopen this window.
pause
exit /b 2
:finish
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" pause
exit /b %RESULT%
