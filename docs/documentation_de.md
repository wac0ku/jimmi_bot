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

Jimmi Bot nutzt ein lokales, kleines Sprachmodell (LLM), um Ihre natürlichen Sprachanweisungen zu verstehen. Wenn Sie eine Aufgabe stellen (z.B. "Fasse die ersten 10 Zeilen der Datei 'report.txt' zusammen"), generiert das LLM auf Basis dieser Anweisung ausführbaren Python-Code. Dieser generierte Code greift auf eine Bibliothek von vordefinierten **Werkzeugen** (`tools.py`) zu, die spezifische Aktionen ausführen können, wie z.B. das Lesen von Dateien, das Durchführen von Berechnungen oder die Interaktion mit Office-Anwendungen. Bevor der generierte Code ausgeführt wird, wird er Ihnen zur Überprüfung angezeigt und erfordert Ihre explizite Zustimmung. Dies stellt sicher, dass Sie stets die Kontrolle über die Aktionen des Bots behalten.

## 📦 Installation

Die Installation dauert mit `uv` weniger als 2 Minuten.

### Empfohlene Methode: Verwendung von `uv`

`uv` ist ein extrem schneller Python-Paketmanager, der den Einrichtungsprozess erheblich beschleunigt.

1.  **Ollama einrichten:**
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

Jimmi Bot bietet verschiedene Modi für die Interaktion, um Ihren Workflow optimal zu unterstützen.

- **Web-Suche**: `google_search`
- **System**: `execute_terminal_command`
- **Fancy TUI**: Interaktive, grafische Oberfläche im Terminal.

### Fancy TUI (Cyberpunk Modus)
Starten Sie die moderne Oberfläche mit:
```bash
jimmi_bot fancy
```
Dies öffnet eine Vollbild-Anwendung mit:
- **Chat-Verlauf**: Scrollbare Ansicht aller Nachrichten.
- **Sidebar**: Status und verfügbare Tools.
- **Eingabezeile**: Für Ihre Befehle.
- **Background Processing**: Die UI bleibt reaktionsfähig, während Jimmi denkt.

### Terminal-Befehle
Sie können nun auch direkte Systembefehle ausführen lassen:
"Führe 'dir' im aktuellen Ordner aus" -> `execute_terminal_command('dir')`
WARNUNG: Nutzen Sie dies mit Vorsicht!

### Interaktiver Chat
Starten Sie einen fortlaufenden Dialog mit dem Bot. Ideal für komplexe Aufgaben, die mehrere Schritte erfordern, oder wenn Sie einfach mit dem Bot "sprechen" möchten.
```bash
jimmi_bot interactive
```

### Einzelner Befehl
Führen Sie eine einzelne, spezifische Aufgabe aus, die der Bot dann bearbeitet und sich anschließend beendet. Perfekt für schnelle, einmalige Anfragen.
```bash
jimmi_bot run "Summiere die Spalte 'Umsatz' in der Datei 'verkaufszahlen.xlsx' und speichere das Ergebnis in einer neuen Datei."
jimmi_bot run "Lies die Termine für die nächsten 3 Tage aus meinem Kalender 'privat.ics' und sage sie mir vor."
```

### Sprach-Chat
Steuern Sie den Bot mit Ihrer Stimme. Dieser Modus ist besonders nützlich, wenn Sie die Hände frei haben müssen oder eine natürlichere Interaktion bevorzugen.
```bash
jimmi_bot voice
```

### Werkzeuge auflisten
Zeigen Sie eine detaillierte Liste aller verfügbaren Werkzeuge an, die der Bot nutzen kann. Jedes Werkzeug wird mit einer kurzen Beschreibung versehen, um Ihnen zu helfen, die Fähigkeiten des Bots besser zu verstehen.
```bash
jimmi_bot list-tools
```

### Konfiguration
Ändern Sie die Konfiguration des Bots, z.B. das verwendete Sprachmodell, die Notwendigkeit der Zustimmungsprüfung für Dateizugriffe oder andere Einstellungen.
```bash
jimmi_bot config model gemma2:2b
jimmi_bot config consent_required False
```

## 🛠️ Verfügbare Werkzeuge

