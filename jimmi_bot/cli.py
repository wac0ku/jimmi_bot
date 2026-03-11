"""Haupt-CLI-Modul für den Jimmi Bot.

Dieses Skript definiert die Befehlszeilenschnittstelle (CLI) des Bots mit Typer.
Es enthält Befehle zum Ausführen von Aufgaben, für interaktive Chats, Sprachsteuerung,
Konfiguration und zum Auflisten der verfügbaren Werkzeuge.

Refaktoriert: UI-Funktionen in ui.py, Thinking-Prozess in thinking.py,
Prompt-Evaluierung in prompt_evaluator.py.
"""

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
from rich.table import Table
from rich.text import Text
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings


from jimmi_bot.config import get_config, set_config_value, HISTORY_FILE
from jimmi_bot.executor import execute_tool_call, execute_task_plan
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.tools import TOOL_REGISTRY, SAFE_WORKDIR
from jimmi_bot.ui import (
    console, clear_terminal, print_banner, print_error, print_success,
    print_info, format_tool_plan, TOOL_VERSION,
)
from jimmi_bot.thinking import ThinkingProcess, ThinkingPhase
from jimmi_bot.prompt_evaluator import PromptEvaluator, PromptComplexity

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

# --- Typer App ---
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


def _get_key_bindings():
    """Returns the key bindings for the prompt session."""
    kb = KeyBindings()

    @kb.add("f4")
    def _(event):
        """Toggles TTS on/off."""
        config = get_config()
        current_state = config.get("tts_enabled", False)
        new_state = not current_state
        set_config_value("tts_enabled", new_state)
        
        state_str = "[green]An[/green]" if new_state else "[red]Aus[/red]"
        console.print(f"\n  🔊 Sprachausgabe: {state_str}")

    @kb.add("f1")
    def _(event):
        """Shows help overlay."""
        console.print("\n")
        _show_shortcuts_help()

    return kb


def prompt_with_history(prompt_text: str = "➡️ Du: ") -> str:
    """Prompts the user with arrow-key up/down history support and key bindings."""
    try:
        session = _get_prompt_session()
        return session.prompt(prompt_text, key_bindings=_get_key_bindings())
    except (EOFError, KeyboardInterrupt):
        return None


def _show_shortcuts_help():
    """Zeigt eine kompakte Übersicht der Tastenkürzel."""
    table = Table(
        title="[bold #7aa2f7]⌨️ Tastenkürzel[/bold #7aa2f7]",
        border_style="#7aa2f7",
        show_lines=False,
        padding=(0, 1),
    )
    table.add_column("Taste", style="bold #bb9af7", width=10)
    table.add_column("Funktion")
    table.add_row("↑ / ↓", "Vorherige Eingaben durchblättern")
    table.add_row("F1", "Diese Hilfe anzeigen")
    table.add_row("F4", "Sprachausgabe ein/aus")
    table.add_row("exit", "Programm beenden")
    table.add_row("?", "Schnellhilfe")
    console.print(table, justify="center")
    console.print()


# --- File Helper Functions ---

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
            from rich.panel import Panel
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

    from rich.panel import Panel
    console.print(Panel(preview_content, title=title, border_style="green"), justify="center")


# --- Core Logic: Process Prompt with Thinking Process ---

