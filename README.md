# 🚀 Jimmi Bot: Ihr Produktiver Office-Helfer

**Jimmi Bot** ist ein intelligenter KI-Assistent, der entwickelt wurde, um Ihre täglichen Büroaufgaben zu automatisieren und zu vereinfachen. Er nutzt die **Groq API** (Llama 3.3 70B) für blitzschnelle, natürliche Sprachverarbeitung und eine Bibliothek lokaler Werkzeuge für sichere Ausführung.

[![CI](https://github.com/wac0ku/jimmi-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/wac0ku/jimmi-bot/actions/workflows/ci.yml) [![Coverage Status](https://coveralls.io/repos/github/wac0ku/jimmi-bot/badge.svg?branch=main)](https://coveralls.io/github/wac0ku/jimmi-bot?branch=main)

## ✨ Features

- **🤖 Intelligente Aufgabenlösung**: Analysiert Ihre natürliche Sprache und wählt automatisch das passende Werkzeug aus der Tool-Registry.
- **🖥️ Moderne TUI**: Terminal-Oberfläche mit moderner Ästhetik, Sidebar und Chat-Verlauf (`jimmi_bot fancy`).
- **💻 Terminal-Steuerung**: Führen Sie Systembefehle per natürlicher Sprache aus (z.B. "Öffne den Taschenrechner").
- **🗣️ Sprach- & Textsteuerung**: Interagieren Sie per Text, interaktivem Chat oder Sprache.
- **⬆️ Prompt-History**: Blättern Sie mit Pfeil-Hoch/Runter durch vorherige Eingaben.
- **🧠 Thinking Process**: Transparente Phasen-Anzeige (Verstehen → Planen → Ausführen → Bewerten). JSON ist unsichtbar!
- **🧩 Prompt Evaluator**: Offline KI analysiert Intentionen, findet Dateien intelligent und zerlegt komplexe Anfragen.
- **🔄 Multi-Step Tasks**: Komplexe Anweisungen ("Suche X und schreibe dann Y") werden autonom und schrittweise ausgeführt.
- **🤖 Agent-Modus**: Wählen Sie zwischen **Überwacht** (Bestätigung vor jeder Aktion) und **Autonom** (Agent übernimmt).
- **📂 Dateiverwaltung**: Finden, lesen und durchsuchen Sie Dateien im sicheren Arbeitsbereich (`~/.jimmi_bot/workspace`).
- **📊 Datenanalyse & Office**: Excel, Word, PDF analysieren und Diagramme erstellen.
- **🗓️ Kalender-Integration**: Termine aus `.ics`-Dateien lesen.
- **🌐 Web-Suche**: Google-Suchen direkt aus der Kommandozeile.
- **🔒 Sicher & Privat**: Alle Dateioperationen in sandboxed Workspace. Sicherheits-Blacklist für gefährliche Befehle.
- **🚀 High-Speed AI**: Ultra-schnelle Antworten über die **Groq API** (Llama 3.3 70B).

### ⚡ Einfache Installation & Start
- **`install.bat`**: Ein-Klick-Installation aller Abhängigkeiten.
- **`start.bat`**: Startet sofort den modernen TUI-Modus.

## ⚙️ Funktionsweise

Jimmi Bot nutzt die **Groq API** (mit **Llama 3.3 70B**), um Ihre natürlichen Sprachanweisungen zu verstehen. Das LLM analysiert Ihre Anfrage und wählt das passende Werkzeug aus der Tool-Registry. Es generiert einen präzisen JSON-Plan, der von der lokalen Runtime ausgeführt wird – kein dynamischer Code, sondern sichere Funktionsaufrufe.

## 📦 Installation & Start

### Schnellstart (Windows)

1.  **Repository herunterladen** (oder klonen).
2.  **Doppelklick auf `install.bat`**: Erstellt automatisch die virtuelle Umgebung und installiert alle Abhängigkeiten.
3.  **API Key setzen**: Tragen Sie Ihren Groq API Key in die `.env` Datei ein.
4.  **Doppelklick auf `start.bat`**: Startet die moderne Benutzeroberfläche.

### Manuelle Installation

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
pip install -e .
```

## 🚀 Nutzung

### Fancy TUI (Empfohlen)
```bash
jimmi_bot fancy
```

### Interaktiver Chat
```bash
jimmi_bot interactive
```
*(Nutzen Sie `?` oder `F1` für Hilfe, `F4` für Sprachausgabe, `↑`/`↓` für Verlauf)*

### Einzelner Befehl
```bash
jimmi_bot run "Summiere die Spalte 'Umsatz' in 'verkaufszahlen.xlsx'"
```

### Sprach-Chat
```bash
jimmi_bot voice
```

### Agent-Modus umschalten
```bash
# Autonom (Agent übernimmt alles)
jimmi_bot config agent-mode autonomous

# Überwacht (Sie bestätigen jede Aktion)
jimmi_bot config agent-mode supervised
```

### Werkzeuge auflisten
```bash
jimmi_bot list-tools
```

## 🛠️ Verfügbare Werkzeuge

| Kategorie | Werkzeuge |
|-----------|-----------|
| **Sprachausgabe** | `say` |
| **Dateiverwaltung** | `list_files_in_directory`, `read_text_file`, `search_string_in_file` |
| **Office-Dokumente** | `sum_excel_column`, `sort_excel_file`, `filter_excel_file`, `read_word_document`, `read_pdf_document`, `create_word_document` |
| **Kalender** | `get_upcoming_ics_events` |
| **Datenanalyse** | `create_bar_chart` |
| **Web-Suche** | `google_search` |
| **Kommunikation** | `send_email` |
| **System & Terminal** | `execute_terminal_command`, `get_system_info`, `manage_clipboard`, `list_processes` |

Nutzen Sie `jimmi_bot list-tools` für eine vollständige und aktuelle Liste.

## 🙌 Mitwirken

Beiträge sind willkommen! Lesen Sie die [CONTRIBUTING.md](CONTRIBUTING.md) für weitere Informationen.

## 📚 Dokumentation

- **[Dokumentation (Deutsch)](docs/documentation_de.md)**
- **[Dokumentation (Englisch)](docs/documentation_en.md)**
- **[TUI-Dokumentation](docs/documentation_tui_de.md)**