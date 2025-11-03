"""Module for executing code."""

import io
import contextlib
from jimmi_bot.tools import TOOL_REGISTRY


def execute_code(code: str) -> str:
    """
    Führt den generierten Python-Code in einem Namespace aus, der nur
    die registrierten Tools und die print-Funktion enthält, und fängt die Ausgabe ab.
    """
    output_buffer = io.StringIO()
    namespace = {"tools": TOOL_REGISTRY}

    def custom_print(*args, **kwargs):
        """Leitet print-Ausgaben in den Buffer um."""
        print(*args, file=output_buffer, **kwargs)

    namespace['print'] = custom_print

    try:
        # Wir wrappen den Code in eine Funktion, um `return` handhaben zu können
        # und führen ihn dann aus. Das Ergebnis wird, falls vorhanden, ausgegeben.
        exec(
            f"def temp_func():\n"
            + "\n".join([f"    {line}" for line in code.split("\n")])
            + "\nresult = temp_func()",
            namespace,
        )
        if namespace.get("result") is not None:
            custom_print(namespace["result"])

    except Exception as e:
        custom_print(f"Fehler bei der Ausführung des Codes: {e}")
    
    return output_buffer.getvalue()
