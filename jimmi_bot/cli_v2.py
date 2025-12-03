import sys
import os
from rich.console import Console
import questionary

# Add the project root to the Python path to allow imports from the jimmi_bot package
# This is important when running the script directly.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from jimmi_bot.generator import CodeGenerator
    # We import from the original cli module to reuse its core logic and UI elements
    from jimmi_bot.cli import process_prompt, print_info, print_banner, clear_terminal
except ImportError as e:
    print(f"Fehler beim Importieren von Projekt-Modulen: {e}")
    print("Stellen Sie sicher, dass Sie das Skript aus dem Hauptverzeichnis des Projekts ausführen,")
    print("oder dass das 'jimmi_bot'-Paket korrekt installiert ist ('pip install -e .').")
    sys.exit(1)


def interactive_assistant_v2():
    """
    A new interactive assistant that uses the project's core logic.
    """
    console = Console()
    clear_terminal()
    print_banner()
    print_info(
        "Willkommen beim interaktiven Assistenten v2!\n"
        "Beschreiben Sie Ihre Aufgabe und ich versuche, sie zu lösen.\n"
        "Geben Sie 'exit' ein oder drücken Sie STRG+C, um den Assistenten zu beenden.",
        "🤖 Jimmi Bot - Interaktiver Assistent"
    )

    generator = CodeGenerator()
    history = []

    while True:
        try:
            # Use questionary for a robust and clean input prompt
            prompt = questionary.text("Ihre Aufgabe:", qmark="➡️").ask()

            if prompt is None or prompt.lower() == "exit":
                print_info("Assistent wird beendet.", "Auf Wiedersehen!")
                break
            
            if not prompt.strip():
                continue

            # Reuse the core processing logic from the original cli.py
            tool_call_json, result = process_prompt(prompt, generator, history)

            # Manage history similar to the original interactive mode
            history.append({"role": "user", "content": prompt})
            if result is not None:
                history.append({"role": "model", "content": str(result)})
            
            # Keep history short
            if len(history) > 4:
                history = history[-4:]

        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            console.print() # Move to the next line after the prompt
            print_info("Assistent wird beendet.", "Auf Wiedersehen!")
            break
        except Exception as e:
            console.print(f"[bold red]Ein unerwarteter Fehler ist aufgetreten:[/bold red]\n{e}")
            # For debugging, you could uncomment the following lines:
            # import traceback
            # console.print(traceback.format_exc())


if __name__ == "__main__":
    interactive_assistant_v2()