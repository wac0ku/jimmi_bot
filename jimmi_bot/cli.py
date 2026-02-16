"""Haupt-CLI-Modul für den Jimmi Bot.

Dieses Skript definiert die Befehlszeilenschnittstelle (CLI) des Bots mit Typer.
Es enthält Befehle zum Ausführen von Aufgaben, für interaktive Chats, Sprachsteuerung,
Konfiguration und zum Auflisten der verfügbaren Werkzeuge."""

import os
import sys
import re
import json
from pathlib import Path
from loguru import logger

import questionary
import speech_recognition as sr
import typer
import pandas as pd
import docx
from PyPDF2 import PdfReader
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.json import JSON
from rich.align import Align
from rich.columns import Columns
from rich.progress import Progress, SpinnerColumn, TextColumn
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory


from jimmi_bot.config import get_config, set_config_value, HISTORY_FILE
from jimmi_bot.executor import execute_tool_call
from jimmi_bot.generator import CodeGenerator
# GUI import removed - project simplified to CLI only
from jimmi_bot.tools import TOOL_REGISTRY, SAFE_WORKDIR

try:
    import google.generativeai as genai
except ImportError:
    genai = None

# Force UTF-8 encoding for stdout on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (TypeError, AttributeError):
        pass


TOOL_NAME = "Jimmi Bot"
TOOL_VERSION = "2.0"

# --- Rich Console and Typer App Initialization ---
console = Console()
app = typer.Typer(
    help="🚀 Jimmi Bot: Ihr produktiver, lokaler KI-Assistent für das Büro. "
    "Automatisiert Aufgaben, analysiert Daten und hilft Ihnen im Alltag."
)

# --- Prompt History Session ---
_prompt_session = None

def _get_prompt_session() -> PromptSession:
    """Returns a reusable prompt session with file-based history for arrow-key navigation."""
    global _prompt_session
    if _prompt_session is None:
        _prompt_session = PromptSession(history=FileHistory(str(HISTORY_FILE)))
    return _prompt_session


def prompt_with_history(prompt_text: str = "➡️ Du: ") -> str:
    """Prompts the user with arrow-key up/down history support."""
    try:
        session = _get_prompt_session()
        return session.prompt(prompt_text)
    except (EOFError, KeyboardInterrupt):
        return None


# --- UI Helper Functions ---

def clear_terminal():
    os.system("cls" if os.name == "nt" else "clear")

