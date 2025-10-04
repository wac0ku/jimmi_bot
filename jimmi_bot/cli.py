import typer
from rich.console import Console
from rich.panel import Panel
import speech_recognition as sr

from jimmi_bot.config import get_config, set_config_value
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.executor import execute_code
from jimmi_bot.tools import TOOL_REGISTRY

app = typer.Typer(help="Jimmi Bot: Ihr lokaler KI-Assistent für Office-Aufgaben.")
console = Console()

def consent_check(prompt: str) -> bool:
    config = get_config()
    if not config.get("consent_required", True):
        return True

    file_extensions = [".xlsx", ".docx", ".pdf", ".csv", ".json", ".ics"]
    if any(ext in prompt.lower() for ext in file_extensions):
        console.print("[bold yellow]Warnung:[/bold yellow] Der Bot könnte auf eine lokale Datei zugreifen.")
        if typer.confirm("Sind Sie mit der Verarbeitung einverstanden?", default=True):
            return True
        return False
    return True

def process_prompt(prompt: str, generator: CodeGenerator, history: list = None):
    if not consent_check(prompt):
        console.print("[red]Vorgang abgebrochen.[/red]")
        return

    with console.status("[cyan]Generiere Code...[/cyan]"):
        generated_code = generator.generate(prompt, history=history)
    
    console.print(Panel(generated_code, title="Generierter Code", border_style="green", expand=False))
    
    if typer.confirm("Soll dieser Code ausgeführt werden?", default=True):
        execute_code(generated_code)
    else:
        console.print("[red]Ausführung abgebrochen.[/red]")

@app.command()
def run(prompt: str = typer.Argument(..., help="Die auszuführende Aufgabe.")):
    """Führt eine einzelne Aufgabe aus."""
    generator = CodeGenerator()
    process_prompt(prompt, generator)

@app.command(name="interactive")
def interactive_chat():
    """Startet den interaktiven Chat-Modus."""
    console.print(Panel("[bold green]Jimmi Bot - Interaktiver Modus[/bold green]\nFragen Sie etwas oder geben Sie 'exit' ein.", title="Willkommen"))
    generator = CodeGenerator()
    history = []

    while True:
        prompt = console.input("[bold blue]Du:[/bold blue] ")
        if prompt.lower() == 'exit':
            break
        process_prompt(prompt, generator, history)
        # Simples Kontext-Management
        history.append({"role": "user", "content": prompt})
        # Wir fügen hier keine Assistant-Antwort hinzu, da diese nur Code ist
        if len(history) > 4: # Behält die letzten 2 Interaktionen
            history = history[-4:]

@app.command()
def voice():
    """Startet den sprachgesteuerten Modus."""
    recognizer = sr.Recognizer()
    generator = CodeGenerator()
    console.print(Panel("[bold magenta]Sprachmodus Aktiv[/bold magenta]\nSagen Sie etwas. Sagen Sie 'exit', um zu beenden.", title="Voice"))

    while True:
        try:
            with sr.Microphone() as source:
                console.print("Höre zu...")
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.listen(source)
            
            prompt = recognizer.recognize_google(audio, language="de-DE")
            console.print(f"[bold blue]Du (gesprochen):[/bold blue] {prompt}")
            
            if prompt.lower() == 'exit':
                break
            
            process_prompt(prompt, generator)

        except sr.UnknownValueError:
            console.print("[yellow]Konnte die Sprache nicht verstehen.[/yellow]")
        except sr.RequestError as e:
            console.print(f"[red]Fehler beim Abrufen der Ergebnisse vom Spracherkennungsdienst: {e}[/red]")
        except Exception as e:
            console.print(f"[bold red]Ein Fehler ist aufgetreten: {e}[/bold red]")
            break

@app.command()
def config(key: str = typer.Argument(..., help="Der Schlüssel, z.B. 'model'"), 
           value: str = typer.Argument(..., help="Der zu setzende Wert.")):
    """Konfiguriert den Bot (z.B. 'model')."""
    set_config_value(key, value)
    console.print(f"[green]Konfiguration aktualisiert: '{key}' wurde auf '{value}' gesetzt.[/green]")

if __name__ == "__main__":
    app()
