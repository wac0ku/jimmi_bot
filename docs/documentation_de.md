# 🚀 Jimmi Bot: Ihr Produktiver Office-Helfer

**Jimmi Bot** ist ein intelligenter, lokaler KI-Assistent, der entwickelt wurde, um Ihre täglichen Büroaufgaben zu automatisieren und zu vereinfachen. Er ist schnell, sicher, erweiterbar und kann komplexe Aufgaben durch dynamisch generierten Python-Code lösen.

[![CI](https://github.com/wac0ku/jimmi-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/wac0ku/jimmi-bot/actions/workflows/ci.yml)

## ✨ Features

- **🤖 Intelligente Aufgabenlösung**: Jimmi Bot nimmt Ihre Anweisungen entgegen und wandelt sie in ausführbaren Python-Code um, um eine Vielzahl von Aufgaben zu lösen. Dies ermöglicht eine hohe Flexibilität und Anpassungsfähigkeit an Ihre spezifischen Bedürfnisse.
- **🗣️ Sprach- & Textsteuerung**: Interagieren Sie mit Jimmi Bot auf die Weise, die Ihnen am besten passt. Nutzen Sie die Texteingabe für präzise Anweisungen, den interaktiven Chat für fortlaufende Dialoge oder den `voice`-Befehl für eine hands-free Bedienung.
- **📂 Umfassende Dateiverwaltung**: Jimmi Bot kann Dateien in Ihrem System finden, deren Inhalte lesen und nach spezifischen Informationen durchsuchen. Dies ist ideal für die schnelle Informationsbeschaffung aus Dokumenten und Berichten.
- **📊 Datenanalyse & Office**: Analysieren Sie Excel-Dateien, lesen Sie Word-Dokumente und erstellen Sie aussagekräftige Diagramme. Jimmi Bot kann Ihnen helfen, Daten zu verarbeiten und visuell darzustellen, um bessere Entscheidungen zu treffen.
- **🗓️ Kalender-Integration**: Behalten Sie den Überblick über Ihre Termine und Besprechungen, indem Jimmi Bot `.ics`-Kalenderdateien liest und Ihnen bevorstehende Ereignisse anzeigt.
- **🌐 Web-Suche**: Führen Sie Google-Suchen direkt aus der Kommandozeile durch, um schnell auf externe Informationen zuzugreifen, ohne den Kontext wechseln zu müssen.
- **🔒 Sicher & Privat**: Jimmi Bot läuft zu 100% offline auf Ihrem lokalen System. Ihre Daten verlassen niemals Ihren Computer. Vor jedem potenziellen Dateizugriff holt der Bot Ihre explizite Einwilligung ein, um maximale Kontrolle und Datenschutz zu gewährleisten.
- **🔧 Leicht erweiterbar**: Das modulare Design von Jimmi Bot ermöglicht es Ihnen, einfach neue Tools hinzuzufügen und seine Fähigkeiten an Ihre individuellen Anforderungen anzupassen.

## ⚙️ Funktionsweise

Jimmi Bot nutzt die **Groq API** (mit **Llama 3.3 70B**), um Ihre natürlichen Sprachanweisungen zu verstehen. Wenn Sie eine Aufgabe stellen, analysiert das LLM Ihre Anfrage und wählt das passende Werkzeug aus. Es generiert einen präzisen JSON-Plan, der von der lokalen Runtime ausgeführt wird.

## 📦 Installation

### Schnellstart (Windows)

Für Windows-Nutzer stehen Batch-Skripte zur Verfügung, die die Einrichtung automatisieren:

1.  **`install.bat`**: Führen Sie dieses Skript aus, um die gesamte Umgebung einzurichten. Es prüft auf Python, erstellt das venv und installiert alle Pakete.
2.  **`start.bat`**: Startet die Anwendung im Fancy TUI Modus.

### Manuelle Installation (Linux / macOS / Experten)

Die Installation dauert mit `uv` weniger als 2 Minuten.

### Empfohlene Methode: Verwendung von `uv`
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

## 🚀 Nutzung

### Starten
Am einfachsten starten Sie den Bot per Doppelklick auf **`start.bat`**.

Alternativ im Terminal:
```bash
# Fancy TUI (Empfohlen)
jimmi_bot fancy

# Klassischer Chat
jimmi_bot interactive

# Einzelner Befehl
jimmi_bot run "Öffne den Taschenrechner"
```

### PC-Steuerung
Sie können Ihren PC mit natürlicher Sprache steuern. Beispiele:
- "Zeige mir alle Dateien im Downloads-Ordner"
- "Erstelle einen neuen Ordner 'Projekte'"
- "Wie ist meine IP-Adresse?"
- "Öffne notepad.exe"

WARNUNG: Der Bot führt Befehle in Ihrem Namen aus. Nutzen Sie dies mit Bedacht!

## 📚 Dokumentation

Detaillierte Beschreibungen finden Sie im `docs/` Verzeichnis:

- **[Haupt-Dokumentation (Deutsch)](docs/documentation_de.md)**
- **[Fancy TUI Guide](docs/documentation_tui_de.md)**
