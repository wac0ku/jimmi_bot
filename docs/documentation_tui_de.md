# Jimmi Bot: Fancy TUI Dokumentation

Jimmi Bot bietet nun eine moderne, grafische Benutzeroberfläche direkt in Ihrem Terminal, basierend auf dem `Textual`-Framework. Dieser Modus ("Fancy CLI") bietet eine verbesserte Benutzererfahrung mit Mausunterstützung, reichhaltiger Textformatierung und einem "Cyberpunk"-Design.

## Starten der TUI

Um die TUI zu starten, verwenden Sie den Befehl:

```bash
jimmi_bot fancy
```

## Benutzeroberfläche

Die Oberfläche ist in mehrere Bereiche unterteilt:

### 1. Sidebar (Links)
Hier finden Sie eine Übersicht über den Status des Bots und eine Liste der wichtigsten Werkzeuge. 
- **Status**: Zeigt an, ob der Bot online ist und in welchem Modus er läuft.
- **Tools**: Eine Referenzliste der verfügbaren Fähigkeiten.

### 2. Chat-Verlauf (Mitte)
Dies ist der Hauptbereich, in dem die Kommunikation stattfindet.
- **Benutzer-Nachrichten**: Erscheinen rechtsbündig in Cyan.
- **Bot-Antworten**: Erscheinen linksbündig in Grün.
- **System-Meldungen**: Statusmeldungen und Pläne werden in Gelb angezeigt.
- **Formatierung**: Die TUI unterstützt Markdown (Fett, Kursiv, Listen, Code-Blöcke) für eine bessere Lesbarkeit.

### 3. Eingabezeile (Unten)
Hier geben Sie Ihre Befehle in natürlicher Sprache ein. Drücken Sie `Enter`, um den Befehl abzusenden.

## Funktionen & Workflow

### Asynchrone Verarbeitung
Im Gegensatz zur klassischen CLI blockiert die TUI nicht, während der Bot "denkt" oder eine Aufgabe ausführt. Sie können weiterhin durch den Chat-Verlauf scrollen oder die Sidebar betrachten. Ein "Thinking..."-Indikator zeigt an, dass der Bot beschäftigt ist.

### Transparenz ("Plan")
Bevor der Bot einen Befehl ausführt, zeigt er kurz seinen "Plan" an (den von **Groq Llama 3.3 70B** generierten JSON-Tool-Aufruf). Dies gibt Ihnen Einblick in die internen Entscheidungen der KI.

### Terminal-Integration & PC-Steuerung
Sie können den Bot anweisen, Terminal-Befehle auszuführen:
> "Führe `echo Hallo` aus"
> "Zeige mir alle Dateien in diesem Ordner"

Das Ergebnis wird direkt im Chat-Verlauf formatiert angezeigt.

## Tastenkürzel

- `Ctrl+C`: Beendet die Anwendung.
- `Ctrl+L`: Leert den Chat-Verlauf.
- `Ctrl+A`: Schaltet den **Agent Mode** ein/aus (proaktives Verhalten).

## Fehlerbehebung

Sollte die TUI nicht starten:
1. Stellen Sie sicher, dass `textual` installiert ist: `pip install textual`
2. Prüfen Sie, ob Ihr Terminal Farben und Unicode unterstützt (empfohlen: Windows Terminal, iTerm2, etc.).
