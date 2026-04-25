@echo off
title Sleep App Backend
cd /d "%~dp0"
uv run main.py run
if errorlevel 1 pause
