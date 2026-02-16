"""
Tests for the CLI module.
"""

from unittest.mock import patch, MagicMock
import json

import pytest
from typer.testing import CliRunner

from jimmi_bot.cli import app

runner = CliRunner()


@patch("jimmi_bot.cli.questionary")
@patch("jimmi_bot.cli.CodeGenerator")
def test_run_command(mock_codegenerator, mock_questionary):
    """Testet den 'run'-Befehl mit dem neuen Tool-Registry-Muster."""
    mock_instance = mock_codegenerator.return_value
    # The generator now returns a JSON tool call, not Python code
    mock_instance.generate.return_value = json.dumps({
        "tool_name": "say",
        "args": {"text": "Hello from test"}
    })
    # Auto-confirm the tool execution
    mock_questionary.confirm.return_value.ask.return_value = True

    result = runner.invoke(app, ["run", "sag hallo"])
    assert result.exit_code == 0


def test_config_command():
    """Testet den 'config set'-Befehl."""
    result = runner.invoke(app, ["config", "set", "model", "test_model"])
    assert result.exit_code == 0
    assert "Konfiguration aktualisiert" in result.stdout
    assert "'model' wurde auf 'test_model' gesetzt" in result.stdout


def test_version_command():
    """Testet den 'version'-Befehl."""
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "Version" in result.stdout


def test_list_tools_command():
    """Testet den 'list-tools'-Befehl."""
    result = runner.invoke(app, ["list-tools"])
    assert result.exit_code == 0
