"""
Tests for the CLI module.
"""

from unittest.mock import patch, MagicMock
import json
import pytest
from jimmi_bot.prompt_evaluator import PromptComplexity
from typer.testing import CliRunner
from jimmi_bot.cli import app

runner = CliRunner()

@pytest.fixture
def mock_dependencies():
    with patch("jimmi_bot.cli.questionary") as mock_quest, \
         patch("jimmi_bot.cli.CodeGenerator") as mock_gen, \
         patch("jimmi_bot.cli.get_config") as mock_get_cfg, \
         patch("jimmi_bot.cli.set_config_value") as mock_set_cfg, \
         patch("jimmi_bot.cli.clear_terminal") as mock_clear, \
         patch("jimmi_bot.cli.print_banner") as mock_banner, \
         patch("jimmi_bot.cli.print_success") as mock_success, \
         patch("jimmi_bot.cli.print_info") as mock_info, \
         patch("jimmi_bot.cli.print_error") as mock_error, \
         patch("jimmi_bot.cli.console") as mock_console, \
         patch("jimmi_bot.cli.ThinkingProcess") as mock_thinking, \
         patch("jimmi_bot.cli.PromptEvaluator") as mock_evaluator, \
         patch("jimmi_bot.cli.format_tool_plan") as mock_format:
        
        # Setup default config
        mock_get_cfg.return_value = {"agent_mode": "supervised", "tts_enabled": False}
        
        # Setup mock evaluator
        mock_analysis = MagicMock()
        mock_analysis.entities = {}
        mock_analysis.complexity = PromptComplexity.SIMPLE
        mock_analysis.subtasks = []
        mock_analysis.summary = "Test-Zusammenfassung"
        mock_analysis.to_user_friendly.return_value = "📄 Test"
        mock_evaluator.return_value.evaluate.return_value = mock_analysis
        
        yield {
            "questionary": mock_quest,
            "generator": mock_gen,
            "get_config": mock_get_cfg,
            "set_config": mock_set_cfg,
            "console": mock_console,
            "thinking": mock_thinking,
            "evaluator": mock_evaluator,
            "print_success": mock_success,
        }

def test_run_command(mock_dependencies):
    """Testet den 'run'-Befehl mit dem neuen Tool-Registry-Muster."""
    mock_gen_instance = mock_dependencies["generator"].return_value
    mock_gen_instance.generate.return_value = json.dumps({
        "tool_name": "say",
        "args": {"text": "Hello from test"}
    })
    
    mock_dependencies["questionary"].confirm.return_value.ask.return_value = True

    with patch("jimmi_bot.cli.execute_tool_call", return_value="Tool ausgeführt") as mock_exec:
        result = runner.invoke(app, ["run", "sag hallo"])
        
        if result.exit_code != 0:
            print(f"Stdout: {result.stdout}")
            print(f"Exception: {result.exception}")
            import traceback
            if result.exc_info:
                traceback.print_tb(result.exc_info[2])
            
        assert result.exit_code == 0
        mock_gen_instance.generate.assert_called_once()
        mock_exec.assert_called_once()

def test_config_command(mock_dependencies):
    """Testet den 'config set'-Befehl."""
    result = runner.invoke(app, ["config", "set", "model", "test_model"])
    
    assert result.exit_code == 0
    mock_dependencies["set_config"].assert_called_with("model", "test_model")

def test_version_command(mock_dependencies):
    """Testet den 'version'-Befehl."""
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    calls = mock_dependencies["console"].print.call_args_list
    version_printed = False
    for call in calls:
        if call.args and "Version" in str(call.args[0]):
            version_printed = True
            break
    assert version_printed

def test_list_tools_command(mock_dependencies):
    """Testet den 'list-tools'-Befehl."""
    result = runner.invoke(app, ["list-tools"])
    assert result.exit_code == 0
    assert mock_dependencies["console"].print.called


# --- Tests for new modules ---

def test_prompt_evaluator_simple():
    """Testet den PromptEvaluator mit einer einfachen Anfrage."""
    from jimmi_bot.prompt_evaluator import PromptEvaluator, PromptIntent, PromptComplexity
    evaluator = PromptEvaluator()
    
    analysis = evaluator.evaluate("Welche Dateien sind im Workspace?")
    assert analysis.intent == PromptIntent.FILE_LIST
    assert analysis.complexity == PromptComplexity.SIMPLE
    assert "Dateien" in analysis.summary

def test_prompt_evaluator_complex():
    """Testet den PromptEvaluator mit einer komplexen Multi-Step-Anfrage."""
    from jimmi_bot.prompt_evaluator import PromptEvaluator, PromptIntent, PromptComplexity
    evaluator = PromptEvaluator()
    
    analysis = evaluator.evaluate("Suche nach Python News und dann erstelle eine Zusammenfassung")
    assert analysis.intent == PromptIntent.MULTI_STEP
    assert analysis.complexity == PromptComplexity.COMPLEX
    assert len(analysis.subtasks) >= 1

def test_prompt_evaluator_entities():
    """Testet Entity-Extraktion."""
    from jimmi_bot.prompt_evaluator import PromptEvaluator
    evaluator = PromptEvaluator()
    
    analysis = evaluator.evaluate("Lies die Datei report.txt")
    assert "filename" in analysis.entities
    assert "report.txt" in str(analysis.entities["filename"])

def test_thinking_process_phases():
    """Testet die ThinkingProcess Phasen."""
    from jimmi_bot.thinking import ThinkingProcess, ThinkingPhase
    tp = ThinkingProcess(use_rich=False)
    
    tp.start("Test prompt")
    tp.enter_phase(ThinkingPhase.VERSTEHEN)
    tp.complete_phase(ThinkingPhase.VERSTEHEN, "Verstanden")
    tp.enter_phase(ThinkingPhase.PLANEN)
    tp.complete_phase(ThinkingPhase.PLANEN, "Geplant")
    
    assert ThinkingPhase.VERSTEHEN in tp.phase_results
    assert ThinkingPhase.PLANEN in tp.phase_results

def test_format_tool_plan():
    """Testet format_tool_plan zeigt keinen rohen JSON."""
    from jimmi_bot.ui import format_tool_plan
    
    tool_json = json.dumps({"tool_name": "list_files_in_directory", "args": {"path": "."}})
    panel = format_tool_plan(tool_json)
    assert panel is not None
    # Panel title should be the friendly name, not raw JSON
    assert "Geplante Aktion" in str(panel.title)