def process_prompt(prompt: str, generator: CodeGenerator, history: list = None):
    """Verarbeitet einen Prompt mit sichtbarem Denkprozess.
    
    Phasen: 🧠 Verstehen → 📋 Planen → ⚙️ Ausführen → ✅ Bewerten
    Kein JSON wird dem User angezeigt!
    """
    if not prompt:
        return None, None
    
    # Handle quick help
    if prompt.strip() in ("?", "help", "hilfe"):
        _show_shortcuts_help()
        return None, None
    
    config = get_config()
    agent_mode = config.get("agent_mode", "supervised")
    is_autonomous = agent_mode == "autonomous"
    
    # Initialize thinking process and prompt evaluator
    thinking = ThinkingProcess()
    evaluator = PromptEvaluator()
    
    thinking.start(prompt)
    
    # === Phase 1: VERSTEHEN ===
    thinking.enter_phase(ThinkingPhase.VERSTEHEN, "Analysiere Ihre Anfrage...")
    
    analysis = evaluator.evaluate(prompt)
    thinking.update_phase(analysis.summary)
    thinking.complete_phase(ThinkingPhase.VERSTEHEN, analysis.to_user_friendly())
    
    # File handling
    if analysis.entities.get("filename"):
        filename = analysis.entities["filename"]
        if isinstance(filename, list):
            filename = filename[0]
        
        console.print(f"  [dim]📁 Datei '{filename}' erkannt. Suche im Arbeitsbereich...[/dim]")
        file_to_process = _find_file_in_workspace(filename)
        
        if not file_to_process:
            print_error(f"Konnte die Datei '{filename}' nicht finden.")
            return None, None
        
        _display_file_preview(file_to_process)
        
        if not is_autonomous:
            if not questionary.confirm(f"Aufgabe mit dieser Datei ausführen?", default=True).ask():
                print_error("Vorgang abgebrochen.")
                return None, None
    
    # === Phase 2: PLANEN ===
    thinking.enter_phase(ThinkingPhase.PLANEN, analysis.to_user_friendly())
    
    if analysis.complexity == PromptComplexity.COMPLEX and analysis.subtasks:
        # Multi-step task
        thinking.update_phase(f"Plane {len(analysis.subtasks)} Schritte...")
        
        with console.status("[#bb9af7]  📋 Erstelle Ausführungsplan...[/#bb9af7]", spinner="dots"):
            tool_calls = generator.generate_task_plan(prompt, analysis.subtasks)
        
        # Show plan overview (no JSON!)
        plan_table = Table(
            title="[bold #bb9af7]📋 Ausführungsplan[/bold #bb9af7]",
            border_style="#bb9af7",
            show_lines=True,
        )
        plan_table.add_column("Schritt", style="dim", width=8)
        plan_table.add_column("Aktion")
        
        for i, tc in enumerate(tool_calls):
            try:
                parsed = json.loads(tc)
                from jimmi_bot.ui import TOOL_LABELS
                name = parsed.get("tool_name", "?")
                friendly = TOOL_LABELS.get(name, f"🔧 {name}")
                plan_table.add_row(f"  {i+1}", friendly)
            except Exception:
                plan_table.add_row(f"  {i+1}", "Aktion wird vorbereitet...")
        
        console.print(plan_table, justify="center")
        thinking.complete_phase(ThinkingPhase.PLANEN, f"{len(tool_calls)} Schritte geplant")
    else:
        # Single tool call
        with console.status("[#7aa2f7]  🔍 Analysiere Anfrage...[/#7aa2f7]", spinner="dots"):
            tool_call_json = generator.generate(prompt, history=history, agent_mode=is_autonomous)
        
        tool_calls = [tool_call_json]
        
        # Show plan (human-friendly, no JSON!)
        plan_panel = format_tool_plan(tool_call_json)
        console.print(plan_panel, justify="center")
        thinking.complete_phase(ThinkingPhase.PLANEN, "Einzelne Aktion geplant")
    
    # === Phase 3: AUSFÜHREN ===
    if is_autonomous:
        console.print("  [dim #9ece6a]⚡ Autonomer Modus – Führe direkt aus...[/dim #9ece6a]")
    else:
        if not questionary.confirm("  Aktion ausführen?", default=True).ask():
            print_error("Ausführung abgebrochen.")
            return tool_calls[0] if tool_calls else None, None
    
    thinking.enter_phase(ThinkingPhase.AUSFUEHREN)
    
    if len(tool_calls) > 1:
        # Multi-step execution with progress
        def step_callback(step_num, total, result):
            console.print(f"  [bold #9ece6a]✓[/bold #9ece6a] Schritt {step_num}/{total} abgeschlossen")
        
        results = execute_task_plan(
            tool_calls,
            step_callback=step_callback,
        )
        final_result = "\n\n".join([f"Schritt {i+1}: {r}" for i, r in enumerate(results)])
    else:
        with console.status("[#7aa2f7]  ⚙️ Führe Aktion aus...[/#7aa2f7]", spinner="dots"):
            final_result = execute_tool_call(tool_calls[0])
    
    thinking.complete_phase(ThinkingPhase.AUSFUEHREN, "Ausführung abgeschlossen")
    
    # === Phase 4: BEWERTEN ===
    thinking.enter_phase(ThinkingPhase.BEWERTEN)
    thinking.show_summary(final_result)
    
    return tool_calls[0] if tool_calls else None, final_result


# --- Typer Commands ---

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Haupt-Einstiegspunkt für die Jimmi Bot CLI."""
    if ctx.invoked_subcommand is None and not any(arg in sys.argv for arg in ['--help']):
        logger.info("Starte Jimmi Bot Hauptmenü")
        show_main_menu()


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
        "Drücken Sie F1 für Hilfe, F4 für Sprachausgabe.\n"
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
            
            if len(history) > 10:
                history = history[-10:]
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
            
            from rich.panel import Panel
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
    # Show config as table, NOT raw JSON!
    table = Table(
        title="[bold #7aa2f7]⚙️ Konfiguration[/bold #7aa2f7]",
        border_style="#7aa2f7",
        show_lines=True,
    )
    table.add_column("Einstellung", style="bold #bb9af7")
    table.add_column("Wert")
    
    for k, v in config_data.items():
        display_val = "***" if "key" in k.lower() and v else str(v)
        table.add_row(k, display_val)
    
    console.print(table, justify="center")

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


# --- Menu Functions ---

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

        # Show agent mode and shortcut hints
        config = get_config()
        mode = config.get("agent_mode", "supervised")
        mode_display = "⚡ Autonom" if mode == "autonomous" else "🛡️ Überwacht"
        console.print(f"  [dim]Agent-Modus: {mode_display}  |  F1: Hilfe  |  F4: Sprache[/dim]\n", justify="center")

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