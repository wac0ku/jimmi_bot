"""Dieses Modul enthält alle Werkzeuge, die dem Jimmi Bot zur Verfügung stehen.
Jedes Werkzeug ist eine Funktion, die mit `@register_tool` dekoriert ist,
um sie in der globalen `TOOL_REGISTRY` verfügbar zu machen.

Sicherheits-Sandbox:
Alle Dateisystemoperationen sind auf ein sicheres Arbeitsverzeichnis beschränkt,
um Path-Traversal-Angriffe und den Zugriff auf beliebige Systemdateien zu verhindern.
"""

import os
import json
from datetime import datetime, timedelta
from pathlib import Path
import re
import subprocess
from loguru import logger

import docx
import ics
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import pyttsx3
import pyperclip
import psutil
import platform
from googlesearch import search
from PyPDF2 import PdfReader

matplotlib.use("Agg")  # Non-interactive backend

# --- Sicherheits-Sandbox-Konfiguration ---
# Alle Dateioperationen sind auf dieses Verzeichnis beschränkt.
SAFE_WORKDIR = Path.home() / ".jimmi_bot" / "workspace"
SAFE_WORKDIR.mkdir(parents=True, exist_ok=True)


def _secure_path(filename: str) -> Path:
    """
    Validiert einen Dateinamen und stellt sicher, dass er sich innerhalb des
    sicheren Arbeitsverzeichnisses befindet. Verhindert Path Traversal.
    """
    if not filename or ".." in filename or filename.startswith("/"):
        raise ValueError(
            f"Ungültiger Dateiname: '{filename}'. Pfad darf nicht absolut sein oder '..' enthalten."
        )
    
    # Erstellt den vollständigen, absoluten Pfad
    abs_path = SAFE_WORKDIR.joinpath(filename).resolve()

    # Stellt sicher, dass der resultierende Pfad immer noch im SAFE_WORKDIR liegt
    if SAFE_WORKDIR not in abs_path.parents and abs_path != SAFE_WORKDIR:
        logger.warning(f"Sicherheitsverletzung: Zugriff auf Pfad außerhalb des Arbeitsbereichs versucht: {filename}")
        raise PermissionError(
            f"Zugriff verweigert: Der Pfad '{filename}' liegt außerhalb des sicheren Arbeitsverzeichnisses."
        )
    
    return abs_path


# --- Tool Registry ---
TOOL_REGISTRY = {}


def register_tool(func):
    """Ein Dekorator, um eine Funktion als Werkzeug zu registrieren."""
    logger.debug(f"Registriere Werkzeug: {func.__name__}")
    TOOL_REGISTRY[func.__name__] = func
    return func


# ==============================================================================
# --- Kategorie: Sprachausgabe ---
# ==============================================================================

_tts_engine = None

@register_tool
def say(text: str):
    """
    Spricht den gegebenen Text über die Lautsprecher aus.
    Nützlich für akustische Benachrichtigungen oder Zusammenfassungen.
    Initialisiert die Text-to-Speech-Engine bei der ersten Verwendung (Lazy Loading).
    """
    global _tts_engine
    if _tts_engine is None:
        _tts_engine = pyttsx3.init()
    
    _tts_engine.say(text)
    _tts_engine.runAndWait()
    return "Text wurde ausgesprochen."


# ==============================================================================
# --- Kategorie: Dateiverwaltung ---
# ==============================================================================


@register_tool
def list_files_in_directory(path: str = "."):
    """
    Listet alle Dateien und Ordner im angegebenen Verzeichnis innerhalb des sicheren Arbeitsbereichs auf.
    Gibt eine Liste von Dateinamen zurück.
    """
    try:
        secure_dir = _secure_path(path)
        return os.listdir(secure_dir)
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: Verzeichnis nicht gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


@register_tool
def read_text_file(file_path: str):
    """
    Liest den Inhalt einer Textdatei im sicheren Arbeitsbereich und gibt ihn als String zurück.
    """
    try:
        secure_file = _secure_path(file_path)
        with open(secure_file, "r", encoding="utf-8") as f:
            return f.read()
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: Datei nicht gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


