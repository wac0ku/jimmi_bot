"""Haupt-CLI-Modul für den Jimmi Bot.

Dieses Skript definiert die Befehlszeilenschnittstelle (CLI) des Bots mit Typer.
Es enthält Befehle zum Ausführen von Aufgaben, für interaktive Chats, Sprachsteuerung,
Konfiguration und zum Auflisten der verfügbaren Werkzeuge."""

import os
import sys
import re
from pathlib import Path

import questionary
import speech_recognition as sr
import typer
import google.generativeai as genai
import pandas as pd
import docx
from PyPDF2 import PdfReader
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.json import JSON
from rich.align import Align



from jimmi_bot.config import get_config, set_config_value
from jimmi_bot.executor import execute_tool_call
from jimmi_bot.generator import CodeGenerator
# GUI import removed - project simplified to CLI only
from jimmi_bot.tools import TOOL_REGISTRY, SAFE_WORKDIR

# Force UTF-8 encoding for stdout on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (TypeError, AttributeError):
        # This can fail in some environments like basic shells or older Python versions.
        pass


TOOL_NAME = "Jimmi Bot"
TOOL_VERSION = "1.0"

# --- Rich Console and Typer App Initialization ---
console = Console()
app = typer.Typer(
    help="🚀 Jimmi Bot: Ihr produktiver, lokaler KI-Assistent für das Büro. "
    "Automatisiert Aufgaben, analysiert Daten und hilft Ihnen im Alltag."
)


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
    # Zentriere den Banner im Terminal
    terminal_width = os.get_terminal_size().columns
    centered_banner = "\n".join(line.center(terminal_width) for line in banner.split('\n'))
    
    console.print(centered_banner, style="bold green")
    console.print("🚀 Jimmi Bot - Ihr produktiver, lokaler KI-Assistent für das Büro 🚀\n\n", style="bold yellow", justify="center")

def print_error(message: str):
    """Zeigt eine standardisierte Fehlermeldung an."""
    console.print(Align.center(Panel(Text(message, justify="center"), title="[bold red]Fehler[/bold red]", border_style="red", width=80)))

def print_success(message: str):
    """Zeigt eine standardisierte Erfolgsmeldung an."""
    console.print(Align.center(Panel(Text(message, justify="center"), title="[bold green]Erfolg[/bold green]", border_style="green", width=80)))

def print_info(message: str, title: str = "Info"):
    """Zeigt eine standardisierte Informationsmeldung an."""
    console.print(Align.center(Panel(Text(message, justify="center"), title=f"[bold blue]{title}[/bold blue]", border_style="blue", width=80)))

def centered_input(prompt_text: str) -> str:
    """Zeigt eine zentrierte Eingabeaufforderung an, jetzt mit Questionary."""
    # Diese Funktion wird für Konsistenz beibehalten, kapselt aber questionary.
    # Ein direktes Ersetzen der Aufrufe ist auch möglich.
    return questionary.text(prompt_text).ask()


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
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Nr.", style="dim")
        table.add_column("Datei")
        for i, f in enumerate(found_files):
            table.add_row(str(i + 1), str(f.relative_to(SAFE_WORKDIR)))
        console.print(Align.center(table))
        choice = questionary.text("Bitte wählen Sie die korrekte Datei (Nummer)").ask()
        try:
            # Return None if user cancels the prompt
            if choice is None:
                return None
            return found_files[int(choice) - 1]
        except (ValueError, IndexError):
            return None
            
    return None

def _display_file_preview(file_path: Path):
    """Zeigt eine Vorschau des Dateiinhalts basierend auf dem Dateityp an."""
    preview_content = ""
    title = f"Vorschau für: [cyan]{file_path.name}[/cyan]"
    
    try:
        if file_path.suffix.lower() in ['.csv', '.xlsx']:
            df = pd.read_excel(file_path) if file_path.suffix.lower() == '.xlsx' else pd.read_csv(file_path)
            table = Table(title="Top 5 Zeilen")
            for col in df.columns:
                table.add_column(col)
            for _, row in df.head(5).iterrows():
                table.add_row(*[str(i) for i in row])
            console.print(Align.center(Panel(table, title=title, border_style="green")))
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

    console.print(Align.center(Panel(preview_content, title=title, border_style="green")))


