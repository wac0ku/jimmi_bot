"""Tests for the API integration module."""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from jimmi_bot.api_integration import (configure_gemini,
                                       process_document_with_gemini)


class TestApiIntegration(unittest.TestCase):
    """Tests for the API integration."""

    def test_configure_gemini_missing_key(self):
        """Test that Gemini configuration fails if the API key is missing."""
        with patch("os.environ") as mock_environ:
            mock_environ.get.side_effect = lambda key, default=None: {
                "TERM": "xterm"
            }.get(key, default)

            # Patch input() via getpass/questionary if used, though here it's get_gemini_api_key using getpass
            with patch("getpass.getpass", return_value=""):
                self.assertFalse(configure_gemini())

    @patch("jimmi_bot.api_integration.genai")
    @patch("os.environ.get")
    def test_process_document_consent_denied(self, mock_env_get, mock_genai):
        """Test that processing is cancelled if the user denies consent."""
        mock_env_get.return_value = "fake_api_key"

        # Create a dummy file
        dummy_file = "test_consent.txt"
        with open(dummy_file, "w") as f:
            f.write("test")

        # Patch questionary.confirm().ask()
        with patch("jimmi_bot.api_integration.questionary.confirm") as mock_confirm:
            mock_confirm.return_value.ask.return_value = False
            
            result = process_document_with_gemini(dummy_file, "summarize")
            
            mock_confirm.assert_called_once()
            self.assertIn("User did not give consent", result)

        if os.path.exists(dummy_file):
            os.remove(dummy_file)

    @patch("jimmi_bot.api_integration.genai")
    @patch("os.environ.get")
    def test_process_document_success(self, mock_env_get, mock_genai):
        """Test the successful processing of a document with user consent."""
        # --- Mock API Key ---
        mock_env_get.return_value = "fake_api_key"

        # --- Mock Gemini API responses ---
        mock_uploaded_file = MagicMock()
        mock_uploaded_file.display_name = "test_success.txt"
        mock_uploaded_file.name = "files/test_success_123"
        mock_genai.upload_file.return_value = mock_uploaded_file

        mock_model = MagicMock()
        mock_model.generate_content.return_value.text = "This is the summary."
        mock_genai.GenerativeModel.return_value = mock_model

        # --- Create a dummy file ---
        dummy_file = "test_success.txt"
        with open(dummy_file, "w") as f:
            f.write("This is a test document.")

        # --- Run the function with mocked consent ---
        with patch("jimmi_bot.api_integration.questionary.confirm") as mock_confirm:
            mock_confirm.return_value.ask.return_value = True
            
            result = process_document_with_gemini(dummy_file, "summarize")

            # --- Assertions ---
            mock_confirm.assert_called_once()
            mock_genai.configure.assert_called_with(api_key="fake_api_key")
            mock_genai.upload_file.assert_called_once_with(path=dummy_file)
            mock_genai.GenerativeModel.assert_called_with(
                model_name="models/gemini-2.5-pro"
            )
            mock_model.generate_content.assert_called_once()
            mock_genai.delete_file.assert_called_once_with(mock_uploaded_file.name)
            self.assertEqual(result, "This is the summary.")

        # --- Cleanup ---
        if os.path.exists(dummy_file):
            os.remove(dummy_file)

    def test_process_document_file_not_found(self):
        """Test that an error is returned if the file does not exist."""
        result = process_document_with_gemini(
            "non_existent_file.txt", "summarize"
        )
        self.assertIn("File not found", result)


if __name__ == "__main__":
    unittest.main()
