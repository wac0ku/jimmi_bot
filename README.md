# 🚀 Jimmi Bot: Ihr Produktiver Office-Helfer

**Jimmi Bot** ist ein intelligenter, lokaler KI-Assistent, der entwickelt wurde, um Ihre täglichen Büroaufgaben zu automatisieren und zu vereinfachen. Er ist schnell, sicher, erweiterbar und kann komplexe Aufgaben durch dynamisch generierten Python-Code lösen.

[![CI](https://github.com/wac0ku/jimmi-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/wac0ku/jimmi-bot/actions/workflows/ci.yml) [![Coverage Status](https://coveralls.io/repos/github/wac0ku/jimmi-bot/badge.svg?branch=main)](https://coveralls.io/github/wac0ku/jimmi-bot?branch=main)

## ✨ Features

- **🤖 Intelligente Aufgabenlösung**: Löst komplexe Anfragen durch die dynamische Generierung von Python-Code.
- **🗣️ Sprach- & Textsteuerung**: Interagieren Sie per Texteingabe, im interaktiven Chat oder hands-free über den `voice`-Befehl.
- **🖥️ Fancy TUI**: Erleben Sie eine moderne, grafische Oberfläche im Terminal (Cyberpunk-Design) mit `jimmi_bot fancy`.
- **💻 Terminal-Steuerung**: Führen Sie beliebige Systembefehle per natürlicher Sprache aus (z.B. "Liste alle Dateien auf").
- **📂 Umfassende Dateiverwaltung**: Finden, lesen und durchsuchen Sie Dateien in Ihrem System.
- **📊 Datenanalyse & Office**: Analysieren Sie Excel-Dateien, lesen Sie Word-Dokumente und erstellen Sie Diagramme.
- **🗓️ Kalender-Integration**: Behalten Sie den Überblick über Ihre Termine durch das Lesen von `.ics`-Kalenderdateien.
- **🌐 Web-Suche**: Führen Sie Google-Suchen direkt aus der Kommandozeile durch.
- **🔒 Sicher & Privat**: Läuft zu 100% offline auf Ihrem System (optional Cloud). Holt vor jedem potenziellen Dateizugriff Ihre explizite Einwilligung ein.
- **🔧 Leicht erweiterbar**: Fügen Sie einfach neue Tools hinzu, um die Fähigkeiten des Bots zu erweitern.

- **🖥️ Fancy TUI**: Erleben Sie eine moderne, grafische Oberfläche im Terminal (Cyberpunk-Design) mit `jimmi_bot fancy`.
  - `Ctrl+C`: Beendet die Anwendung.
  - `Ctrl+L`: Leert den Chat-Verlauf.
  - `Ctrl+A`: Schaltet den **Agent Mode** ein/aus.
- **🤖 Agent Mode (Beta)**: Schalten Sie mit `Ctrl+A` in der TUI den Agenten-Modus ein für proaktivere Hilfe und strukturierte Workspace-Verwaltung.
- **💻 Terminal-Steuerung**: Führen Sie beliebige Systembefehle per natürlicher Sprache aus (z.B. "Liste alle Dateien auf", "Öffne den Taschenrechner").
- **🛡️ Erhöhte Sicherheit**: Automatisierte Validierung und Blacklist für gefährliche Befehle (z.B. `rm`, `del`, `format`).
- **🚀 High-Speed AI**: Nutzt die ultra-schnelle **Groq API** (Llama 3.3 70B) für blitzschnelle Antworten.
- **📂 Transparente Dateiverwaltung**: Erhalten Sie bei jeder Dateioperation den vollständigen absoluten Pfad zur besseren Kontrolle.
- **📊 Datenanalyse & Office**: Analysieren Sie Excel-Dateien, lesen Sie Word-Dokumente und erstellen Sie Diagramme.
- **🗓️ Kalender-Integration**: Behalten Sie den Überblick über Ihre Termine durch das Lesen von `.ics`-Kalenderdateien.
- **🌐 Web-Suche**: Führen Sie Google-Suchen direkt aus der Kommandozeile durch.
- **🔒 Sicher & Privat**: Läuft lokal (oder via Groq API). Holt vor jedem potenziellen Dateizugriff Ihre explizite Einwilligung ein.

### ⚡ Neu: Einfache Installation & Start
Wir haben den Einstieg noch einfacher gemacht:
- **`install.bat`**: Ein-Klick-Installation aller Abhängigkeiten.
- **`start.bat`**: Startet sofort den modernen TUI-Modus.

## ⚙️ How it Works

Jimmi Bot nimmt Ihre Anweisung (z.B. "Fasse die ersten 10 Zeilen der Datei 'report.txt' zusammen") und wandelt sie mithilfe eines lokalen Sprachmodells (LLM) in ausführbaren Python-Code um. Dieser Code nutzt eine Bibliothek von vordefinierten **Werkzeugen** (`tools.py`), um auf Dateien zuzugreifen, Berechnungen durchzuführen oder andere Aktionen auszuführen. Bevor der generierte Code ausgeführt wird, wird er Ihnen zur Überprüfung angezeigt und erfordert Ihre Zustimmung.

## 📦 Installation & Start

### Schnellstart (Windows)

Wir haben den Einstieg so einfach wie möglich gemacht:

1.  **Repository herunterladen** (oder klonen).
2.  **Doppelklick auf `install.bat`**: Dies installiert automatisch Python (falls nötig), erstellt eine virtuelle Umgebung und lädt alle Abhängigkeiten herunter.
3.  **API Key setzen**: Tragen Sie Ihren Groq API Key in die erstellte `.env` Datei ein.
4.  **Doppelklick auf `start.bat`**: Startet sofort die moderne Benutzeroberfläche.

### Manuelle Installation (Experten / Linux / Mac)

Die Installation dauert mit `uv` weniger als 2 Minuten.

1.  **Projekt einrichten:**
    - Installieren Sie [Ollama](https://ollama.com/) für Ihr Betriebssystem.
    - Laden Sie die benötigten KI-Modelle herunter:
      ```bash
      ollama pull phi3:mini
      ollama pull gemma2:2b # Optionales, alternatives Modell
      ```

2.  **`uv` installieren:**
    ```bash
    pip install uv
    ```

3.  **Projekt einrichten mit `uv`:**
    - **Virtuelle Umgebung erstellen & aktivieren:**
      ```bash
      uv venv
      # Windows:
      .venv\Scripts\activate
      # macOS/Linux:
      source .venv/bin/activate
      ```
    - **Abhängigkeiten installieren:**
      ```bash
      uv pip install -r requirements.txt
      ```
    - **Bot installieren:**
      ```bash
      uv pip install -e .
      ```

### Alternative Methode: Verwendung von `pip`

Falls Sie `pip` bevorzugen:

1.  **Abhängigkeiten installieren:**
    *Hinweis: Für die Voice-Funktion unter Linux/macOS kann die Installation von `portaudio` (`sudo apt-get install portaudio19-dev` oder `brew install portaudio`) und `PyAudio` (`pip install PyAudio`) erforderlich sein.*
    ```bash
    pip install -r requirements.txt
    ```

2.  **Bot installieren:**
    Installieren Sie das Paket im "editierbaren" Modus, damit Änderungen am Code sofort wirksam werden:
    ```bash
    pip install -e .
    ```

## 🚀 Nutzung

Jimmi Bot bietet verschiedene Modi für die Interaktion.

### Interaktiver Chat
Starten Sie einen fortlaufenden Dialog mit dem Bot.
```bash
jimmi_bot interactive
```

### Einzelner Befehl
Führen Sie eine einzelne, spezifische Aufgabe aus.
```bash
jimmi_bot run "Summiere die Spalte 'Umsatz' in der Datei 'verkaufszahlen.xlsx'"
jimmi_bot run "Lies die Termine für die nächsten 3 Tage aus meinem Kalender 'privat.ics'"
```

### Sprach-Chat
Steuern Sie den Bot mit Ihrer Stimme.
```bash
jimmi_bot voice
```

### Werkzeuge auflisten
Zeigen Sie alle verfügbaren Werkzeuge an, die der Bot nutzen kann.
```bash
jimmi_bot list-tools
```

### Konfiguration
Ändern Sie die Konfiguration, z.B. das verwendete Sprachmodell.
```bash
jimmi_bot config model gemma2:2b
```

## 🛠️ Verfügbare Werkzeuge

Jimmi Bot verfügt über eine Reihe von Werkzeugen, die in Kategorien unterteilt sind:

- **Sprachausgabe**: `say`
- **Dateiverwaltung**: `list_files_in_directory`, `read_text_file`, `search_string_in_file`
- **Office-Dokumente**: `sum_excel_column`, `sort_excel_file`, `read_word_document`
- **Kalender & Termine**: `get_upcoming_ics_events`
- **Datenanalyse**: `create_bar_chart`
- **Web-Suche**: `google_search`

Nutzen Sie `jimmi_bot list-tools` für eine vollständige und aktuelle Liste.

## 🙌 Mitwirken

Beiträge sind willkommen! Wenn Sie Ideen für neue Funktionen haben oder einen Fehler gefunden haben, lesen Sie bitte die [CONTRIBUTING.md](CONTRIBUTING.md) für weitere Informationen.

## 📚 Dokumentation

Eine detailliertere technische Dokumentation finden Sie im `docs/` Verzeichnis:

- **[Haupt-Dokumentation (Englisch)](docs/documentation_en.md)**
- **[Haupt-Dokumentation (Deutsch)](docs/documentation_de.md)**
- **[Dokumentation der GUI](docs/documentation_gui_de.md)**: Eine detaillierte Beschreibung der grafischen Benutzeroberfläche.
- **[Dokumentation der Gemini API Integration](docs/documentation_api_de.md)**: Eine detaillierte Beschreibung der Anbindung an die Gemini API und der DSGVO-Maßnahmen.