def process_prompt(prompt: str, generator: CodeGenerator, history: list = None):
    """Verarbeitet einen einzelnen Prompt: Kontext, Vorschau, Bestätigung, Ausführung."""
    if not prompt: # Leere Eingabe abfangen
        return None, None
        
    file_match = re.search(r"['\"]?([\w\.\-\_]+\.\w+)['\"]?", prompt)
    
    if file_match:
        filename = file_match.group(1)
        console.print(f"[cyan]Datei '{filename}' im Befehl erkannt. Suche im Arbeitsbereich...[/cyan]")
        file_to_process = _find_file_in_workspace(filename)

        if not file_to_process:
            print_error(f"Konnte die Datei '{filename}' nicht im Arbeitsbereich finden.")
            return None, None
        
        _display_file_preview(file_to_process)
        
        if not questionary.confirm(f"Möchten Sie die Aufgabe '{prompt}' mit der oben angezeigten Datei ausführen?", default=True).ask():
            print_error("Vorgang abgebrochen.")
            return None, None
    
    with console.status("[cyan]Analysiere Anfrage und wähle Werkzeug...[/cyan]"):
        tool_call_json = generator.generate(prompt, history=history)

    console.print(Align.center(Panel(JSON(tool_call_json), title="✨ Geplanter Werkzeug-Aufruf", border_style="magenta", expand=False)))

    if questionary.confirm("Soll dieser Werkzeug-Aufruf ausgeführt werden?", default=True).ask():
        with console.status("[cyan]Führe Werkzeug aus...[/cyan]"):
            result = execute_tool_call(tool_call_json)
        print_success(str(result))
        return tool_call_json, result
    else:
        print_error("Ausführung abgebrochen.")
        return tool_call_json, None