@register_tool
def search_string_in_file(file_path: str, search_string: str):
    """
    Durchsucht eine Textdatei im sicheren Arbeitsbereich nach einem String.
    """
    try:
        secure_file = _secure_path(file_path)
        found_lines = []
        with open(secure_file, "r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                if search_string in line:
                    found_lines.append(f"Zeile {i+1}: {line.strip()}")
        return found_lines if found_lines else "String nicht gefunden."
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: Datei nicht gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


# ==============================================================================
# --- Kategorie: Office-Dokumente (Excel, Word) ---
# ==============================================================================


@register_tool
def sum_excel_column(file_path: str, column: str):
    """
    Summiert eine Spalte in einer Excel-Datei (.xlsx) im sicheren Arbeitsbereich.
    """
    try:
        secure_file = _secure_path(file_path)
        df = pd.read_excel(secure_file)
        return df[column].sum()
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: Excel-Datei nicht gefunden."
    except KeyError:
        return f"Fehler: Spalte '{column}' nicht in der Datei gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


@register_tool
def sort_excel_file(file_path: str, by_column: str, output_path: str):
    """
    Sortiert eine Excel-Datei nach einer Spalte und speichert das Ergebnis im sicheren Arbeitsbereich.
    """
    try:
        secure_input = _secure_path(file_path)
        secure_output = _secure_path(output_path)
        df = pd.read_excel(secure_input)
        df_sorted = df.sort_values(by=by_column)
        df_sorted.to_excel(secure_output, index=False)
        return f"Datei erfolgreich nach '{by_column}' sortiert.\nGespeichert unter: {secure_output.absolute()}"
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


@register_tool
def filter_excel_file(file_path: str, column: str, value: str, output_path: str):
    """
    Filtert eine Excel/CSV-Datei im sicheren Arbeitsbereich und speichert das Ergebnis.
    """
    try:
        secure_input = _secure_path(file_path)
        secure_output = _secure_path(output_path)

        if str(secure_input).endswith(".csv"):
            df = pd.read_csv(secure_input)
        else:
            df = pd.read_excel(secure_input)

        df_filtered = df[df[column].astype(str) == value]

        if str(secure_output).endswith(".csv"):
            df_filtered.to_csv(secure_output, index=False)
        else:
            df_filtered.to_excel(secure_output, index=False)

        return f"Datei erfolgreich nach Spalte '{column}' mit Wert '{value}' gefiltert.\nGespeichert unter: {secure_output.absolute()}"
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: Datei nicht gefunden."
    except KeyError:
        return f"Fehler: Spalte '{column}' nicht in der Datei gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


@register_tool
def read_word_document(file_path: str):
    """
    Liest den gesamten Text aus einem Word-Dokument (.docx) im sicheren Arbeitsbereich.
    """
    try:
        secure_file = _secure_path(file_path)
        doc = docx.Document(secure_file)
        return "\n".join([para.text for para in doc.paragraphs])
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Fehler beim Lesen des Word-Dokuments: {e}"


@register_tool
def read_pdf_document(file_path: str):
    """
    Liest den gesamten Text aus einem PDF-Dokument im sicheren Arbeitsbereich.
    """
    try:
        secure_file = _secure_path(file_path)
        reader = PdfReader(secure_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: PDF-Datei nicht gefunden."
    except Exception as e:
        return f"Fehler beim Lesen des PDF-Dokuments: {e}"


@register_tool
def create_word_document(file_path: str, content: str):
    """
    Erstellt ein neues Word-Dokument (.docx) im sicheren Arbeitsbereich.
    """
    try:
        secure_file = _secure_path(file_path)
        document = docx.Document()
        document.add_paragraph(content)
        document.save(secure_file)
        return f"Word-Dokument erfolgreich erstellt.\nPfad: {secure_file.absolute()}"
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Fehler beim Erstellen des Word-Dokuments: {e}"


# ==============================================================================
# --- Kategorie: Kalender & Termine (.ics) ---
# ==============================================================================


@register_tool
def get_upcoming_ics_events(file_path: str, days: int = 7):
    """
    Liest eine iCalendar-Datei (.ics) im sicheren Arbeitsbereich und gibt Termine zurück.
    """
    try:
        secure_file = _secure_path(file_path)
        with open(secure_file, "r", encoding="utf-8") as f:
            cal = ics.Calendar(f.read())

        now = datetime.now().astimezone()
        end_date = now + timedelta(days=days)
        upcoming_events = []

        for event in cal.events:
            if now < event.begin < end_date:
                upcoming_events.append(
                    f"{event.begin.strftime('%Y-%m-%d %H:%M')}: {event.name}"
                )

        return (
            upcoming_events
            if upcoming_events
            else "Keine bevorstehenden Termine gefunden."
        )
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Fehler beim Lesen der Kalenderdatei: {e}"


# ==============================================================================
# --- Kategorie: Datenanalyse & Visualisierung ---
# ==============================================================================


@register_tool
def create_bar_chart(
    file_path: str, x_column: str, y_column: str, output_image_path: str
):
    """
    Erstellt ein Balkendiagramm aus einer Excel/CSV-Datei und speichert es im sicheren Arbeitsbereich.
    """
    try:
        secure_input = _secure_path(file_path)
        secure_output = _secure_path(output_image_path)

        if str(secure_input).endswith(".csv"):
            df = pd.read_csv(secure_input)
        else:
            df = pd.read_excel(secure_input)

        plt.figure(figsize=(10, 6))
        plt.bar(df[x_column], df[y_column])
        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.title(f"Balkendiagramm: {y_column} vs {x_column}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(secure_output)
        return f"Diagramm erfolgreich gespeichert.\nPfad: {secure_output.absolute()}"
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


# ==============================================================================
# --- Kategorie: Web-Suche ---
# ==============================================================================


@register_tool
def google_search(query: str, num_results: int = 5):
    """
    Führt eine Google-Suche durch und gibt Titel, URL und eine Kurzbeschreibung zurück.
    Verhindert die Verwendung von URLs, um SSRF-Risiken zu minimieren.
    """
    logger.info(f"Führe Google-Suche aus: {query}")
    # SSRF-Mitigation: Prüfen, ob die Anfrage wie eine URL aussieht.
    if re.match(r"^\s*https?://", query, re.IGNORECASE):
        logger.warning(f"Abgeblockte URL-Suche: {query}")
        return "Sicherheitsfehler: Direkte URL-Anfragen sind in der Suche nicht erlaubt."
    
    try:
        results = list(search(query, num_results=num_results, advanced=True))
        formatted_results = []
        for i, res in enumerate(results, 1):
            formatted_results.append(
                f"{i}. {res.title}\n   Link: {res.url}\n   Info: {res.description}\n"
            )
        
        if not formatted_results:
            return "Keine Ergebnisse gefunden."
            
        return "\n".join(formatted_results)
    except Exception as e:
        logger.exception(f"Fehler bei der Google-Suche: {query}")
        return f"Fehler bei der Google-Suche: {e}"


# ==============================================================================
# --- Kategorie: Kommunikation ---
# ==============================================================================


@register_tool
def send_email(to_address: str, subject: str, body: str):
    """
    Simuliert das Senden einer E-Mail an die angegebene Adresse mit Betreff und Inhalt.
    (Dies ist ein Platzhalter und sendet keine echte E-Mail.)
    """
    return f"Simulierte E-Mail gesendet an: {to_address}\nBetreff: {subject}\nInhalt: {body}"


# ==============================================================================
# --- Kategorie: System & Terminal ---
# ==============================================================================


@register_tool
def execute_terminal_command(command: str):
    """
    Führt einen Shell-Befehl auf dem System aus und gibt die Ausgabe zurück.
    WARNUNG: Mächtiges Werkzeug. Nur verwenden, wenn der Benutzer explizit danach fragt.
    """
    forbidden_commands = [
        "del", "rm", "format", "shutdown", "taskkill", "deltree", "rd", "rmdir", 
        "mkfs", "dd", "fdisk", "shred", "wget", "curl"
    ]
    # Check for forbidden keywords as standalone words or common variations
    command_lower = command.lower()
    if any(re.search(rf"\b{re.escape(cmd)}\b", command_lower) for cmd in forbidden_commands):
        return "Sicherheitswarnung: Dieser Befehl enthält blockierte Schlüsselwörter und wurde nicht ausgeführt."

    try:
        # Run the command and capture output
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            check=False # Don't raise exception on non-zero exit code, just return stderr
        )
        
        output = result.stdout
        if result.stderr:
            output += f"\n[STDERR]\n{result.stderr}"
            
        if not output.strip():
            return "Befehl ausgeführt (keine Ausgabe)."
            
        return output.strip()
    except Exception as e:
        logger.exception(f"Fehler bei der Ausführung des Befehls: {command}")
        return f"Fehler bei der Ausführung des Befehls: {e}"


@register_tool
def get_system_info():
    """
    Gibt grundlegende Systeminformationen zurück (OS, CPU, RAM).
    """
    try:
        info = {
            "System": platform.system(),
            "Release": platform.release(),
            "Version": platform.version(),
            "Architecture": platform.machine(),
            "Processor": platform.processor(),
            "RAM": f"{round(psutil.virtual_memory().total / (1024**3), 2)} GB"
        }
        return json.dumps(info, indent=2)
    except Exception as e:
        return f"Fehler beim Abrufen der Systeminfos: {e}"


@register_tool
def manage_clipboard(action: str, text: str = ""):
    """
    Verwaltet die Zwischenablage. 'action' kann 'copy' oder 'paste' sein.
    'text' wird nur für 'copy' benötigt.
    """
    try:
        if action == "copy":
            pyperclip.copy(text)
            return "Text in Zwischenablage kopiert."
        elif action == "paste":
            return pyperclip.paste()
        else:
            return "Ungültige Aktion. Verwenden Sie 'copy' oder 'paste'."
    except Exception as e:
        return f"Fehler bei der Zwischenablage: {e}"


@register_tool
def list_processes(count: int = 10):
    """
    Listet die 'count' aktivsten Prozesse nach CPU-Auslastung auf.
    """
    try:
        processes = []
        for proc in sorted(psutil.process_iter(['pid', 'name', 'cpu_percent']), key=lambda x: x.info['cpu_percent'], reverse=True)[:count]:
            processes.append(f"PID: {proc.info['pid']}, Name: {proc.info['name']}, CPU: {proc.info['cpu_percent']}%")
        return "\n".join(processes) if processes else "Keine Prozesse gefunden."
    except Exception as e:
        return f"Fehler beim Auflisten der Prozesse: {e}"
