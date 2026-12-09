@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
where python >nul 2>nul
if %errorlevel%==0 (python serve.py %*) else (py serve.py %*)
if errorlevel 1 pause
