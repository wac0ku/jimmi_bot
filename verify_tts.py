
import os
import sys
from unittest.mock import MagicMock, patch

# Mock compiled modules that might not be present or complicate testing
sys.modules['pyttsx3'] = MagicMock()
sys.modules['ics'] = MagicMock()
sys.modules['matplotlib'] = MagicMock()
sys.modules['matplotlib.pyplot'] = MagicMock()
sys.modules['pyperclip'] = MagicMock()
sys.modules['psutil'] = MagicMock()
sys.modules['googlesearch'] = MagicMock()
sys.modules['PyPDF2'] = MagicMock()
sys.modules['docx'] = MagicMock()
sys.modules['pandas'] = MagicMock()

# Mock config
mock_config = {"tts_enabled": False}

def mock_get_config():
    return mock_config

with patch('jimmi_bot.config.get_config', side_effect=mock_get_config):
    from jimmi_bot.tools import say

def test_tts_disabled():
    print("Testing TTS Disabled...")
    mock_config["tts_enabled"] = False
    result = say("Hello")
    if "Sprachausgabe (deaktiviert)" in result:
        print("PASS: TTS is disabled as expected.")
    else:
        print(f"FAIL: TTS should be disabled. Result: {result}")

def test_tts_enabled():
    print("\nTesting TTS Enabled...")
    mock_config["tts_enabled"] = True
    result = say("Hello")
    if result == "Text wurde ausgesprochen.":
        print("PASS: TTS is enabled as expected.")
    else:
        print(f"FAIL: TTS should be enabled. Result: {result}")

if __name__ == "__main__":
    test_tts_disabled()
    test_tts_enabled()