def print_banner():
    banner = """
                                                                                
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
    terminal_width = os.get_terminal_size().columns
    centered_banner = "\n".join(line.center(terminal_width) for line in banner.split('\n'))
    
    console.print(centered_banner, style="bold #7aa2f7")
    console.print("🚀 Jimmi Bot - Ihr produktiver, lokaler KI-Assistent für das Büro 🚀\n\n", style="bold #9ece6a", justify="center")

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

def centered_input(prompt_text: str) -> str:
    """Zeigt eine Eingabeaufforderung mit History-Unterstützung an."""
    return prompt_with_history(f"  {prompt_text} ")


# --- Process View Helper ---

def _format_tool_plan(tool_call_json: str) -> Panel:
    """Formats a tool call JSON into a human-readable plan card."""
    try:
        plan = json.loads(tool_call_json)
        tool_name = plan.get("tool_name", "Unbekannt")
        args = plan.get("args", {})

        # Map tool names to friendly German names
        tool_labels = {
            "google_search": "🌐 Google-Suche",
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

        friendly_name = tool_labels.get(tool_name, f"🔧 {tool_name}")

        # Build a clean args display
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
            width=min(70, os.get_terminal_size().columns - 10),
            padding=(1, 2),
        )
    except (json.JSONDecodeError, Exception):
        # Fallback to raw JSON display
        return Panel(
            JSON(tool_call_json),
            title="📋 Geplanter Werkzeug-Aufruf",
            border_style="#7aa2f7",
            width=min(70, os.get_terminal_size().columns - 10),
        )


# --- Core Logic Functions ---

def _find_file_in_workspace(filename: str) -> Path | None:
    """Findet eine Datei intelligent im sicheren Arbeitsbereich."""
    direct_path = SAFE_WORKDIR / filename
    if direct_path.is_file():
        return direct_path

    found_files = list(SAFE_WORKDIR.rglob(f"**/*{filename}*"))
    if len(found_files) == 1:
        return found_files[0]
    
    if len(found_files) > 1:
        print_info(f"Mehrere mögliche Dateien für '{filename}' gefunden:", "Dateiauswahl")
        table = Table(show_header=True, header_style="bold #bb9af7")
        table.add_column("Nr.", style="dim")
        table.add_column("Datei")
        for i, f in enumerate(found_files):
            table.add_row(str(i + 1), str(f.relative_to(SAFE_WORKDIR)))
        console.print(table, justify="center")
        choice = prompt_with_history("  Dateinummer wählen: ")
        try:
            if choice is None:
                return None
            return found_files[int(choice) - 1]
        except (ValueError, IndexError):
            return None
            
    return None

def _display_file_preview(file_path: Path):
    """Zeigt eine Vorschau des Dateiinhalts basierend auf dem Dateityp an."""
    preview_content = ""
    title = f"Vorschau: [cyan]{file_path.name}[/cyan]"
    
    try:
        if file_path.suffix.lower() in ['.csv', '.xlsx']:
            df = pd.read_excel(file_path) if file_path.suffix.lower() == '.xlsx' else pd.read_csv(file_path)
            table = Table(title="Top 5 Zeilen")
            for col in df.columns:
                table.add_column(col)
            for _, row in df.head(5).iterrows():
                table.add_row(*[str(i) for i in row])
            console.print(Panel(table, title=title, border_style="green"), justify="center")
            return
        elif file_path.suffix.lower() == '.docx':
            doc = docx.Document(file_path)
            preview_content = "\n".join([p.text for p in doc.paragraphs[:5]])
            preview_content = (preview_content[:500] + '...') if len(preview_content) > 500 else preview_content
        elif file_path.suffix.lower() == '.pdf':
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages[:1]:
                text += page.extract_text()
            preview_content = (text[:500] + '...') if len(text) > 500 else text
        else:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = [next(f) for _ in range(15)]
                preview_content = "".join(lines)
                if len(lines) == 15:
                    preview_content += "\n..."

    except Exception as e:
        preview_content = f"Fehler beim Lesen der Vorschau: {e}"
        print_error(preview_content)
        return

    console.print(Panel(preview_content, title=title, border_style="green"), justify="center")


def process_prompt(prompt: str, generator: CodeGenerator, history: list = None):
    """Verarbeitet einen einzelnen Prompt mit moderner Fortschrittsanzeige.
    
    Phasen: Analysieren → Plan → Bestätigen → Ausführen → Ergebnis
    Respektiert den agent_mode aus der Konfiguration.
    """
    if not prompt:
        return None, None
    
    config = get_config()
    agent_mode = config.get("agent_mode", "supervised")
    is_autonomous = agent_mode == "autonomous"
        
    file_match = re.search(r"['\"]?([\w\.\-\_]+\.\w+)['\"]?", prompt)
    
    if file_match:
        filename = file_match.group(1)
        console.print(f"  [dim]Datei '{filename}' erkannt. Suche im Arbeitsbereich...[/dim]")
        file_to_process = _find_file_in_workspace(filename)

        if not file_to_process:
            print_error(f"Konnte die Datei '{filename}' nicht finden.")
            return None, None
        
        _display_file_preview(file_to_process)
        
        if not is_autonomous:
            if not questionary.confirm(f"Aufgabe mit dieser Datei ausführen?", default=True).ask():
                print_error("Vorgang abgebrochen.")
                return None, None
    
    # Phase 1: Analysieren
    console.print()
    with console.status("[#7aa2f7]  🔍 Analysiere Anfrage...[/#7aa2f7]", spinner="dots"):
        tool_call_json = generator.generate(prompt, history=history, agent_mode=is_autonomous)

    # Phase 2: Plan anzeigen
    plan_panel = _format_tool_plan(tool_call_json)
    console.print(plan_panel, justify="center")

    # Phase 3: Bestätigung (nur im supervised mode)
    if is_autonomous:
        console.print("  [dim #9ece6a]⚡ Autonomer Modus – Führe direkt aus...[/dim #9ece6a]")
    else:
        if not questionary.confirm("  Aktion ausführen?", default=True).ask():
            print_error("Ausführung abgebrochen.")
            return tool_call_json, None

    # Phase 4: Ausführen
    with console.status("[#7aa2f7]  ⚙️ Führe Aktion aus...[/#7aa2f7]", spinner="dots"):
        result = execute_tool_call(tool_call_json)

    # Phase 5: Ergebnis
    print_success(str(result))
    return tool_call_json, result


# --- Typer Commands ---

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Haupt-Einstiegspunkt für die Jimmi Bot CLI."""
    if ctx.invoked_subcommand is None and not any(arg in sys.argv for arg in ['--help']):
        logger.info("Starte Jimmi Bot Hauptmenü")
        show_main_menu()




