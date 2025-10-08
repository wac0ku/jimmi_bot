import json
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Define a consistent path for the config file
CONFIG_DIR = Path.home() / ".jimmi_bot"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "model": "phi3:mini",
    "backup_model": "gemma2:2b",
    "consent_required": True,
    "gemini_model": "gemini-2.5-pro",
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
        config = json.load(f)

    # Override gemini_api_key from environment variable if present
    if "GEMINI_API_KEY" in os.environ:
        config["gemini_api_key"] = os.environ["GEMINI_API_KEY"]
    elif "gemini_api_key" not in config: # Ensure it's present even if None
        config["gemini_api_key"] = None
    
    return config

def set_config_value(key: str, value):
    """Setzt einen Wert in der Konfigurationsdatei."""
    if key == "gemini_api_key":
        print("Warnung: Der 'gemini_api_key' sollte aus Sicherheitsgründen in einer .env-Datei als GEMINI_API_KEY='YOUR_API_KEY' gesetzt werden, nicht über die Konfigurationsdatei.")
        return

    config = get_config()
    config[key] = value
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)
