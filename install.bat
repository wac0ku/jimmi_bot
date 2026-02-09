@echo off
chcp 65001 >nul
title Jimmi Bot - Installation

echo ╔══════════════════════════════════════════════════════════════════╗
echo ║           JIMMI BOT - INSTALLATION                               ║
echo ║           Natürliche Sprache für Ihren PC                        ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [FEHLER] Python ist nicht installiert!
    echo Bitte installieren Sie Python 3.11+ von https://python.org
    pause
    exit /b 1
)

echo [1/4] Python gefunden...
python --version

:: Create virtual environment if it doesn't exist
if not exist ".venv" (
    echo [2/4] Erstelle virtuelle Umgebung...
    python -m venv .venv
) else (
    echo [2/4] Virtuelle Umgebung existiert bereits...
)

:: Activate virtual environment
echo [3/4] Aktiviere virtuelle Umgebung...
call .venv\Scripts\activate.bat

:: Install dependencies
echo [4/4] Installiere Abhängigkeiten...
pip install -q -r requirements.txt
pip install -q -e .

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║           INSTALLATION ABGESCHLOSSEN!                            ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
echo WICHTIG: Setzen Sie Ihren Groq API Key in der .env Datei:
echo          GROQ_API_KEY=your_key_here
echo.
echo Holen Sie sich einen kostenlosen Key: https://console.groq.com
echo.
echo Starten Sie den Bot mit: start.bat
echo.
pause
