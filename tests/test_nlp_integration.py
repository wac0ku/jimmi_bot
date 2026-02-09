import sys
import os
import unittest
from unittest.mock import MagicMock, patch
import json

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from jimmi_bot.generator import CodeGenerator
from jimmi_bot.cli import process_prompt
from jimmi_bot.tools import execute_terminal_command

class TestNLPIntegration(unittest.TestCase):
    @patch('jimmi_bot.cli.questionary.confirm')
    @patch('jimmi_bot.cli.console') # Mock console to avoid cluttering output
    def test_end_to_end_command(self, mock_console, mock_confirm):
        """Test the full flow from prompt to execution, mocking the UI interactions."""
        
        # Mock user confirmation to always be True
        mock_confirm.return_value.ask.return_value = True
        
        generator = CodeGenerator()
        
        # We need to mock the generator.generate method if we don't want to actually call Google Gemini
        # OR we can assume the API key is set and we want to test the REAL API call?
        # The user has "gemini-cli-prompts.txt" suggesting they use Gemini.
        # But for deterministic testing, I should probably mock the LLM response first.
        # However, the user asked to "implement the plan" which implies making it work.
        # Let's try to Mock the LLM response to ensure the PIPELINE works.
        # If I want to test if Gemini *understands* it, I should do one real call or rely on the prompt engineering.
        
        # Let's first test with a mocked LLM response to ensure our tool integration is correct.
        
        expected_tool_call = json.dumps({
            "tool_name": "execute_terminal_command",
            "args": {
                "command": "echo 'Hello Integration'"
            }
        })
        
        with patch.object(generator, 'generate', return_value=expected_tool_call):
            # The prompt doesn't matter since we mock the generator
            tool_call, result = process_prompt("Run a command", generator)
            
            # Check if the tool was correctly parsed and executed
            self.assertIsNotNone(result)
            self.assertIn("Hello Integration", str(result))
            print("\nIntegration test passed: Tool execution confirmed.")

if __name__ == '__main__':
    unittest.main()
