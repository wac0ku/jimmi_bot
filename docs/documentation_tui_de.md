# Jimmi Bot: TUI Dokumentation

Jimmi Bot bietet eine moderne, grafische Benutzeroberfläche direkt in Ihrem Terminal, basierend auf dem `Textual`-Framework. Die TUI bietet eine verbesserte Benutzererfahrung mit Mausunterstützung und reichhaltiger Textformatierung.

## Starten der TUI

```bash
jimmi_bot fancy
```

## Benutzeroberfläche

Die Oberfläche ist in mehrere Bereiche unterteilt:

### 1. Sidebar (Links)
- **Werkzeuge**: Übersicht der verfügbaren Fähigkeiten
- **Status**: Verbindungsstatus und aktueller Agent-Modus
- **Agent-Modus**: Zeigt an ob 🛡️ Überwacht oder ⚡ Autonom aktiv ist

### 2. Chat-Verlauf (Mitte)
Der Hauptbereich für die Kommunikation:
- **Ihre Eingaben**: Erscheinen als Panel mit Titel "Du"
- **Thinking Process**: Sichtbare Phasen-Anzeige 
  1. 🧠 Verstehen (Intention & Dateien erkennen)
  2. 📋 Planen (Tool oder Multi-Step-Plan generieren)
  3. ⚙️ Ausführen (Autonom oder mit Bestätigung)
  4. ✅ Bewerten (Das Ergebnis)
- **Geplante Aktion**: Zeigt das gewählte Werkzeug und Parameter in lesbarer Form (kein JSON!)

### 3. Eingabezeile (Unten)
Geben Sie Ihre Befehle in natürlicher Sprache ein. Drücken Sie `Enter` zum Absenden.

## Prompt-History

Nutzen Sie die **Pfeiltaste Hoch (↑)** und **Pfeiltaste Runter (↓)** um durch vorherige Eingaben zu blättern. Die History bleibt innerhalb einer Sitzung erhalten.

## Agent-Modus

Der Agent-Modus bestimmt, ob Aktionen automatisch oder mit Ihrer Bestätigung ausgeführt werden:

### 🛡️ Überwacht (Standard)
- Der Bot zeigt Ihnen den Plan vor der Ausführung
- Sie bestätigen jede Aktion einzeln
- **Empfohlen für den Einstieg**

### ⚡ Autonom
- Der Bot führt Aktionen sofort aus
- Keine Bestätigung erforderlich
- **Für erfahrene Nutzer, die dem Bot vertrauen**

Umschalten mit `Strg+A` in der TUI oder über die Konfiguration:
```bash
jimmi_bot config agent-mode autonomous
jimmi_bot config agent-mode supervised
```

## Fortschrittsanzeige

## Fortschrittsanzeige (Thinking Process)

Die TUI zeigt den Verarbeitungsfortschritt in nachvollziehbaren Phasen:

1. **🧠 Verstehe Anfrage...** – Die KI klasifiziert die Absicht und sucht lokale Dateien.
2. **📋 Erstelle Plan** – Zeigt das gewählte Werkzeug oder eine Liste von Teilschritten (bei Multi-Step Aufgaben).
3. **⚙️ Führe aus** – Das Werkzeug wird ausgeführt.
4. **✅ Bewerte Ergebnis** – Das formatierte Ergebnis wird angezeigt.

## Tastenkürzel

| Tastenkombination | Aktion |
|-------------------|--------|
| `Strg+C` | Beendet die Anwendung |
| `Strg+L` | Leert den Chat-Verlauf |
| `Strg+A` | Schaltet den Agent-Modus um |
| `↑` / `↓` | Durch Eingabe-History blättern (bis zu 10 Befehle) |
| `F1` | Zeigt die interne Hilfe direkt im Chat an |
| `?` im Chat | Zeigt die interne Hilfe an |

## Fehlerbehebung

Sollte die TUI nicht starten:
1. Stellen Sie sicher, dass `textual` installiert ist: `pip install textual`
2. Prüfen Sie, ob Ihr Terminal Farben und Unicode unterstützt (empfohlen: Windows Terminal, iTerm2).
3. Prüfen Sie den Groq API Key in der `.env` Datei.
