# Jimmi Bot

Ein lokaler, DSGVO-konformer KI-Chat-Bot zur Automatisierung von Office-Aufgaben.

[![CI](https://github.com/your-username/jimmi_bot/actions/workflows/ci.yml/badge.svg)](https://github.com/your-username/jimmi_bot/actions/workflows/ci.yml)

## Features

- **Lokal & Sicher**: Läuft komplett auf Ihrer Maschine. Nutzt Ollama für offline KI.
- **DSGVO-konform**: Keine Datenübertragung an externe Cloud-Dienste. Explizite Zustimmung bei Dateizugriff.
- **Interaktiv & Schnell**: Nutzen Sie den Bot im Chat-Modus oder für einzelne Befehle.
- **Erweiterbar**: Fügen Sie einfach neue Befehle und Tools über Plugins hinzu.

## Installation

1.  **Abhängigkeiten installieren:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Ollama einrichten:**
    - Installieren Sie [Ollama](https://ollama.com/).
    - Laden Sie das KI-Modell herunter:
      ```bash
      ollama pull phi3:mini
      ```

3.  **Bot installieren:**
    Installieren Sie das Paket im bearbeitbaren Modus, um es als globales CLI-Tool verfügbar zu machen:
    ```bash
    pip install -e .
    ```

## Nutzung

**Interaktiver Modus:**
```bash
jimmi_bot chat
```

**Einzelner Befehl:**
```bash
jimmi_bot run "Summiere Spalte B in der Datei arbeit.xlsx"
```