Jimmi Bot verfügt über eine wachsende Bibliothek von Werkzeugen, die in verschiedene Kategorien unterteilt sind, um eine breite Palette von Büroaufgaben abzudecken:

- **Sprachausgabe**: 
    - `say(text: str)`: Spricht den gegebenen Text über die Lautsprecher aus. Nützlich für akustische Benachrichtigungen oder Zusammenfassungen.
- **Dateiverwaltung**: 
    - `list_files_in_directory(path: str = '.')`: Listet alle Dateien und Ordner im angegebenen Verzeichnis auf.
    - `read_text_file(file_path: str)`: Liest den Inhalt einer Textdatei und gibt ihn als String zurück.
    - `search_string_in_file(file_path: str, search_string: str)`: Durchsucht eine Textdatei nach einem String und gibt Zeilen mit Treffern zurück.
- **Office-Dokumente**: 
    - `sum_excel_column(file_path: str, column: str)`: Summiert eine Spalte in einer Excel-Datei (.xlsx).
    - `sort_excel_file(file_path: str, by_column: str, output_path: str)`: Sortiert eine Excel-Datei nach einer Spalte und speichert das Ergebnis.
    - `read_word_document(file_path: str)`: Liest den gesamten Text aus einem Word-Dokument (.docx).
- **Kalender & Termine**: 
    - `get_upcoming_ics_events(file_path: str, days: int = 7)`: Liest eine iCalendar-Datei (.ics) und gibt die Termine der nächsten 'days' Tage zurück.
- **Datenanalyse & Visualisierung**: 
    - `create_bar_chart(file_path: str, x_column: str, y_column: str, output_image_path: str)`: Erstellt ein Balkendiagramm aus einer Excel/CSV-Datei und speichert es als Bild.
- **Web-Suche**: 
    - `google_search(query: str, num_results: int = 5)`: Führt eine Google-Suche durch und gibt die Top-Ergebnisse zurück.
- **System**:
    - `execute_terminal_command(command: str)`: Führt einen Shell-Befehl aus und gibt Stdout/Stderr zurück. Mächtig, aber mit Vorsicht zu genießen!

Nutzen Sie `jimmi_bot list-tools` für eine vollständige und aktuelle Liste direkt in Ihrer Kommandozeile.

## 🧑‍💻 Entwicklung

Für Entwickler, die Jimmi Bot erweitern oder anpassen möchten:

1.  **Code-Struktur**: Die Kernlogik befindet sich in `jimmi_bot/cli.py` (CLI-Definition), `jimmi_bot/generator.py` (Code-Generierung), `jimmi_bot/executor.py` (Code-Ausführung) und `jimmi_bot/tools.py` (Werkzeugbibliothek).
2.  **Neue Werkzeuge hinzufügen**: Um ein neues Werkzeug hinzuzufügen, erstellen Sie einfach eine Python-Funktion in `jimmi_bot/tools.py` und dekorieren Sie diese mit `@register_tool`. Stellen Sie sicher, dass die Funktion einen aussagekräftigen Docstring hat, der ihre Aufgabe und Parameter beschreibt.
3.  **Tests**: Führen Sie Tests mit `pytest` aus, um die Funktionalität zu überprüfen.
4.  **Code-Stil**: Halten Sie sich an den bestehenden Code-Stil und verwenden Sie Tools wie `black` und `flake8` zur Formatierung und Linting.

## 🙌 Mitwirken

Beiträge sind herzlich willkommen! Wenn Sie Ideen für neue Funktionen haben, einen Fehler gefunden haben oder zur Verbesserung des Codes beitragen möchten, lesen Sie bitte die [CONTRIBUTING.md](CONTRIBUTING.md) für detaillierte Informationen zum Beitragsprozess.

## 📚 Weiterführende Dokumentation

- **[Dokumentation der GUI](documentation_gui_de.md)**: Eine detaillierte technische Beschreibung der grafischen Benutzeroberfläche.
- **[Dokumentation der Gemini API Integration](documentation_api_de.md)**: Eine detaillierte technische Beschreibung der Anbindung an die Gemini API und der DSGVO-Maßnahmen.