# --- Typer Commands ---

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Haupt-Einstiegspunkt für die Jimmi Bot CLI."""
    if ctx.invoked_subcommand is None and not any(arg in sys.argv for arg in ['--help']):
        show_main_menu()




# GUI command removed - project simplified to CLI only


@app.command()
def version():
    """Zeigt die Version der Anwendung an."""
    console.print(Align.center(f"Jimmi Bot Version: [bold green]0.2.0[/bold green]"))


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
    print_info(prompt, "Ihre Anfrage")
    generator = CodeGenerator()
    process_prompt(prompt, generator)


@app.command()
def fancy():
    """Startet den neuen, modernen TUI-Modus (Cyberpunk Theme)."""
    try:
        from jimmi_bot.tui import JimmiBotTUI
        app = JimmiBotTUI()
        app.run()
    except ImportError as e:
        print_error(f"Fehler beim Starten der TUI: {e}\nIst 'textual' installiert?")
    except Exception as e:
        print_error(f"Unerwarteter Fehler in der TUI: {e}")


@app.command(name="interactive")
def interactive_chat():
    """Startet einen interaktiven Chat-Modus für einen fortlaufenden Dialog mit dem Bot."""
    clear_terminal()
    print_banner()
    print_info("Willkommen im interaktiven Modus!\nStellen Sie Fragen oder geben Sie Aufgaben ein.\nGeben Sie 'exit' ein, um den Chat zu beenden.", "🤖 Jimmi Bot - Interaktiver Modus")
    
    generator = CodeGenerator()
    history = []

    while True:
        try:
            console.print()
            prompt = questionary.text("Du:", qmark="➡️").ask()
            if prompt is None or prompt.lower() == "exit":
                break
            
            print_info(prompt, "Ihre Anfrage")
            tool_call_json, result = process_prompt(prompt, generator, history)

            history.append({"role": "user", "content": prompt})
            if result is not None:
                history.append({"role": "model", "content": str(result)})
            
            if len(history) > 4:
                history = history[-4:]
        except KeyboardInterrupt:
            break
    print_info("Chat beendet.", "Info")

@app.command()
def chatbot():
    """Startet einen direkten Chat mit dem Gemini-Modell."""
    clear_terminal()
    print_banner()
    print_info("Willkommen im Chatbot-Modus!\nStellen Sie Fragen direkt an das Gemini-Modell.\nGeben Sie 'exit' ein, um den Chat zu beenden.", "💬 Jimmi Bot - Chatbot-Modus")

    config = get_config()
    api_key = config.get("gemini_api_key")

    if not api_key:
        print_error("Gemini API Key nicht in der Konfiguration gefunden.\nBitte führen Sie `jimmi-bot config set-gemini-key` aus.")
        return

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-pro')
    chat = model.start_chat(history=[])
    
    while True:
        try:
            console.print()
            prompt = questionary.text("Du:", qmark="💬").ask()
            if prompt is None or prompt.lower() == "exit":
                break
            
            with console.status("[cyan]Sende an Gemini...[/cyan]"):
                response = chat.send_message(prompt)
                console.print(Align.center(Panel(Text(response.text, justify="left"), title="[bold purple]Jimmi[/bold purple]", border_style="round", width=80)))
        except KeyboardInterrupt:
            break
    print_info("Chatbot beendet.", "Info")

@app.command()
def voice():
    """Startet den sprachgesteuerten Modus, um mit dem Bot per Mikrofon zu sprechen."""
    clear_terminal()
    print_banner()
    print_info("Willkommen im Sprachmodus!\nSagen Sie etwas, um eine Aufgabe zu starten.\nSagen Sie 'exit', um den Modus zu beenden.", "🎤 Jimmi Bot - Sprachmodus Aktiv")
    
    recognizer = sr.Recognizer()
    generator = CodeGenerator()

    while True:
        try:
            with sr.Microphone() as source:
                console.print(Align.center("Höre zu..."))
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.listen(source)

            prompt = recognizer.recognize_google(audio, language="de-DE")
            console.print(f"\n[bold blue]Du (gesprochen):[/bold blue] {prompt}\n")

            if "exit" in prompt.lower():
                break

            process_prompt(prompt, generator)

        except sr.UnknownValueError:
            print_error("Konnte die Sprache nicht verstehen. Bitte erneut versuchen.")
        except sr.RequestError as e:
            print_error(f"Fehler beim Abrufen der Ergebnisse vom Spracherkennungsdienst: {e}")
        except Exception as e:
            print_error(f"Ein unerwarteter Fehler ist aufgetreten: {e}")
            break


@app.command(name="list-tools")
def list_tools():
    """Zeigt eine Liste aller verfügbaren Werkzeuge und deren Beschreibungen an."""
    table = Table(title="[bold cyan]Verfügbare Werkzeuge[/bold cyan]", border_style="cyan", show_lines=True)
    table.add_column("Werkzeug", style="bold green", no_wrap=True)
    table.add_column("Beschreibung", style="white")

    for name, func in sorted(TOOL_REGISTRY.items()):
        doc_string = func.__doc__.strip() if func.__doc__ else "Keine Beschreibung verfügbar."
        description = doc_string.split("\n")[0]
        table.add_row(name, description)

    console.print(Align.center(table))


# --- Config Sub-App ---
config_app = typer.Typer(help="Verwaltet die Konfiguration des Jimmi Bots.")
app.add_typer(config_app, name="config")

@config_app.command(name="show")
def config_show():
    """Zeigt die aktuelle Konfiguration an."""
    config_data = get_config()
    print_info(str(config_data), "Aktuelle Konfiguration")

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


# --- Menu and Wizard Functions ---

def show_config_help():
    """Zeigt die Hilfe für das Konfigurationsmenü an."""
    ctx = typer.Context(config_app)
    console.print(config_app.get_help(ctx))

def show_config_menu():
    """Zeigt das Konfigurationsmenü an und verarbeitet die Benutzereingabe."""
    config_menu_items = {
        "1": {"func": config_show, "desc": "Aktuelle Konfiguration anzeigen"},
        "2": {"func": lambda: config_set(questionary.text("Schlüssel eingeben:").ask(), questionary.text("Wert eingeben:").ask()), "desc": "Konfigurationswert setzen"},
        "3": {"func": config_set_gemini_key, "desc": "Gemini API Key setzen"},
        "4": {"func": None, "desc": "Zurück zum Hauptmenü"},
    }

    while True:
        clear_terminal()
        print_banner()

        config_menu_table = Table(title="[bold]Konfigurationsmenü[/bold]", show_header=True, header_style="bold magenta", border_style="blue")
        config_menu_table.add_column("Nr.", style="dim", width=4)
        config_menu_table.add_column("Beschreibung")

        for key, value in config_menu_items.items():
            config_menu_table.add_row(key, value['desc'])

        console.print(Align.center(config_menu_table))

        try:
            choice = questionary.text(
                "Bitte wählen Sie eine Option:",
                validate=lambda val: val in config_menu_items or "Bitte eine gültige Nummer aus der Tabelle eingeben.",
                qmark="➡️"
            ).ask()

            if choice is None or choice == "4":  # User pressed Ctrl+C or chose "Back"
                break

            selected_item = config_menu_items.get(choice)
            if not selected_item:
                print_error("Ungültige Auswahl.")
                questionary.press_any_key_to_continue("Drücken Sie eine beliebige Taste, um fortzufahren...").ask()
                continue

            selected_func = selected_item['func']
            
            clear_terminal()
            print_banner()
            if selected_func: # Only call if it's not None (for "Back to main menu")
                selected_func()
            questionary.press_any_key_to_continue("\nDrücken Sie eine beliebige Taste, um fortzufahren...").ask()

        except KeyboardInterrupt:
            break

def exit_app():
    """Beendet die Anwendung."""
    print_error("Anwendung wird beendet.")
    sys.exit(0)

def first_run_wizard():
    """Führt einen Einrichtungsassistenten für den ersten Start aus."""
    clear_terminal()
    print_banner()
    print_info("Willkommen bei Jimmi Bot! Lassen Sie uns schnell alles für Sie einrichten.", "🎉 Willkommen")
    
    console.print("\n[bold]Schritt 1: Cloud-Funktionen (Optional)[/bold]")
    console.print("Jimmi Bot kann optional die Google Gemini API für leistungsstarke Dokumentenanalysen (PDF, DOCX etc.) nutzen.")
    console.print("Dafür wird ein API Key benötigt. Sie können diesen Schritt überspringen, wenn Sie nur die lokalen Funktionen nutzen möchten.")
    
    if questionary.confirm("Möchten Sie jetzt einen Gemini API Key hinzufügen?", default=True).ask():
        config_set_gemini_key()

    console.print("\n[bold]Schritt 2: Sicherer Arbeitsbereich[/bold]")
    console.print(f"Jimmi Bot verwendet einen sicheren Ordner für alle Dateioperationen, um Ihr System zu schützen.")
    console.print(f"Dieser befindet sich hier: [cyan]{SAFE_WORKDIR}[/cyan]")
    
    if questionary.confirm("Möchten Sie diesen Ordner jetzt öffnen?", default=True).ask():
        os.startfile(SAFE_WORKDIR)

    set_config_value("has_run_before", "True")
    print_success("Einrichtung abgeschlossen!\nSie können nun alle Befehle nutzen. Starten Sie mit `jimmi-bot list-tools`, um zu sehen, was alles möglich ist.")
    questionary.press_any_key_to_continue("\nDrücken Sie eine beliebige Taste, um zum Hauptmenü zurückzukehren...").ask()


def show_main_menu():
    """Zeigt das Hauptmenü an und verarbeitet die Benutzereingabe mit einer Kombination aus Rich und Questionary."""
    
    menu_items = {
        "1": {"func": gui, "cmd": "gui", "desc": "Startet die grafische Benutzeroberfläche"},
        "2": {"func": chatbot, "cmd": "chatbot", "desc": "Startet einen direkten Chat mit Gemini"},
        "3": {"func": interactive_chat, "cmd": "interactive", "desc": "Startet einen interaktiven, werkzeuggestützten Dialog"},
        "4": {"func": voice, "cmd": "voice", "desc": "Startet den sprachgesteuerten Modus"},
        "5": {"func": list_tools, "cmd": "list-tools", "desc": "Listet alle verfügbaren Werkzeuge auf"},
        "6": {"func": show_config_menu, "cmd": "config", "desc": "Zeigt das Konfigurationsmenü"},
        "7": {"func": version, "cmd": "version", "desc": "Zeigt die aktuelle Version"},
        "8": {"func": exit_app, "cmd": "exit", "desc": "Beendet die Anwendung"},
    }
    
    pause_after = [list_tools, version]

    while True:
        clear_terminal()
        print_banner()

        # Display the menu using a rich Table for beautiful output
        menu_table = Table(title="[bold]Hauptmenü[/bold]", show_header=True, header_style="bold magenta", border_style="blue")
        menu_table.add_column("Nr.", style="dim", width=4)
        menu_table.add_column("Beschreibung")
        menu_table.add_column("Befehl", style="bold green")

        for key, value in menu_items.items():
            menu_table.add_row(key, value['desc'], value['cmd'])

        console.print(Align.center(menu_table))
        
        try:
            # Use questionary to ask for the number
            choice = questionary.text(
                "Bitte wählen Sie eine Option:",
                validate=lambda val: val in menu_items or "Bitte eine gültige Nummer aus der Tabelle eingeben.",
                qmark="➡️"
            ).ask()

            if choice is None:  # User pressed Ctrl+C
                exit_app()
                break

            selected_item = menu_items.get(choice)
            if not selected_item:
                # This case is mostly handled by validation, but as a safeguard:
                print_error("Ungültige Auswahl.")
                questionary.press_any_key_to_continue("Drücken Sie eine beliebige Taste, um fortzufahren...").ask()
                continue

            if selected_item["cmd"] == "exit":
                exit_app()
                break

            selected_func = selected_item['func']
            
            clear_terminal()
            print_banner()
            selected_func()

            if selected_func in pause_after:
                questionary.press_any_key_to_continue("\nDrücken Sie eine beliebige Taste, um zum Hauptmenü zurückzukehren...").ask()
        
        except KeyboardInterrupt:
            exit_app()
            break

# --- Main Execution Block ---

if __name__ == "__main__":
    config = get_config()
    if not config.get("has_run_before"):
        first_run_wizard()

    # Simplified entry point: `app()` will handle all command-line arguments.
    # If no arguments are given, the `main` callback will trigger `show_main_menu`.
    app()