@echo off
setlocal
cd /d "%~dp0" || exit /b 2
node baseplate-check.mjs
set "result=%errorlevel%"
pause
exit /b %result%
