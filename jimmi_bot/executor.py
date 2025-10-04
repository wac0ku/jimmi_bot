import sys
import io
from contextlib import redirect_stdout
from rich.console import Console

from jimmi_bot.config import get_config
from jimmi_bot.tools import AVAILABLE_TOOLS

console = Console()

def execute_code(code: str) -> str:
    """Executes a string of Python code and returns the output."""
    config = get_config()
    consent_mode = config.get("consent_mode", "on")

    # GDPR Consent Check
    # A simple check to see if the code tries to access files.
    # This is not foolproof and can be improved with more sophisticated static analysis.
    file_access_keywords = ["open(", ".xlsx", ".docx", ".pdf"]
    if consent_mode == "on" and any(keyword in code for keyword in file_access_keywords):
        console.print("[bold yellow]WARNING:[/] This script may access local files.")
        consent = console.input("Do you want to proceed? (y/n): ")
        if consent.lower() != 'y':
            return "Execution cancelled by user."

    # Prepare the execution environment
    # This injects the available tools into the global scope of the executed code.
    execution_globals = {
        "__builtins__": __builtins__,
        **AVAILABLE_TOOLS
    }

    # Execute the code
    output = io.StringIO()
    try:
        with redirect_stdout(output):
            exec(code, execution_globals)
        result = output.getvalue()
        return result if result else "Script executed successfully with no output."
    except Exception as e:
        return f"Error during execution: {e}"
