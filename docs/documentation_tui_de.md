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
- **Geplante Aktion**: Zeigt das gewählte Werkzeug und Parameter in lesbarer Form
- **Ergebnis**: Das Ergebnis der ausgeführten Aktion
- **Fortschrittsphasen**: 🔍 Analysiere → 📋 Plan → ⚙️ Ausführung → ✓ Ergebnis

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

Die TUI zeigt den Verarbeitungsfortschritt in nachvollziehbaren Phasen:

1. **🔍 Analysiere Anfrage...** – Die KI versteht Ihre Aufgabe
2. **📋 Geplante Aktion** – Zeigt das gewählte Werkzeug und Parameter (z.B. "🌐 Google-Suche, Suchbegriff: Python Tutorial")
3. **⚙️ Führe Aktion aus...** – Das Werkzeug wird ausgeführt
4. **✓ Ergebnis** – Das formatierte Ergebnis wird angezeigt

## Tastenkürzel

| Tastenkombination | Aktion |
|-------------------|--------|
| `Strg+C` | Beendet die Anwendung |
| `Strg+L` | Leert den Chat-Verlauf |
| `Strg+A` | Schaltet den Agent-Modus um |
| `↑` / `↓` | Durch Eingabe-History blättern |

## Fehlerbehebung

Sollte die TUI nicht starten:
1. Stellen Sie sicher, dass `textual` installiert ist: `pip install textual`
2. Prüfen Sie, ob Ihr Terminal Farben und Unicode unterstützt (empfohlen: Windows Terminal, iTerm2).
3. Prüfen Sie den Groq API Key in der `.env` Datei.
