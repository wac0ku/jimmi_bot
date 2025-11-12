"""Haupt-CLI-Modul für den Jimmi Bot.

Dieses Skript definiert die Befehlszeilenschnittstelle (CLI) des Bots mit Typer.
Es enthält Befehle zum Ausführen von Aufgaben, für interaktive Chats, Sprachsteuerung,
Konfiguration und zum Auflisten der verfügbaren Werkzeuge.
"""

import sys

import speech_recognition as sr
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from rich.json import JSON

from jimmi_bot.config import get_config, set_config_value
from jimmi_bot.executor import execute_tool_call
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.gui import start_gui
from jimmi_bot.tools import TOOL_REGISTRY

# Force UTF-8 encoding for stdout on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


app = typer.Typer(
    help="🚀 Jimmi Bot: Ihr produktiver, lokaler KI-Assistent für das Büro. "
    "Automatisiert Aufgaben, analysiert Daten und hilft Ihnen im Alltag."
)
console = Console()


@app.callback()
def main():
    """
    Jimmi Bot CLI
    """
    pass


@app.command()
def gui():
    """Startet die grafische Benutzeroberfläche (GUI) des Jimmi Bots."""
    console.print("[bold green]Starte die Jimmi Bot GUI...[/bold green]")
    start_gui()


@app.command()
def version():
    """
    Show the application's version.
    """
    console.print(f"Jimmi Bot Version: [bold green]0.2.0[/bold green]")


def consent_check(prompt: str) -> bool:
    """
    Prüft, ob der Benutzer der Verarbeitung von potenziell sensiblen lokalen Dateien zustimmt.
    Die Prüfung wird ausgelöst, wenn Dateiendungen wie .xlsx, .docx etc. im Prompt erkannt werden.
    Die Zustimmung kann in der Konfiguration deaktiviert werden.
    """
    config = get_config()
    if not config.get("consent_required", True):
        return True

    file_extensions = [".xlsx", ".docx", ".pdf", ".csv", ".json", ".ics"]
    if any(ext in prompt.lower() for ext in file_extensions):
        console.print(
            "[bold yellow]Warnung:[/bold yellow] Der Bot könnte auf eine lokale Datei zugreifen."
        )
        if typer.confirm("Sind Sie mit der Verarbeitung einverstanden?", default=True):
            return True
        return False
    return True


def process_prompt(prompt: str, generator: CodeGenerator, history: list = None):
    """
    Verarbeitet einen einzelnen Prompt: Tool-Aufruf generieren, anzeigen und ausführen.
    """
    if not consent_check(prompt):
        console.print("[red]Vorgang abgebrochen.[/red]")
        return None, None  # Return None to signify abortion

    config = get_config()
    auto_execute = config.get("auto_execute_mode", False)

    with console.status("[cyan]Analysiere Anfrage und wähle Werkzeug...[/cyan]"):
        tool_call_json = generator.generate(prompt, history=history)

    # Pretty print the JSON for the user
    console.print(
        Panel(
            JSON(tool_call_json),
            title="✨ Geplanter Werkzeug-Aufruf",
            border_style="green",
            expand=False,
        )
    )

    if auto_execute or typer.confirm(
        "Soll dieser Werkzeug-Aufruf ausgeführt werden?", default=True
    ):
        with console.status("[cyan]Führe Werkzeug aus...[/cyan]"):
            result = execute_tool_call(tool_call_json)
        console.print(Panel(str(result), title="✅ Ergebnis", border_style="green"))
        return tool_call_json, result
    else:
        console.print("[red]Ausführung abgebrochen.[/red]")
        return tool_call_json, None


@app.command()
def run(
    prompt: str = typer.Argument(
        ...,
        help="Die auszuführende Aufgabe, z.B. 'Fasse die Datei report.docx zusammen'.",
    )
):
    """Führt eine einzelne, klar definierte Aufgabe aus und beendet sich dann."""
    generator = CodeGenerator()
    process_prompt(prompt, generator)


