from typer.testing import CliRunner
from jimmi_bot.cli import app

runner = CliRunner()

def test_app_run():
    """Tests if the app runs without crashing. A basic smoke test."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage: main" in result.stdout
    assert "chat" in result.stdout
    assert "run" in result.stdout
