@echo off
cd /d "%~dp0"
title SPUM Dorms - Camera Agent (127.0.0.1:5000)
venv\Scripts\python.exe server.py
pause