# GUI command removed - project simplified to CLI only


@app.command()
def version():
    """Zeigt die Version der Anwendung an."""
    console.print(f"  Jimmi Bot Version: [bold #9ece6a]{TOOL_VERSION}[/bold #9ece6a]", justify="center")


@app.command()
def run(
    prompt: str = typer.Argument(
        ...,
        help="Die auszuführende Aufgabe, z.B. 'Fasse die Datei report.docx zusammen'.",
    )
):
    """Führt eine einzelne, klar definierte Aufgabe aus und beendet sich dann."""
    clear_terminal()
    print_banner()
    print_info(prompt, "📝 Ihre Anfrage")
    generator = CodeGenerator()
    process_prompt(prompt, generator)


@app.command()
def fancy():
    """Startet den neuen, modernen TUI-Modus."""
    try:
        from jimmi_bot.tui import JimmiBotTUI
        tui_app = JimmiBotTUI()
        tui_app.run()
    except ImportError as e:
        logger.error(f"Textual nicht gefunden: {e}")
        print_error(f"Fehler beim Starten der TUI: {e}\nIst 'textual' installiert?")
    except Exception as e:
        logger.exception("Unerwarteter Fehler beim TUI-Start")
        print_error(f"Unerwarteter Fehler in der TUI: {e}")


@app.command(name="interactive")
def interactive_chat():
    """Startet einen interaktiven Chat-Modus für einen fortlaufenden Dialog mit dem Bot."""
    clear_terminal()
    print_banner()
    print_info(
        "Willkommen im interaktiven Modus!\n"
        "Stellen Sie Fragen oder geben Sie Aufgaben ein.\n"
        "Nutzen Sie ↑/↓ für vorherige Eingaben.\n"
        "Geben Sie 'exit' ein, um den Chat zu beenden.",
        "🤖 Interaktiver Modus"
    )
    
    generator = CodeGenerator()
    history = []

    while True:
        try:
            console.print()
            prompt = prompt_with_history("  ➡️ Du: ")
            if prompt is None or prompt.lower() == "exit":
                break
            
            if not prompt.strip():
                continue
            
            tool_call_json, result = process_prompt(prompt, generator, history)

            history.append({"role": "user", "content": prompt})
            if result is not None:
                history.append({"role": "model", "content": str(result)})
            
            if len(history) > 4:
                history = history[-4:]
        except KeyboardInterrupt:
            break
    print_info("Chat beendet.", "👋 Auf Wiedersehen")

@app.command()
def chatbot():
    """Startet einen direkten Chat mit dem Gemini-Modell."""
    if genai is None:
        print_error("Das Paket 'google-generativeai' ist nicht installiert.\nBitte installieren Sie es mit: pip install google-generativeai")
        return

    clear_terminal()
    print_banner()
    print_info(
        "Willkommen im Chatbot-Modus!\n"
        "Stellen Sie Fragen direkt an das Gemini-Modell.\n"
        "Nutzen Sie ↑/↓ für vorherige Eingaben.\n"
        "Geben Sie 'exit' ein, um den Chat zu beenden.",
        "💬 Chatbot-Modus"
    )

    config = get_config()
    api_key = config.get("gemini_api_key")

    if not api_key:
        print_error("Gemini API Key nicht gefunden.\nBitte führen Sie `jimmi-bot config set-gemini-key` aus.")
        return

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(config.get("gemini_model", "gemini-2.5-pro"))
    chat = model.start_chat(history=[])
    
    while True:
        try:
            console.print()
            prompt = prompt_with_history("  💬 Du: ")
            if prompt is None or prompt.lower() == "exit":
                break
            
            with console.status("[#7aa2f7]  Sende an Gemini...[/#7aa2f7]", spinner="dots"):
                response = chat.send_message(prompt)
                console.print(Panel(
                    Text(response.text, justify="left"),
                    title="[bold #bb9af7]Jimmi[/bold #bb9af7]",
                    border_style="#bb9af7",
                    width=min(80, os.get_terminal_size().columns - 4),
                    padding=(1, 2),
                ), justify="center")
        except KeyboardInterrupt:
            break
    print_info("Chatbot beendet.", "👋 Auf Wiedersehen")

