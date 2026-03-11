"""
System and terminal tools.
"""

import os
import json
import psutil
import platform
import subprocess
import re
import pyperclip
import questionary
from loguru import logger

from jimmi_bot.tools.registry import register_tool
from jimmi_bot.tools.security import _secure_path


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


@register_tool
def execute_terminal_command(command: str):
    """
    Führt einen Shell-Befehl auf dem System aus und gibt die Ausgabe zurück.
    WARNUNG: Mächtiges Werkzeug. Erfordert explizite Bestätigung des Benutzers für jeden Befehl.
    """
    forbidden_commands = [
        "del", "rm", "format", "shutdown", "taskkill", "deltree", "rd", "rmdir", 
        "mkfs", "dd", "fdisk", "shred", "wget", "curl"
    ]
    # Check for forbidden keywords strictly
    command_lower = command.lower()
    if any(re.search(rf"\b{re.escape(cmd)}\b", command_lower) for cmd in forbidden_commands):
        return "Sicherheitswarnung: Dieser Befehl enthält blockierte Schlüsselwörter und wurde automatisch blockiert."

    # Explicit User Confirmation
    # This happens inside the tool execution, which pauses the flow until user responds.
    try:
        confirmed = questionary.confirm(
            f"ACHTUNG: Der Agent möchte folgenden Befehl ausführen:\n\n  > {command}\n\nAusführen?",
            default=False
        ).ask()
        
        if not confirmed:
            return "Benutzer hat die Ausführung des Befehls verweigert."
            
    except Exception as e:
        # Fallback if questionary fails (e.g. non-interactive mode which we don't officially support but good to handle)
        return f"Fehler bei der Sicherheitsabfrage, Befehl nicht ausgeführt: {e}"

    try:
        # Run the command and capture output
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            check=False 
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
