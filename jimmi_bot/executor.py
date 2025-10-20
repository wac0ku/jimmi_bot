"""Module for executing code."""

from jimmi_bot.tools import TOOL_REGISTRY


def execute_code(code: str):
    """
    Führt den generierten Python-Code in einem Namespace aus, der nur
    die registrierten Tools und die print-Funktion enthält.
    """
    # Der Namespace ist absichtlich eingeschränkt, um die Sicherheit zu erhöhen.
    namespace = {"tools": TOOL_REGISTRY, "print": print}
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
            print(namespace["result"])

    except Exception as e:
        print(f"Fehler bei der Ausführung des Codes: {e}")
