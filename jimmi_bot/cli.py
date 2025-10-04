import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from jimmi_bot.generator import generate_code
from jimmi_bot.executor import execute_code

app = typer.Typer()
console = Console()

@app.command()
def run(prompt: str):
    """Runs a single task non-interactively."""
    console.print(f"[bold green]Running task:[/] {prompt}")
    generated_code = generate_code(prompt)
    
    console.print(Panel(generated_code, title="Generated Code", border_style="blue"))
    
    result = execute_code(generated_code)
    console.print(Panel(result, title="Result", border_style="green"))

@app.command()
def chat():
    """Starts an interactive chat session with Jimmi Bot."""
    console.print(Panel("Welcome to [bold]Jimmi Bot[/]! Type 'exit' to end the session.", title="Jimmi Bot", border_style="magenta"))
    
    while True:
        try:
            prompt = console.input("[bold cyan]You: [/]")
            if prompt.lower() == "exit":
                break
            
            with console.status("[bold yellow]Jimmi is thinking...[/]"):
                generated_code = generate_code(prompt)
            
            console.print(Panel(generated_code, title="Generated Code", border_style="blue"))
            
            result = execute_code(generated_code)
            console.print(Panel(result, title="Result", border_style="green"))

        except KeyboardInterrupt:
            break
        except Exception as e:
            console.print(f"[bold red]An error occurred: {e}[/]")

    console.print("[bold magenta]Goodbye![/]")

if __name__ == "__main__":
    app()
