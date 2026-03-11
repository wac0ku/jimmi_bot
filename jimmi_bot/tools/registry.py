"""
Registry module for managing available tools.
"""

from loguru import logger

# --- Tool Registry ---
TOOL_REGISTRY = {}


def register_tool(func):
    """Ein Dekorator, um eine Funktion als Werkzeug zu registrieren."""
    logger.debug(f"Registriere Werkzeug: {func.__name__}")
    TOOL_REGISTRY[func.__name__] = func
    return func
