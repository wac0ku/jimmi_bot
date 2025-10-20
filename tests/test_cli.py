"""
Tests for the CLI module.

"""

from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from jimmi_bot.cli import app

runner = CliRunner()

# Hinweis: Diese Tests sind rudimentär und prüfen nur, ob die Befehle ohne Fehler durchlaufen.
# Echte Tests würden Mocks für Ollama, Dateisysteme und Voice-APIs benötigen.


@patch("jimmi_bot.cli.CodeGenerator")
def test_run_command(mock_codegenerator):
    """Testet den 'run'-Befehl."""
    # Configure the mock to return a simple, valid Python code string
    mock_instance = mock_codegenerator.return_value
    mock_instance.generate.return_value = "print('Hello from mock')"

    result = runner.invoke(
        app, ["run", "erstelle eine datei namens test.txt"], input="y\n"
    )
    assert result.exit_code == 0
    assert "Generierter Code" in result.stdout
    assert "Hello from mock" in result.stdout


def test_config_command():
    """Testet den 'config set'-Befehl."""
    result = runner.invoke(app, ["config", "set", "model", "test_model"])
    assert result.exit_code == 0
    assert "Konfiguration aktualisiert" in result.stdout
    assert "'model' wurde auf 'test_model' gesetzt" in result.stdout


# Fügen Sie hier 6 weitere Tests für verschiedene Prompts hinzu
# z.B. für Excel, Word, PDF-Extraktion etc.
