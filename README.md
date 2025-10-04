# Jimmi Bot

Ein schneller, lokaler und DSGVO-konformer KI-Chat-Bot zur Automatisierung von täglichen Büro-Aufgaben.

[![CI](https://github.com/your-username/jimmi-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/your-username/jimmi-bot/actions/workflows/ci.yml)
[![PyPI version](https://badge.fury.io/py/jimmi-bot.svg)](https://badge.fury.io/py/jimmi-bot)

## Features

- **🚀 Schnell & Effizient**: Optimiert für schnelle Antworten (<2s) mit lokalen, kleinen LLMs.
- **🗣️ Sprachsteuerung**: Nutzen Sie den Bot hands-free über den `voice`-Befehl.
- **🔒 Sicher & Privat**: Läuft 100% offline auf Ihrem System. Holt vor jedem Dateizugriff Ihre explizite Einwilligung ein.
- **🔧 Erweiterbar**: Fügen Sie einfach neue Tools und Befehle über ein Plugin-System hinzu.
- **🤖 Intelligent**: Löst komplexe Aufgaben in Excel, Word, PDF und mehr durch dynamisch generierten Python-Code.

## Installation (< 5 Minuten)

1.  **Ollama einrichten:**
    - Installieren Sie [Ollama](https://ollama.com/).
    - Laden Sie die KI-Modelle herunter:
      ```bash
      ollama pull phi3:mini
      ollama pull gemma2:2b # Optionales Backup-Modell
      ```

2.  **Abhängigkeiten installieren:**
    *Hinweis: Für die Voice-Funktion unter Linux/macOS ist ggf. die Installation von `portaudio` (`sudo apt-get install portaudio19-dev` oder `brew install portaudio`) und `PyAudio` (`pip install PyAudio`) notwendig.*
    ```bash
    pip install -r requirements.txt
    ```

3.  **Bot installieren:**
    Installieren Sie das Paket global im bearbeitbaren Modus:
    ```bash
    pip install -e .
    ```

## Nutzung

**Interaktiver Chat:**
```bash
jimmi_bot interactive
```

**Sprach-Chat:**
```bash
jimmi_bot voice
```

**Einzelner Befehl:**
```bash
jimmi_bot run "Summiere Spalte C in 'umsatz.xlsx'"
```

**Konfiguration ändern:**
```bash
jimmi_bot config model gemma2:2b
```
