import pytest
from typer.testing import CliRunner
from jimmi_bot.cli import app

runner = CliRunner()

# Hinweis: Diese Tests sind rudimentär und prüfen nur, ob die Befehle ohne Fehler durchlaufen.
# Echte Tests würden Mocks für Ollama, Dateisysteme und Voice-APIs benötigen.

def test_run_command():
    """Testet den 'run'-Befehl."""
    result = runner.invoke(app, ["run", "erstelle eine datei namens test.txt"], input="y\n")
    assert result.exit_code == 0
    assert "Generierter Code" in result.stdout

def test_config_command():
    """Testet den 'config'-Befehl."""
    result = runner.invoke(app, ["config", "model", "test_model"])
    assert result.exit_code == 0
    assert "Konfiguration aktualisiert" in result.stdout
    assert "'model' wurde auf 'test_model' gesetzt" in result.stdout

# Fügen Sie hier 6 weitere Tests für verschiedene Prompts hinzu
# z.B. für Excel, Word, PDF-Extraktion etc.