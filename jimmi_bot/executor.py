"""Module for safely executing tool calls.

Unterstützt Einzel- und Multi-Step Ausführungen mit Fortschritts-Callbacks.
"""

import json
from typing import Callable, Optional

from loguru import logger
from jimmi_bot.tools import TOOL_REGISTRY


def execute_tool_call(tool_call_json: str, progress_callback: Optional[Callable] = None) -> str:
    """Parst und führt einen einzelnen Tool-Aufruf sicher aus.
    
    Args:
        tool_call_json: JSON-String mit tool_name und args
        progress_callback: Optionale Callback-Funktion für Fortschritts-Updates
        
    Returns:
        Ergebnis als String
    """
    try:
        # 1. Parse JSON
        try:
            tool_call = json.loads(tool_call_json)
        except json.JSONDecodeError:
            logger.error(f"Ungültiges JSON: {tool_call_json[:100]}")
            return f"Fehler: Ungültiges JSON vom Modell erhalten."

        # 2. Extract tool name and arguments
        tool_name = tool_call.get("tool_name")
        args = tool_call.get("args", {})

        if not tool_name:
            return "Fehler: Das Modell hat keinen Werkzeugnamen angegeben."

        # Handle error from generator
        if tool_name == "error":
            return args.get("message", "Ein unbekannter Fehler ist aufgetreten.")

        # 3. Look up tool in registry
        if tool_name not in TOOL_REGISTRY:
            logger.warning(f"Unbekanntes Werkzeug angefragt: {tool_name}")
            return f"Fehler: Das Werkzeug '{tool_name}' existiert nicht."

        tool_function = TOOL_REGISTRY[tool_name]
        
        if progress_callback:
            progress_callback(f"Führe '{tool_name}' aus...")

        # 4. Execute tool safely
        logger.info(f"Führe Tool aus: {tool_name} mit args: {list(args.keys())}")
        result = tool_function(**args)
        logger.debug(f"Tool-Ergebnis: {str(result)[:200]}")
        
        return str(result)

    except TypeError as e:
        logger.exception(f"Falsche Argumente für Tool: {e}")
        return f"Fehler: Falsche Parameter für das Werkzeug – {e}"
    except Exception as e:
        logger.exception(f"Unerwarteter Fehler bei Tool-Ausführung: {e}")
        return f"Ein unerwarteter Fehler ist aufgetreten: {e}"


def execute_task_plan(
    tool_calls: list,
    progress_callback: Optional[Callable] = None,
    step_callback: Optional[Callable] = None,
) -> list:
    """Führt eine Liste von Tool-Aufrufen sequentiell aus.
    
    Args:
        tool_calls: Liste von JSON-Strings (Tool-Aufrufe)
        progress_callback: Callback für Fortschrittsmeldungen
        step_callback: Callback für jeden abgeschlossenen Schritt (step_num, total, result)
        
    Returns:
        Liste der Ergebnisse
    """
    results = []
    total = len(tool_calls)
    
    logger.info(f"Starte Multi-Step Ausführung: {total} Schritte")
    
    for i, tool_call_json in enumerate(tool_calls):
        step_num = i + 1
        
        if progress_callback:
            progress_callback(f"Schritt {step_num}/{total}")
        
        result = execute_tool_call(tool_call_json, progress_callback=progress_callback)
        results.append(result)
        
        if step_callback:
            step_callback(step_num, total, result)
        
        logger.info(f"Schritt {step_num}/{total} abgeschlossen")
    
    logger.info(f"Multi-Step Ausführung abgeschlossen: {total} Schritte, {len(results)} Ergebnisse")
    return results
