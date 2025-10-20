"""Tests for the API integration module."""

import os
# Add the project root to the python path to allow imports
import sys
import tkinter as tk
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from jimmi_bot.api_integration import (configure_gemini,
                                       process_document_with_gemini)


class TestApiIntegration(unittest.TestCase):
    """Tests for the API integration."""

    def test_configure_gemini_missing_key(self):
        """Test that Gemini configuration fails if the API key is missing."""
        # Mock the environment variables
        with patch("os.environ") as mock_environ:
            mock_environ.get.side_effect = lambda key, default=None: {
                "TERM": "xterm"
            }.get(key, default)

            # Patch input() to avoid blocking the test
            with patch("builtins.input", return_value=""):
                self.assertFalse(configure_gemini())

    @patch("jimmi_bot.api_integration.genai")
    @patch("os.environ.get")
    def test_process_document_consent_denied(self, mock_env_get, mock_genai):
        """Test that processing is cancelled if the user denies consent."""
        root = tk.Tk()
        root.withdraw()
        mock_env_get.return_value = "fake_api_key"

        # Create a dummy file
        dummy_file = "test_consent.txt"
        with open(dummy_file, "w") as f:
            f.write("test")

        with patch("tkinter.messagebox.askyesno", return_value=False) as mock_askyesno:
            result = process_document_with_gemini(dummy_file, "summarize", root)
            mock_askyesno.assert_called_once()
            self.assertIn("User did not give consent", result)

        os.remove(dummy_file)
        root.destroy()

    @patch("jimmi_bot.api_integration.genai")
    @patch("os.environ.get")
    @patch("tkinter.messagebox.askyesno", return_value=True)
    def test_process_document_success(self, mock_askyesno, mock_env_get, mock_genai):
        """Test the successful processing of a document with user consent."""
        root = tk.Tk()
        root.withdraw()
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

        # --- Run the function ---
        result = process_document_with_gemini(dummy_file, "summarize", root)

        # --- Assertions ---
        mock_askyesno.assert_called_once()
        mock_genai.configure.assert_called_with(api_key="fake_api_key")
        mock_genai.upload_file.assert_called_once_with(path=dummy_file)
        mock_genai.GenerativeModel.assert_called_with(
            model_name="models/gemini-2.5-pro"
        )
        mock_model.generate_content.assert_called_once()
        mock_genai.delete_file.assert_called_once_with(mock_uploaded_file.name)
        self.assertEqual(result, "This is the summary.")

        # --- Cleanup ---
        os.remove(dummy_file)
        root.destroy()

    def test_process_document_file_not_found(self):
        """Test that an error is returned if the file does not exist."""
        root = tk.Tk()
        root.withdraw()
        result = process_document_with_gemini(
            "non_existent_file.txt", "summarize", root
        )
        self.assertIn("File not found", result)
        root.destroy()


if __name__ == "__main__":
    unittest.main()
