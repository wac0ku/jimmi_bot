import json
from pathlib import Path

# Define a consistent path for the config file
CONFIG_DIR = Path.home() / ".jimmi_bot"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "model": "phi3:mini",
    "backup_model": "gemma2:2b",
    "consent_required": True,
    "gemini_api_key": None,
    "gemini_model": "gemini-pro",
    "auto_execute_mode": False
}

def get_config() -> dict:
    """Lädt die Konfiguration. Erstellt sie, wenn sie nicht existiert."""
    CONFIG_DIR.mkdir(exist_ok=True)
    if not CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'w') as f:
            json.dump(DEFAULT_CONFIG, f, indent=4)
        return DEFAULT_CONFIG
    
    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)

def set_config_value(key: str, value):
    """Setzt einen Wert in der Konfigurationsdatei."""
    config = get_config()
    config[key] = value
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)
