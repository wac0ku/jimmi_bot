"""Gemeinsame UI-Hilfsfunktionen für CLI und TUI.

Enthält Banner, Formatierungs- und Anzeigefunktionen die von beiden
Interfaces gemeinsam genutzt werden.
"""

import os
import json

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.json import JSON

console = Console()

TOOL_VERSION = "2.1-beta"

# --- ASCII Banner ---
BANNER_ASCII = """
                                                                                
        ██╗██╗███╗   ███╗███╗   ███╗██╗    ██████╗  ██████╗ ████████╗       
        ██║██║████╗ ████║████╗ ████║██║    ██╔══██╗██╔═══██╗╚══██╔══╝       
        ██║██║██╔████╔██║██╔████╔██║██║    ██████╔╝██║   ██║   ██║          
   ██   ██║██║██║╚██╔╝██║██║╚██╔╝██║██║    ██╔══██╗██║   ██║   ██║          
   ╚█████╔╝██║██║ ╚═╝ ██║██║ ╚═╝ ██║██║    ██████╔╝╚██████╔╝   ██║          
    ╚════╝ ╚═╝╚═╝     ╚═╝╚═╝     ╚═╝╚═╝    ╚═════╝  ╚═════╝    ╚═╝          
██████╗ ██╗   ██╗    ██╗    ██╗ █████╗  ██████╗ ██████╗ ██╗  ██╗██╗   ██╗
██╔══██╗╚██╗ ██╔╝    ██║    ██║██╔══██╗██╔════╝██╔═████╗██║ ██╔╝██║   ██║
██████╔╝ ╚████╔╝     ██║ █╗ ██║███████║██║     ██║██╔██║█████╔╝ ██║   ██║
██╔══██╗  ╚██╔╝      ██║███╗██║██╔══██║██║     ████╔╝██║██╔═██╗ ██║   ██║
██████╔╝   ██║       ╚███╔███╔╝██║  ██║╚██████╗╚██████╔╝██║  ██╗╚██████╔╝
╚═════╝    ╚═╝        ╚══╝╚══╝ ╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ 
                                                                                                                                                    
"""

# --- Tool Friendly Names ---
TOOL_LABELS = {
    "google_search": "🌐 Websuche",
    "read_text_file": "📄 Datei lesen",
    "list_files_in_directory": "📂 Dateien auflisten",
    "execute_terminal_command": "💻 Terminal-Befehl",
    "sum_excel_column": "📊 Excel-Summe",
    "sort_excel_file": "📊 Excel sortieren",
    "filter_excel_file": "📊 Excel filtern",
    "read_word_document": "📝 Word lesen",
    "read_pdf_document": "📕 PDF lesen",
    "create_word_document": "📝 Word erstellen",
    "create_bar_chart": "📈 Diagramm erstellen",
    "get_upcoming_ics_events": "🗓️ Kalender",
    "send_email": "✉️ E-Mail senden",
    "say": "🔊 Sprachausgabe",
    "get_system_info": "💻 Systeminfo",
    "manage_clipboard": "📋 Zwischenablage",
    "list_processes": "⚙️ Prozessliste",
    "search_string_in_file": "🔍 Datei durchsuchen",
}


def clear_terminal():
    """Leert das Terminal."""
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    """Zeigt den Jimmi Bot ASCII-Banner an."""
    terminal_width = os.get_terminal_size().columns
    centered_banner = "\n".join(line.center(terminal_width) for line in BANNER_ASCII.split('\n'))
    
    console.print(centered_banner, style="bold #7aa2f7")
    console.print(f"🚀 Jimmi Bot v{TOOL_VERSION} - Ihr produktiver, lokaler KI-Assistent für das Büro 🚀\n\n", style="bold #9ece6a", justify="center")


def print_error(message: str):
    """Zeigt eine standardisierte Fehlermeldung an."""
    console.print(Panel(
        Text(message, justify="center"),
        title="[bold red]✗ Fehler[/bold red]",
        border_style="red",
        width=min(80, os.get_terminal_size().columns - 4),
        padding=(1, 2),
    ), justify="center")


def print_success(message: str):
    """Zeigt eine standardisierte Erfolgsmeldung an."""
    console.print(Panel(
        Text(message, justify="center"),
        title="[bold green]✓ Erfolg[/bold green]",
        border_style="green",
        width=min(80, os.get_terminal_size().columns - 4),
        padding=(1, 2),
    ), justify="center")


def print_info(message: str, title: str = "Info"):
    """Zeigt eine standardisierte Informationsmeldung an."""
    console.print(Panel(
        Text(message, justify="center"),
        title=f"[bold #7aa2f7]{title}[/bold #7aa2f7]",
        border_style="#7aa2f7",
        width=min(80, os.get_terminal_size().columns - 4),
        padding=(1, 2),
    ), justify="center")


def format_tool_plan(tool_call_json: str, max_width: int = None) -> Panel:
    """Formatiert einen Tool-Call-JSON in eine benutzerfreundliche Plan-Karte.
    
    Wird von CLI und TUI gemeinsam genutzt. Zeigt dem User KEIN JSON,
    sondern eine verständliche Beschreibung der geplanten Aktion.
    """
    if max_width is None:
        try:
            max_width = min(70, os.get_terminal_size().columns - 10)
        except (ValueError, OSError):
            max_width = 70
            
    try:
        plan = json.loads(tool_call_json)
        tool_name = plan.get("tool_name", "Unbekannt")
        args = plan.get("args", {})

        friendly_name = TOOL_LABELS.get(tool_name, f"🔧 {tool_name}")

        # Build clean args display – no raw JSON!
        args_lines = []
        for key, value in args.items():
            display_val = str(value)
            if len(display_val) > 60:
                display_val = display_val[:57] + "..."
            args_lines.append(f"  [dim]•[/dim] [#bb9af7]{key}[/#bb9af7]: {display_val}")

        args_text = "\n".join(args_lines) if args_lines else "  [dim]Keine Parameter[/dim]"

        content = f"[bold]{friendly_name}[/bold]\n\n{args_text}"

        return Panel(
            content,
            title="[bold #7aa2f7]📋 Geplante Aktion[/bold #7aa2f7]",
            border_style="#7aa2f7",
            width=max_width,
            padding=(1, 2),
        )
    except (json.JSONDecodeError, Exception):
        return Panel(
            "[dim]Aktion wird vorbereitet...[/dim]",
            title="📋 Geplante Aktion",
            border_style="#7aa2f7",
            width=max_width,
        )
