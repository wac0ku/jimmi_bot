"""
Audio tools for Jimmi Bot.
"""

import pyttsx3
from jimmi_bot.config import get_config
from jimmi_bot.tools.registry import register_tool

_tts_engine = None

@register_tool
def say(text: str):
    """
    Spricht den gegebenen Text über die Lautsprecher aus.
    Nützlich für akustische Benachrichtigungen oder Zusammenfassungen.
    Initialisiert die Text-to-Speech-Engine bei der ersten Verwendung (Lazy Loading).
    Beachtet die Konfiguration 'tts_enabled'.
    """
    config = get_config()
    if not config.get("tts_enabled", False):
        return f"Sprachausgabe (deaktiviert): {text}"

    global _tts_engine
    if _tts_engine is None:
        _tts_engine = pyttsx3.init()
    
    _tts_engine.say(text)
    _tts_engine.runAndWait()
    return "Text wurde ausgesprochen."
