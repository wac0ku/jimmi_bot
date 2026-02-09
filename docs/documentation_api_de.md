# Dokumentation: Gemini API Integration (`api_integration.py`)

Dieses Dokument beschreibt die Funktionsweise des Moduls `api_integration.py`, das für die Kommunikation mit der Google Gemini API verantwortlich ist.

## 1. Zweck des Moduls

Dieses Modul kapselt die gesamte Logik für die Interaktion mit der Gemini API. Seine Hauptaufgaben sind:

- Konfiguration der API mit dem notwendigen Schlüssel.
- Einholung der expliziten Zustimmung des Benutzers vor dem Senden von Daten (DSGVO-Konformität).
- Hochladen von Dateien zur temporären Verarbeitung.
- Senden von Prompts und Dateien an das Gemini-Modell.
- Empfangen und Zurückgeben der Antwort.
- Senden von Prompts und Dateien an das Gemini-Modell.
- Empfangen und Zurückgeben der Antwort.
- Sicheres Löschen der temporär hochgeladenen Datei nach der Verarbeitung.

*Hinweis: Diese Integration wird sowohl von der GUI, der CLI (`chatbot`) als auch der neuen TUI (`fancy`) genutzt.*

## 2. Kernfunktionen

### `configure_gemini()`

- **Zweck**: Konfiguriert die `google-generativeai` Bibliothek mit dem API-Schlüssel.
- **Ablauf**:
    1.  Die Funktion versucht, den `GEMINI_API_KEY` aus den Umgebungsvariablen (`os.environ.get`) zu lesen.
    2.  Wenn der Schlüssel nicht gefunden wird, fordert sie den Benutzer über die Konsole (`input()`) auf, ihn einzugeben. *Hinweis: In der GUI wird dieser Schritt durch ein grafisches Dialogfeld ersetzt oder die Konfiguration muss vorab erfolgen.*
    3.  Der abgerufene Schlüssel wird an `genai.configure(api_key=...)` übergeben.
    4.  Gibt `True` bei Erfolg und `False` bei einem Fehler zurück.

### `get_user_consent(parent_window)`

- **Zweck**: Stellt die Einhaltung der DSGVO sicher, indem vor dem Senden von Daten eine explizite Zustimmung eingeholt wird.
- **Ablauf**:
    1.  Diese Funktion wird nur aufgerufen, wenn die Verarbeitung eine Datei involviert.
    2.  Sie verwendet ein `tkinter.messagebox.askyesno`, um ein modales Dialogfenster anzuzeigen.
    3.  Das Dialogfenster informiert den Benutzer klar darüber, dass Daten zur Verarbeitung an die Google Gemini API gesendet werden und nicht dauerhaft gespeichert werden.
    4.  **Wichtig**: Die Verarbeitung wird nur fortgesetzt, wenn der Benutzer auf "Ja" klickt. Klickt er auf "Nein", wird der Vorgang abgebrochen.

### `process_document_with_gemini(file_path, task_prompt, parent_window)`

- **Zweck**: Dies ist die zentrale Funktion, die den gesamten End-to-End-Prozess der Dokumentenverarbeitung steuert.
- **Ablauf**:
    1.  **Validierung**: Prüft, ob die angegebene Datei (`file_path`) existiert.
    2.  **Einwilligung**: Ruft `get_user_consent()` auf. Wenn die Zustimmung verweigert wird, bricht die Funktion mit einer entsprechenden Meldung ab.
    3.  **API-Konfiguration**: Ruft `configure_gemini()` auf, um sicherzustellen, dass der API-Schlüssel gültig und konfiguriert ist.
    4.  **Datei-Upload**: Lädt die Datei mit `genai.upload_file(path=file_path)` in den temporären Speicher der Gemini API hoch. Dieser Schritt ist notwendig, damit das Modell auf den Dateiinhalt zugreifen kann.
    5.  **Modell-Prompt**: Erstellt das `gemini-2.5-pro`-Modell und kombiniert den `task_prompt` des Benutzers mit der hochgeladenen Datei zu einer einzigen Anfrage.
    6.  **API-Aufruf**: Sendet die Anfrage mit `model.generate_content()` an die API.
    7.  **Bereinigung**: **Unmittelbar nach Erhalt der Antwort** wird die temporäre Datei mit `genai.delete_file()` wieder vom Google-Server gelöscht. Dies ist ein entscheidender Schritt, um die Datensparsamkeit zu gewährleisten.
    8.  **Rückgabe**: Gibt den von der API generierten Text als Ergebnis zurück.
    9.  **Fehlerbehandlung**: Der gesamte Prozess ist in einen `try...except`-Block gehüllt, um Fehler bei der API-Kommunikation abzufangen und eine aussagekräftige Fehlermeldung zurückzugeben.

## 3. Datensicherheit und DSGVO

Dieses Modul wurde mit einem starken Fokus auf Datenschutz entwickelt:

- **Keine dauerhafte Speicherung**: Hochgeladene Dateien werden nur für die Dauer der Anfrage im Speicher der Gemini API gehalten und sofort danach gelöscht.
- **Explizite Zustimmung**: Es werden keine lokalen Dateidaten ohne die explizite Zustimmung des Benutzers über das modale Dialogfenster an eine externe API gesendet.
- **Transparenz**: Der Benutzer wird klar darüber informiert, wohin seine Daten gesendet werden.
- **Anonymisierung**: Obwohl das Skript selbst keine Daten anonymisiert, wird dem Benutzer empfohlen, vor dem Hochladen sensible Informationen aus den Dokumenten zu entfernen.
