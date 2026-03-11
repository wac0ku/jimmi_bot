"""Module for handling configuration."""

import json
import os
import sys
from pathlib import Path
import getpass

from cryptography.fernet import Fernet
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

# Define a consistent path for the config file
CONFIG_DIR = Path.home() / ".jimmi_bot"
LOG_DIR = CONFIG_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = CONFIG_DIR / "config.json"
KEY_FILE = CONFIG_DIR / "fernet.key"

# Configure Loguru
logger.remove() # Remove default handler
logger.add(sys.stdout, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>", level="INFO")
logger.add(LOG_DIR / "jimmi.log", rotation="10 MB", retention="10 days", level="DEBUG")

DEFAULT_CONFIG = {
    "model": "phi3:mini",
    "backup_model": "gemma2:2b",
    "consent_required": True,
    "gemini_model": "gemini-2.5-pro",
    "auto_execute_mode": False,
    "agent_mode": "supervised",
    "tts_enabled": False,
}

# Prompt history file
HISTORY_FILE = CONFIG_DIR / "prompt_history.txt"

def load_or_generate_key():
    """Loads the Fernet key or generates a new one."""
    if not KEY_FILE.exists():
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return key

def encrypt(data: str, key: bytes) -> str:
    """Encrypts data."""
    f = Fernet(key)
    return f.encrypt(data.encode()).decode()

def decrypt(encrypted_data: str, key: bytes) -> str:
    """Decrypts data."""
    f = Fernet(key)
    return f.decrypt(encrypted_data.encode()).decode()

def get_config() -> dict:
    """Loads the configuration. Creates it if it does not exist."""
    CONFIG_DIR.mkdir(exist_ok=True)
    if not CONFIG_FILE.exists():
        with open(CONFIG_FILE, "w") as f:
            json.dump(DEFAULT_CONFIG, f, indent=4)
        return DEFAULT_CONFIG

    with open(CONFIG_FILE, "r") as f:
        config = json.load(f)

    # Override API keys from environment variables if present
    if "GROQ_API_KEY" in os.environ:
        config["groq_api_key"] = os.environ["GROQ_API_KEY"]
    
    if "GEMINI_API_KEY" in os.environ:
        config["gemini_api_key"] = os.environ["GEMINI_API_KEY"]
    elif "gemini_api_key" in config and config["gemini_api_key"]:
        key = load_or_generate_key()
        try:
            config["gemini_api_key"] = decrypt(config["gemini_api_key"], key)
        except Exception:
            print("Failed to decrypt API key. Please set it again.")
            config["gemini_api_key"] = None


    return config


def set_config_value(key: str, value):
    """Sets a value in the configuration file."""
    config = get_config()
    if key == "gemini_api_key":
        api_key = getpass.getpass("Enter your Gemini API Key: ")
        encryption_key = load_or_generate_key()
        encrypted_key = encrypt(api_key, encryption_key)
        config[key] = encrypted_key
    else:
        config[key] = value

    # When saving, we need to re-encrypt the API key if it was decrypted
    if "gemini_api_key" in config and config["gemini_api_key"]:
        # Check if the key is already encrypted
        try:
            decrypt(config["gemini_api_key"], load_or_generate_key())
        except Exception:
            # if decryption fails, it means it is not encrypted
            encryption_key = load_or_generate_key()
            encrypted_key = encrypt(config["gemini_api_key"], encryption_key)
            config["gemini_api_key"] = encrypted_key


    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)