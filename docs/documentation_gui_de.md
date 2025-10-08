# Dokumentation: Jimmi Bot GUI (`gui.py`)

Dieses Dokument beschreibt die Architektur und Funktionsweise der grafischen Benutzeroberfläche (GUI) des Jimmi Bots.

## 1. Übersicht

Die GUI bietet eine benutzerfreundliche Alternative zur Kommandozeile. Sie ist als kleines, immer verfügbares "Clippy-ähnliches" Fenster konzipiert, das über ein System-Tray-Icon leicht zugänglich ist. Der Hauptzweck der GUI ist es, die Verarbeitung von Office-Dokumenten (PDF, XLSX, DOCX, PPTX) über die Gemini API zu vereinfachen.

## 2. Starten der GUI

Die GUI wird über den folgenden Befehl in der Kommandozeile gestartet:

```bash
jimmi_bot gui
```

Beim Start führt das Skript folgende Aktionen aus:

1.  Es initialisiert das Hauptfenster mit `Tkinter`.
2.  Es erstellt ein Icon im System-Tray (Taskleiste) mit `pystray`.
3.  Das Hauptfenster wird standardmäßig angezeigt.

## 3. Komponenten der GUI

Die GUI besteht aus den folgenden Elementen:

- **Hauptfenster (`ClippyApp`)**: Ein kleines Fenster (400x300 Pixel), das standardmäßig "always on top" (immer im Vordergrund) ist.
    - **Schließen-Button**: Versteckt das Fenster, beendet aber nicht die Anwendung. Das Fenster kann über das Tray-Icon wieder geöffnet werden.

- **Eingabefelder**:
    - **Dateipfad (`file_path_entry`)**: Ein Textfeld zur Eingabe des Pfads zur zu verarbeitenden Datei.
    - **Browse-Button (`...`)**: Öffnet einen Dateidialog, um eine Datei bequem auszuwählen.
    - **Aufgabe (`task_entry`)**: Ein Textfeld, in das der Benutzer die auszuführende Aufgabe eingibt (z.B. "Fasse den Inhalt zusammen").

- **Aktionen**:
    - **"Run Task"-Button**: Startet den Verarbeitungsprozess. Löst den Aufruf an `api_integration.py` aus.

- **Ausgabebereich (`output_text`)**:
    - Ein schreibgeschütztes, scrollbares Textfeld, in dem das Ergebnis der API-Anfrage angezeigt wird.
    - Die Ausgabe wird mit der `rich` Bibliothek formatiert, um Markdown-ähnliche Syntax (z.B. fette Schrift) darzustellen.

- **System-Tray-Icon**:
    - Ein Icon in der Taskleiste, das auch nach dem Schließen des Hauptfensters sichtbar bleibt.
    - **Linksklick / Standardaktion**: Zeigt das versteckte Fenster wieder an.
    - **Rechtsklick-Menü**:
        - **Show**: Zeigt das Fenster an.
        - **Quit**: Beendet die gesamte Anwendung (sowohl GUI als auch Tray-Icon).

## 4. Technischer Workflow

1.  Der Benutzer gibt einen Dateipfad und eine Aufgabe ein und klickt auf "Run Task".
2.  Die GUI sperrt den "Run Task"-Button, um doppelte Anfragen zu verhindern, und zeigt die Meldung "Processing..." an.
3.  Um die GUI während der API-Anfrage reaktionsfähig zu halten, wird die Funktion `process_document_with_gemini` aus `api_integration.py` in einem separaten **Thread** (`threading.Thread`) aufgerufen.
4.  `api_integration.py` übernimmt die weitere Verarbeitung (inkl. der Einholung der DSGVO-Zustimmung über ein `tkinter.messagebox`).
5.  Nachdem die API-Antwort zurückgegeben wurde, wird das Ergebnis über `root.after()` sicher an den Haupt-GUI-Thread übergeben.
6.  Die `display_result` Methode aktualisiert das Ausgabefeld mit dem Ergebnis.
7.  Der "Run Task"-Button wird wieder aktiviert.

## 5. Verwendete Bibliotheken

- **`tkinter`**: Standard-Python-Bibliothek für die Erstellung des GUI-Fensters und der Widgets.
- **`pystray`**: Für die Erstellung und Verwaltung des System-Tray-Icons.
- **`Pillow` (PIL)**: Wird von `pystray` benötigt, um das Icon-Bild zu erstellen.
- **`threading`**: Um Netzwerkaufrufe auszuführen, ohne die GUI zu blockieren.
- **`rich`**: Zur Formatierung der Textausgabe im Ergebnisfenster.