@app.command()
def voice():
    """Startet den sprachgesteuerten Modus, um mit dem Bot per Mikrofon zu sprechen."""
    clear_terminal()
    print_banner()
    print_info(
        "Willkommen im Sprachmodus!\n"
        "Sagen Sie etwas, um eine Aufgabe zu starten.\n"
        "Sagen Sie 'exit', um den Modus zu beenden.",
        "🎤 Sprachmodus Aktiv"
    )
    
    recognizer = sr.Recognizer()
    generator = CodeGenerator()

    while True:
        try:
            with sr.Microphone() as source:
                console.print("  [dim]🎤 Höre zu...[/dim]", justify="center")
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.listen(source)

            prompt = recognizer.recognize_google(audio, language="de-DE")
            console.print(f"\n  [bold #7aa2f7]Du (gesprochen):[/bold #7aa2f7] {prompt}\n")

            if "exit" in prompt.lower():
                break

            process_prompt(prompt, generator)

        except sr.UnknownValueError:
            print_error("Konnte die Sprache nicht verstehen. Bitte erneut versuchen.")
        except sr.RequestError as e:
            print_error(f"Fehler beim Spracherkennungsdienst: {e}")
        except Exception as e:
            print_error(f"Ein unerwarteter Fehler ist aufgetreten: {e}")
            break


@app.command(name="list-tools")
def list_tools():
    """Zeigt eine Liste aller verfügbaren Werkzeuge und deren Beschreibungen an."""
    table = Table(
        title="[bold #7aa2f7]Verfügbare Werkzeuge[/bold #7aa2f7]",
        border_style="#7aa2f7",
        show_lines=True,
        padding=(0, 1),
    )
    table.add_column("Werkzeug", style="bold #9ece6a", no_wrap=True)
    table.add_column("Beschreibung", style="white")

    for name, func in sorted(TOOL_REGISTRY.items()):
        doc_string = func.__doc__.strip() if func.__doc__ else "Keine Beschreibung verfügbar."
        description = doc_string.split("\n")[0]
        table.add_row(name, description)

    console.print(table, justify="center")


# --- Config Sub-App ---
config_app = typer.Typer(help="Verwaltet die Konfiguration des Jimmi Bots.")
app.add_typer(config_app, name="config")

@config_app.command(name="show")
def config_show():
    """Zeigt die aktuelle Konfiguration an."""
    config_data = get_config()
    # Hide sensitive keys in display
    display = {k: ("***" if "key" in k.lower() and v else v) for k, v in config_data.items()}
    print_info(json.dumps(display, indent=2, ensure_ascii=False), "⚙️ Konfiguration")

@config_app.command(name="set")
def config_set(key: str = typer.Argument(..., help="Der Konfigurationsschlüssel."), value: str = typer.Argument(..., help="Der zu setzende Wert.")):
    """Setzt einen Konfigurationswert."""
    set_config_value(key, value)
    print_success(f"Konfiguration aktualisiert: '{key}' wurde auf '{value}' gesetzt.")

@config_app.command(name="set-gemini-key")
def config_set_gemini_key():
    """Setzt den Gemini API Key."""
    set_config_value("gemini_api_key", None)
    print_success("Gemini API Key wurde verschlüsselt gespeichert.")

