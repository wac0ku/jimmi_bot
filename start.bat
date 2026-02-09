@echo off
chcp 65001 >nul
title Jimmi Bot - NLP CLI

:: Check if .venv exists
if not exist ".venv" (
    echo [FEHLER] Virtuelle Umgebung nicht gefunden!
    echo Bitte führen Sie zuerst install.bat aus.
    pause
    exit /b 1
)

:: Activate virtual environment and start
call .venv\Scripts\activate.bat
jimmi_bot fancy
