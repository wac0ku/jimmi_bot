"""Tests for the NLP integration pipeline."""

import sys
import os
import unittest
from unittest.mock import MagicMock, patch
import json

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from jimmi_bot.generator import CodeGenerator
from jimmi_bot.cli import process_prompt


class TestNLPIntegration(unittest.TestCase):
    @patch('jimmi_bot.cli.questionary')
    @patch('jimmi_bot.cli.console')
    def test_end_to_end_command(self, mock_console, mock_questionary):
        """Test the full flow from prompt to execution, mocking the UI interactions."""
        
        # Mock user confirmation to always be True
        mock_questionary.confirm.return_value.ask.return_value = True
        
        generator = CodeGenerator()
        
        expected_tool_call = json.dumps({
            "tool_name": "execute_terminal_command",
            "args": {
                "command": "echo Hello Integration"
            }
        })
        
        with patch.object(generator, 'generate', return_value=expected_tool_call):
            tool_call, result = process_prompt("Run a command", generator)
            
            self.assertIsNotNone(result)
            self.assertIn("Hello Integration", str(result))
            print("\nIntegration test passed: Tool execution confirmed.")


if __name__ == '__main__':
    unittest.main()