@config_app.command(name="agent-mode")
def config_agent_mode(
    mode: str = typer.Argument(..., help="'supervised' (Standard) oder 'autonomous'"),
):
    """Setzt den Agent-Modus: 'supervised' (Nutzer bestätigt) oder 'autonomous' (Agent übernimmt)."""
    if mode not in ("supervised", "autonomous"):
        print_error("Ungültiger Modus. Nutzen Sie 'supervised' oder 'autonomous'.")
        return
    set_config_value("agent_mode", mode)
    if mode == "autonomous":
        print_success("Agent-Modus: ⚡ Autonom – Der Agent führt Aktionen ohne Bestätigung aus.")
    else:
        print_success("Agent-Modus: 🛡️ Überwacht – Sie bestätigen jede Aktion vor der Ausführung.")


# --- Menu and Wizard Functions ---

def show_config_help():
    """Zeigt die Hilfe für das Konfigurationsmenü an."""
    ctx = typer.Context(config_app)
    console.print(config_app.get_help(ctx))

def show_config_menu():
    """Zeigt das Konfigurationsmenü an und verarbeitet die Benutzereingabe."""
    config_menu_items = {
        "1": {"func": config_show, "desc": "Aktuelle Konfiguration anzeigen"},
        "2": {"func": lambda: config_set(
            prompt_with_history("  Schlüssel: "),
            prompt_with_history("  Wert: ")
        ), "desc": "Konfigurationswert setzen"},
        "3": {"func": config_set_gemini_key, "desc": "Gemini API Key setzen"},
        "4": {"func": _toggle_agent_mode_menu, "desc": "Agent-Modus umschalten"},
        "5": {"func": None, "desc": "Zurück zum Hauptmenü"},
    }

    while True:
        clear_terminal()
        print_banner()

        config_menu_table = Table(
            title="[bold]⚙️ Konfiguration[/bold]",
            show_header=True,
            header_style="bold #bb9af7",
            border_style="#7aa2f7",
        )
        config_menu_table.add_column("Nr.", style="dim", width=4)
        config_menu_table.add_column("Beschreibung")

        for key, value in config_menu_items.items():
            config_menu_table.add_row(key, value['desc'])

        # Show current agent mode
        config = get_config()
        mode = config.get("agent_mode", "supervised")
        mode_display = "⚡ Autonom" if mode == "autonomous" else "🛡️ Überwacht"
        console.print(config_menu_table, justify="center")
        console.print(f"\n  [dim]Aktueller Agent-Modus: {mode_display}[/dim]\n", justify="center")

        try:
            choice = prompt_with_history("  Option wählen: ")

            if choice is None or choice == "5":
                break

            selected_item = config_menu_items.get(choice)
            if not selected_item:
                print_error("Ungültige Auswahl.")
                questionary.press_any_key_to_continue("Drücken Sie eine beliebige Taste...").ask()
                continue

            selected_func = selected_item['func']
            
            clear_terminal()
            print_banner()
            if selected_func:
                selected_func()
            questionary.press_any_key_to_continue("\nDrücken Sie eine beliebige Taste...").ask()

        except KeyboardInterrupt:
            break


def _toggle_agent_mode_menu():
    """Interaktives Umschalten des Agent-Modus."""
    config = get_config()
    current = config.get("agent_mode", "supervised")
    new_mode = "autonomous" if current == "supervised" else "supervised"
    set_config_value("agent_mode", new_mode)
    if new_mode == "autonomous":
        print_success("Agent-Modus auf ⚡ Autonom umgestellt.\nAktionen werden ohne Bestätigung ausgeführt.")
    else:
        print_success("Agent-Modus auf 🛡️ Überwacht umgestellt.\nSie bestätigen jede Aktion vor der Ausführung.")


def exit_app():
    """Beendet die Anwendung."""
    print_info("Anwendung wird beendet.", "👋 Auf Wiedersehen")
    sys.exit(0)

