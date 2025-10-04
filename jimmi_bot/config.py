import json
from pathlib import Path

CONFIG_FILE = Path("config.json")

def get_config() -> dict:
    """Loads and returns the configuration from config.json."""
    if not CONFIG_FILE.exists():
        # Create a default config if it doesn't exist
        default_config = {"consent_mode": "on", "llm_model": "phi3:mini"}
        with open(CONFIG_FILE, "w") as f:
            json.dump(default_config, f, indent=4)
        return default_config
    
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)
