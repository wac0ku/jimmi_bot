import json
from pathlib import Path

CONFIG_PATH = Path.home() / '.jimmi_bot' / 'config.json'

def get_config() -> dict:
    """Lädt die Konfiguration aus der JSON-Datei."""
    if not CONFIG_PATH.exists():
        return {"consent_mode": "on", "ollama_model": "phi3:mini"}
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)