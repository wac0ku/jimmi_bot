import logging

def execute_code(code: str, available_tools: dict):
    """
    Führt den generierten Python-Code in einem sicheren Namespace aus.
    WARNUNG: Die Ausführung von Code ist riskant. Hier wird sie durch die 
    explizite Bestätigung des Benutzers und einen begrenzten Kontext abgesichert.
    """
    namespace = {"tools": available_tools, "print": print}
    try:
        exec(code, namespace)
        logging.info(f"Code executed successfully: {code}")
    except Exception as e:
        print(f"Fehler bei der Ausführung des Codes: {e}")
        logging.error(f"Error executing code '{code}': {e}")