import typer
from rich.console import Console
from rich.panel import Panel
import logging

from jimmi_bot.config import get_config
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.executor import execute_code
from jimmi_bot import tools

app = typer.Typer()
console = Console()

# Logging für DSGVO-Konformität
logging.basicConfig(filename='jimmi_bot_activity.log', level=logging.INFO, 
                    format='%(asctime)s - %(message)s')

def check_consent(prompt: str) -> bool:
    """Prüft, ob eine Dateiverarbeitung stattfindet und holt ggf. die Zustimmung ein."""
    config = get_config()
    if config.get("consent_mode") != "on":
        return True

    # Einfache Heuristik: Prüft auf Dateiendungen
    file_extensions = [".xlsx", ".docx", ".pdf", ".csv"]
    if any(ext in prompt for ext in file_extensions):
        console.print("[bold yellow]Warnung:[/bold yellow] Der Bot versucht, auf eine lokale Datei zuzugreifen.")
        consent = typer.confirm("Sind Sie damit einverstanden?")
        if consent:
            logging.info(f"User consented to file access for prompt: {prompt}")
            return True
        else:
            logging.warning(f"User denied file access for prompt: {prompt}")
            return False
    return True

@app.command()
def run(prompt: str):
    """Führt eine einzelne Aufgabe aus (Non-Interactive Mode)."""
    if not check_consent(prompt):
        console.print("[red]Vorgang abgebrochen.[/red]")
        return

    generator = CodeGenerator()
    console.print(f"[cyan]Generiere Code für: '{prompt}'...[/cyan]")
    generated_code = generator.generate(prompt)
    
    console.print(Panel(generated_code, title="Generierter Code", border_style="green"))
    if typer.confirm("Soll dieser Code ausgeführt werden?"):
        available_tools = {name: func for name, func in tools.__dict__.items() if callable(func)}
        execute_code(generated_code, available_tools)
    else:
        console.print("[red]Ausführung abgebrochen.[/red]")

@app.command()
def chat():
    """Startet den interaktiven Chat-Modus (REPL)."""
    console.print(Panel("[bold green]Jimmi Bot - Interaktiver Modus[/bold green]\nGeben Sie 'exit' ein, um den Chat zu beenden.", title="Willkommen"))
    generator = CodeGenerator()

    while True:
        prompt = console.input("[bold blue]Du:[/bold blue] ")
        if prompt.lower() == 'exit':
            break
        
        if not check_consent(prompt):
            console.print("[red]Vorgang abgebrochen.[/red]")
            continue

        console.print(f"[cyan]Generiere Code für: '{prompt}'...[/cyan]")
        generated_code = generator.generate(prompt)

        console.print(Panel(generated_code, title="Generierter Code", border_style="green"))
        if typer.confirm("Soll dieser Code ausgeführt werden?"):
            available_tools = {name: func for name, func in tools.__dict__.items() if callable(func)}
            execute_code(generated_code, available_tools)
        else:
            console.print("[red]Ausführung abgebrochen.[/red]")

if __name__ == "__main__":
    app()