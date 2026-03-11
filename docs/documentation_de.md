# 🚀 Jimmi Bot: Ihr Produktiver Office-Helfer

**Jimmi Bot** ist ein intelligenter KI-Assistent für die Automatisierung von Büroaufgaben. Er nutzt die **Groq API** (Llama 3.3 70B) für natürliche Sprachverarbeitung und eine lokale Werkzeug-Bibliothek für sichere Ausführung.

## ✨ Features

- **🤖 Intelligente Aufgabenlösung**: Natürliche Sprache → automatische Werkzeugauswahl aus der Tool-Registry
- **🖥️ Moderne TUI**: Terminal-Oberfläche mit Sidebar und Chat-Verlauf
- **⬆️ Prompt-History**: Pfeil-Hoch/Runter für vorherige Eingaben
- **🤖 Agent-Modus**: Wählbar zwischen **Überwacht** (mit Bestätigung) und **Autonom** (automatisch)
- **🧠 Thinking Process**: Sichtbare KI-Denkphasen (Verstehen → Planen → Ausführen → Bewerten). JSON komplett versteckt!
- **🧩 Prompt Evaluator**: Nutzt Offline-Semantik, um Dateien intelligent zu finden und Intentionen zu klassifizieren.
- **🔄 Multi-Step Tasks**: Zerlegt komplexe Prompts ("...mache X und dann Y...") automatisch in Teilschritte.
- **💻 Terminal-Steuerung**: Systembefehle per natürlicher Sprache
- **📂 Dateiverwaltung**: Dateien im sandboxed Arbeitsbereich verwalten (`~/.jimmi_bot/workspace`)
- **📊 Datenanalyse & Office**: Excel, Word, PDF, Diagramme
- **🗓️ Kalender**: `.ics`-Termine lesen
- **🌐 Web-Suche**: Google-Suchen direkt aus dem Terminal
- **🔒 Sicherheit**: Sandboxed Workspace, Befehl-Blacklist, verschlüsselte API-Keys
- **🔊 Sprachsteuerung**: Spracheingabe und -ausgabe

## ⚙️ Funktionsweise

Jimmi Bot nutzt die **Groq API** mit **Llama 3.3 70B**, um Ihre natürlichen Sprachanweisungen zu verstehen. Das LLM wählt das passende Werkzeug aus der Tool-Registry und generiert einen JSON-Plan, der lokal ausgeführt wird.

## 📦 Installation

### Schnellstart (Windows)

1. **`install.bat`** doppelklicken → Erstellt venv und installiert Abhängigkeiten
2. Groq API Key in `.env` eintragen
3. **`start.bat`** doppelklicken → Startet die TUI

### Manuell

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS/Linux

pip install -r requirements.txt
pip install -e .
```

## 🚀 Nutzung

```bash
# Fancy TUI (Empfohlen)
jimmi_bot fancy

# Interaktiver Chat
jimmi_bot interactive

# Einzelner Befehl
jimmi_bot run "Öffne den Taschenrechner"

# Sprachmodus
jimmi_bot voice

# Agent-Modus umschalten
jimmi_bot config agent-mode autonomous    # Agent übernimmt
jimmi_bot config agent-mode supervised    # Sie bestätigen

# Werkzeuge anzeigen
jimmi_bot list-tools
```

### PC-Steuerung per Sprache

### PC-Steuerung & Komplexe Aufgaben

- "Zeige mir alle Dateien im Workspace"
- "Lies die Datei report.txt und fasse sie zusammen"
- "Suche im Internet nach Python News und erstelle dann ein Word-Dokument daraus" (Multi-Step Task)

> ⚠️ **WARNUNG**: Der Bot führt Befehle in Ihrem Namen aus. Nutzen Sie dies mit Bedacht!

## 🛠️ Werkzeuge

| Kategorie | Werkzeuge |
|-----------|-----------|
| Sprachausgabe | `say` |
| Dateien | `list_files_in_directory`, `read_text_file`, `search_string_in_file` |
| Office | `sum_excel_column`, `sort_excel_file`, `filter_excel_file`, `read_word_document`, `read_pdf_document`, `create_word_document` |
| Kalender | `get_upcoming_ics_events` |
| Diagramme | `create_bar_chart` |
| Web-Suche | `google_search` |
| E-Mail | `send_email` |
| System | `execute_terminal_command`, `get_system_info`, `manage_clipboard`, `list_processes` |

## Tastenkürzel (TUI)

- `Strg+C`: Beenden
- `Strg+L`: Chat leeren
- `Strg+A`: Agent-Modus umschalten

## 📚 Weitere Dokumentation

- **[TUI-Guide](docs/documentation_tui_de.md)**
- **[English Documentation](docs/documentation_en.md)**