@app.command(name="interactive")
def interactive_chat():
    """
    Startet einen interaktiven Chat-Modus für einen fortlaufenden Dialog mit dem Bot.
    """
    welcome_text = Text(
        "Willkommen im interaktiven Modus von Jimmi Bot!\n\n"
        "Stellen Sie Fragen oder geben Sie Aufgaben ein.\n"
        "Geben Sie 'exit' ein, um den Chat zu beenden.",
        justify="center",
    )
    console.print(
        Panel(
            welcome_text,
            title="[bold blue]🤖 Jimmi Bot - Interaktiver Modus[/bold blue]",
            border_style="blue",
            width=80,
        )
    )
    generator = CodeGenerator()
    history = []

    while True:
        prompt = console.input("[bold blue]Du:[/bold blue] ")
        if prompt.lower() == "exit":
            break

        tool_call_json, result = process_prompt(prompt, generator, history)

        # Add user prompt and tool output to history for context
        history.append({"role": "user", "content": prompt})
        if result is not None:
            history.append({"role": "model", "content": result})
        
        # Simple context management: Keep the last 2 interactions (user + model)
        if len(history) > 4:
            history = history[-4:]


@app.command()
def voice():
    """
    Startet den sprachgesteuerten Modus, um mit dem Bot per Mikrofon zu sprechen.
    """
    welcome_text = Text(
        "Willkommen im Sprachmodus von Jimmi Bot!\n\n"
        "Sagen Sie etwas, um eine Aufgabe zu starten.\n"
        "Sagen Sie 'exit', um den Sprachmodus zu beenden.",
        justify="center",
    )
    console.print(
        Panel(
            welcome_text,
            title="[bold magenta]🎤 Jimmi Bot - Sprachmodus Aktiv[/bold magenta]",
            border_style="magenta",
            width=80,
        )
    )
    recognizer = sr.Recognizer()
    generator = CodeGenerator()

    while True:
        try:
            with sr.Microphone() as source:
                console.print("Höre zu...")
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.listen(source)

            prompt = recognizer.recognize_google(audio, language="de-DE")
            console.print(f"[bold blue]Du (gesprochen):[/bold blue] {prompt}")

            if "exit" in prompt.lower():
                break

            process_prompt(prompt, generator)

        except sr.UnknownValueError:
            console.print(
                "[yellow]Konnte die Sprache nicht verstehen. Bitte erneut versuchen.[/yellow]"
            )
        except sr.RequestError as e:
            console.print(
                f"[red]Fehler beim Abrufen der Ergebnisse vom Spracherkennungsdienst: {e}[/red]"
            )
        except Exception as e:
            console.print(f"[bold red]Ein Fehler ist aufgetreten: {e}[/bold red]")
            break


@app.command(name="list-tools")
def list_tools():
    """
    Zeigt eine Liste aller verfügbaren Werkzeuge und deren Beschreibungen an.
    """
    table = Table(
        title="[bold cyan]Verfügbare Werkzeuge[/bold cyan]",
        border_style="cyan",
        show_lines=True,
    )
    table.add_column("Werkzeug", style="bold green", no_wrap=True)
    table.add_column("Beschreibung", style="white")

    for name, func in sorted(TOOL_REGISTRY.items()):
        doc_string = (
            func.__doc__.strip() if func.__doc__ else "Keine Beschreibung verfügbar."
        )
        # Nur die erste Zeile des Docstrings als Beschreibung verwenden
        description = doc_string.split("\n")[0]
        table.add_row(name, description)

    console.print(table)


config_app = typer.Typer(help="Verwaltet die Konfiguration des Jimmi Bots.")
app.add_typer(config_app, name="config")


@config_app.command(name="show")
def config_show():
    """Zeigt die aktuelle Konfiguration an."""
    config_data = get_config()
    console.print(
        Panel(
            str(config_data),
            title="[bold blue]Aktuelle Konfiguration[/bold blue]",
            border_style="blue",
        )
    )


@config_app.command(name="set")
def config_set(
    key: str = typer.Argument(
        ..., help="Der Konfigurationsschlüssel, z.B. 'model' oder 'consent_required'."
    ),
    value: str = typer.Argument(
        ..., help="Der zu setzende Wert, z.B. 'gpt-4' oder 'False'."
    ),
):
    """
    Setzt einen Konfigurationswert.
    """
    set_config_value(key, value)
    console.print(
        f"[green]✅ Konfiguration aktualisiert: '{key}' wurde auf '{value}' gesetzt.[/green]"
    )


@config_app.command(name="set-gemini-key")
def config_set_gemini_key():
    """
    Setzt den Gemini API Key.
    """
    set_config_value("gemini_api_key", None)
    console.print(f"[green]✅ Gemini API Key wurde verschlüsselt gespeichert.[/green]")



if __name__ == "__main__":
    app()