def first_run_wizard():
    """Führt einen Einrichtungsassistenten für den ersten Start aus."""
    clear_terminal()
    print_banner()
    print_info("Willkommen bei Jimmi Bot!\nLassen Sie uns alles einrichten.", "🎉 Willkommen")
    
    console.print("\n  [bold]Schritt 1: Cloud-Funktionen (Optional)[/bold]")
    console.print("  Jimmi Bot kann die Google Gemini API für leistungsstarke Analysen nutzen.")
    console.print("  Sie können diesen Schritt überspringen.\n")
    
    if questionary.confirm("  Möchten Sie jetzt einen Gemini API Key hinzufügen?", default=True).ask():
        config_set_gemini_key()

    console.print(f"\n  [bold]Schritt 2: Sicherer Arbeitsbereich[/bold]")
    console.print(f"  Jimmi Bot nutzt einen sicheren Ordner für Dateioperationen:")
    console.print(f"  [#7aa2f7]{SAFE_WORKDIR}[/#7aa2f7]\n")
    
    if questionary.confirm("  Möchten Sie diesen Ordner jetzt öffnen?", default=True).ask():
        os.startfile(SAFE_WORKDIR)

    console.print(f"\n  [bold]Schritt 3: Agent-Modus[/bold]")
    console.print("  [#9ece6a]Überwacht[/#9ece6a]: Sie bestätigen jede Aktion (empfohlen)")
    console.print("  [#e0af68]Autonom[/#e0af68]: Der Agent führt Aktionen sofort aus\n")
    
    mode_choice = questionary.select(
        "  Agent-Modus wählen:",
        choices=["Überwacht (empfohlen)", "Autonom"],
        default="Überwacht (empfohlen)",
    ).ask()
    
    if mode_choice and "Autonom" in mode_choice:
        set_config_value("agent_mode", "autonomous")
    else:
        set_config_value("agent_mode", "supervised")

    set_config_value("has_run_before", "True")
    print_success("Einrichtung abgeschlossen!\nStarten Sie mit `jimmi-bot list-tools`, um alle Werkzeuge zu sehen.")
    questionary.press_any_key_to_continue("\nDrücken Sie eine beliebige Taste...").ask()


def show_main_menu():
    """Zeigt das Hauptmenü an."""
    
    menu_items = {
        "1": {"func": fancy, "cmd": "fancy", "desc": "Startet die moderne TUI-Oberfläche"},
        "2": {"func": chatbot, "cmd": "chatbot", "desc": "Direkter Chat mit Gemini"},
        "3": {"func": interactive_chat, "cmd": "interactive", "desc": "Interaktiver werkzeuggestützter Dialog"},
        "4": {"func": voice, "cmd": "voice", "desc": "Sprachgesteuerter Modus"},
        "5": {"func": list_tools, "cmd": "list-tools", "desc": "Verfügbare Werkzeuge anzeigen"},
        "6": {"func": show_config_menu, "cmd": "config", "desc": "Konfiguration verwalten"},
        "7": {"func": version, "cmd": "version", "desc": "Version anzeigen"},
        "8": {"func": exit_app, "cmd": "exit", "desc": "Beenden"},
    }
    
    pause_after = [list_tools, version]

    while True:
        clear_terminal()
        print_banner()

        # Show agent mode status
        config = get_config()
        mode = config.get("agent_mode", "supervised")
        mode_display = "⚡ Autonom" if mode == "autonomous" else "🛡️ Überwacht"
        console.print(f"  [dim]Agent-Modus: {mode_display}[/dim]\n", justify="center")

        menu_table = Table(
            title="[bold]Hauptmenü[/bold]",
            show_header=True,
            header_style="bold #bb9af7",
            border_style="#7aa2f7",
            padding=(0, 1),
        )
        menu_table.add_column("Nr.", style="dim", width=4)
        menu_table.add_column("Beschreibung")
        menu_table.add_column("Befehl", style="bold #9ece6a")

        for key, value in menu_items.items():
            menu_table.add_row(key, value['desc'], value['cmd'])

        console.print(menu_table, justify="center")
        
        try:
            choice = prompt_with_history("  Option wählen: ")

            if choice is None:
                exit_app()
                break

            selected_item = menu_items.get(choice)
            if not selected_item:
                print_error("Ungültige Auswahl.")
                questionary.press_any_key_to_continue("Drücken Sie eine beliebige Taste...").ask()
                continue

            if selected_item["cmd"] == "exit":
                exit_app()
                break

            selected_func = selected_item['func']
            
            clear_terminal()
            print_banner()
            selected_func()

            if selected_func in pause_after:
                questionary.press_any_key_to_continue("\nDrücken Sie eine beliebige Taste...").ask()
        
        except KeyboardInterrupt:
            exit_app()
            break

# --- Main Execution Block ---

if __name__ == "__main__":
    config = get_config()
    if not config.get("has_run_before"):
        first_run_wizard()

    app()