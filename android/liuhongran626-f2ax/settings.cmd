@echo off
cd /d "%~dp0"
py -3 -B run.py --settings
if errorlevel 1 pause
