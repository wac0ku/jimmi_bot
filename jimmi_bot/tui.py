"""Modernes TUI-Modul für den Jimmi Bot.

Verwendet Textual für eine moderne, grafische Terminal-Oberfläche
mit cleaner Ästhetik und deutschsprachiger Benutzerführung.
Integriert ThinkingProcess für sichtbaren Denkprozess.
"""

import json
from textual import work
from loguru import logger
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal
from textual.widgets import Header, Footer, Input, Static, Label, RichLog
from textual.binding import Binding
from rich.text import Text
from rich.panel import Panel
from rich.table import Table

from jimmi_bot.config import get_config, set_config_value
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.executor import execute_tool_call, execute_task_plan
from jimmi_bot.ui import format_tool_plan, TOOL_LABELS, TOOL_VERSION
from jimmi_bot.thinking import ThinkingProcessTUI, ThinkingPhase
from jimmi_bot.prompt_evaluator import PromptEvaluator, PromptComplexity

# Banner – EXAKT BEIBEHALTEN
BANNER = """
[bold #7aa2f7]
        ██╗██╗███╗   ███╗███╗   ███╗██╗    ██████╗  ██████╗ ████████╗
        ██║██║████╗ ████║████╗ ████║██║    ██╔══██╗██╔═══██╗╚══██╔══╝
        ██║██║██╔████╔██║██╔████╔██║██║    ██████╔╝██║   ██║   ██║   
   ██   ██║██║██║╚██╔╝██║██║╚██╔╝██║██║    ██╔══██╗██║   ██║   ██║   
   ╚█████╔╝██║██║ ╚═╝ ██║██║ ╚═╝ ██║██║    ██████╔╝╚██████╔╝   ██║   
    ╚════╝ ╚═╝╚═╝     ╚═╝╚═╝     ╚═╝╚═╝    ╚═════╝  ╚═════╝    ╚═╝   
[/bold #7aa2f7]
[dim #9ece6a]   🚀 Ihr produktiver KI-Assistent für das Büro 🚀[/dim #9ece6a]
"""


class JimmiBotTUI(App):
    """Moderne TUI-App mit cleaner Ästhetik und integriertem Thinking Process."""
    
    CSS = """
    Screen {
        background: #1a1b26;
        color: #c0caf5;
    }

    #sidebar {
        width: 28;
        height: 100%;
        background: #16161e;
        color: #c0caf5;
        border-right: round #3b4261;
        padding: 1;
    }
    
    #sidebar-header {
        text-align: center;
        text-style: bold;
        color: #7aa2f7;
        border-bottom: round #3b4261;
        padding-bottom: 1;
        margin-bottom: 1;
    }

    .sidebar-section {
        color: #a9b1d6;
        margin-bottom: 1;
    }

    .sidebar-label {
        color: #565f89;
        text-style: bold;
        margin-top: 1;
    }

    #agent-status {
        color: #9ece6a;
        text-style: bold;
        margin-top: 1;
        padding: 0 1;
    }

    #main_content {
        width: 1fr;
        height: 100%;
        padding: 1;
        background: #1a1b26;
    }
    
    #banner_container {
        height: auto;
        border-bottom: round #3b4261;
        margin-bottom: 1;
        color: #7aa2f7;
        text-align: center;
    }
    
    #chat_log {
        height: 1fr;
        border: round #3b4261;
        background: #1a1b26;
        padding: 1;
        scrollbar-gutter: stable;
        scrollbar-background: #1a1b26;
        scrollbar-color: #3b4261;
        scrollbar-color-hover: #7aa2f7;
    }
    
    #input_area {
        dock: bottom;
        margin-top: 1;
        border: round #7aa2f7;
        background: #16161e;
        color: #c0caf5;
    }
    
    #input_area:focus {
        border: round #bb9af7;
    }
    
    Footer {
        background: #16161e;
        color: #565f89;
    }
    
    Header {
        background: #16161e;
        color: #7aa2f7;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "Beenden"),
        Binding("ctrl+l", "clear_chat", "Chat leeren"),
        Binding("ctrl+a", "toggle_agent_mode", "Agent-Modus"),
        Binding("f1", "show_help", "Hilfe"),
    ]
    
    def __init__(self):
        super().__init__()
        self.generator = None
        self.history = []
        self.input_history = []
        self.history_index = -1
        self.evaluator = PromptEvaluator()
        config = get_config()
        self.agent_mode = config.get("agent_mode", "supervised") == "autonomous"

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header(show_clock=True)
        
        with Horizontal():
            with Container(id="sidebar"):
                yield Label(f"Jimmi Bot v{TOOL_VERSION}", id="sidebar-header")
                yield Static("[bold #565f89]WERKZEUGE[/bold #565f89]", classes="sidebar-label")
                yield Static(
                    "• Dateien verwalten\n"
                    "• Excel & Word\n"
                    "• Websuche\n"
                    "• Terminal-Befehle\n"
                    "• Kalender & E-Mail\n"
                    "• Sprachausgabe",
                    classes="sidebar-section"
                )
                yield Static("[bold #565f89]SHORTCUTS[/bold #565f89]", classes="sidebar-label")
                yield Static(
                    "• Strg+A  Agent-Modus\n"
                    "• Strg+L  Chat leeren\n"
                    "• F1      Hilfe\n"
                    "• ?       Schnellhilfe",
                    classes="sidebar-section"
                )
                yield Static("[bold #565f89]STATUS[/bold #565f89]", classes="sidebar-label")
                yield Static("• Verbunden ✓", classes="sidebar-section")
                yield Label("🛡️ Überwacht", id="agent-status")

            with Container(id="main_content"):
                with Container(id="banner_container"):
                    yield Static(BANNER, id="banner")
                
                yield RichLog(id="chat_log", highlight=True, markup=True)
                yield Input(placeholder="Beschreiben Sie Ihre Aufgabe... (? für Hilfe)", id="input_area")
            
        yield Footer()

    def on_mount(self) -> None:
        """Event handler called when widget is added to the app."""
        self.title = "Jimmi Bot – KI-Assistent"
        self.query_one(Input).focus()
        logger.info("TUI gemountet. Initialisiere Generator...")
        self.init_generator()
        self._update_agent_display()
        
        welcome_text = (
            "[bold #7aa2f7]Bereit.[/bold #7aa2f7]\n\n"
            "Beschreiben Sie eine Aufgabe und ich helfe Ihnen dabei.\n"
            "Nutzen Sie [bold]Strg+A[/bold] um den Agent-Modus umzuschalten.\n"
            "Drücken Sie [bold]F1[/bold] für Hilfe.\n"
            "Geben Sie [bold]'exit'[/bold] ein, um zu beenden."
        )
        self.query_one("#chat_log").write(Panel(
            welcome_text,
            title="[bold #7aa2f7]Willkommen[/bold #7aa2f7]",
            border_style="#3b4261",
            padding=(1, 2),
        ))

    @work
    async def init_generator(self):
        try:
            self.generator = CodeGenerator()
            self.query_one("#chat_log").write(
                Text("  ✓ KI-Engine geladen", style="italic #9ece6a")
            )
        except Exception as e:
            logger.exception("Fehler beim Initialisieren des CodeGenerators in TUI")
            self.query_one("#chat_log").write(
                Text(f"  ✗ Fehler: {e}", style="bold red")
            )

    def _update_agent_display(self):
        """Updates the sidebar agent mode display."""
        status_label = self.query_one("#agent-status")
        if self.agent_mode:
            status_label.update("⚡ Autonom")
            status_label.styles.color = "#e0af68"
        else:
            status_label.update("🛡️ Überwacht")
            status_label.styles.color = "#9ece6a"

    async def on_input_submitted(self, message: Input.Submitted) -> None:
        """Event handler called when user submits input."""
        user_input = message.value
        if not user_input:
            return

        # Add to input history
        self.input_history.append(user_input)
        self.history_index = len(self.input_history)

        if user_input.lower() == "exit":
            self.exit()
            return

        # Handle help
        if user_input.strip() in ("?", "help", "hilfe"):
            self._show_help_panel()
            message.input.value = ""
            return

        chat_log = self.query_one("#chat_log")
        chat_log.write(Panel(
            f"{user_input}",
            title="[bold #c0caf5]Du[/bold #c0caf5]",
            border_style="#3b4261",
            title_align="right",
            padding=(0, 2),
        ))
        message.input.value = ""
        self.process_user_input(user_input)

    def _show_help_panel(self):
        """Zeigt einen Hilfe-Panel im Chat."""
        chat_log = self.query_one("#chat_log")
        help_text = (
            "[bold]Tastenkürzel:[/bold]\n"
            "  Strg+A  Agent-Modus umschalten\n"
            "  Strg+L  Chat leeren\n"
            "  ↑/↓     Vorherige Eingaben\n"
            "  F1      Diese Hilfe\n\n"
            "[bold]Beispiel-Aufgaben:[/bold]\n"
            "  • Welche Dateien sind im Workspace?\n"
            "  • Suche nach 'Python News' im Internet\n"
            "  • Lies die Datei report.txt\n"
            "  • Zeige Systeminfos"
        )
        chat_log.write(Panel(
            help_text,
            title="[bold #7aa2f7]ℹ️ Hilfe[/bold #7aa2f7]",
            border_style="#7aa2f7",
            padding=(1, 2),
        ))

    def on_key(self, event) -> None:
        """Handle arrow key navigation for input history."""
        input_widget = self.query_one("#input_area", Input)
        if not input_widget.has_focus:
            return

        if event.key == "up" and self.input_history:
            self.history_index = max(0, self.history_index - 1)
            input_widget.value = self.input_history[self.history_index]
            input_widget.cursor_position = len(input_widget.value)
            event.prevent_default()
        elif event.key == "down" and self.input_history:
            self.history_index = min(len(self.input_history), self.history_index + 1)
            if self.history_index < len(self.input_history):
                input_widget.value = self.input_history[self.history_index]
            else:
                input_widget.value = ""
            input_widget.cursor_position = len(input_widget.value)
            event.prevent_default()
    
    def action_clear_chat(self):
        self.query_one("#chat_log").clear()

    def action_show_help(self):
        self._show_help_panel()

    def action_toggle_agent_mode(self):
        self.agent_mode = not self.agent_mode
        chat_log = self.query_one("#chat_log")
        
        new_mode = "autonomous" if self.agent_mode else "supervised"
        set_config_value("agent_mode", new_mode)
        
        self._update_agent_display()
        
        if self.agent_mode:
            chat_log.write(Panel(
                "Agent-Modus: [bold #e0af68]⚡ Autonom[/bold #e0af68]\n"
                "Aktionen werden ohne Bestätigung ausgeführt.",
                title="[#e0af68]System[/#e0af68]",
                border_style="#e0af68",
                padding=(0, 2),
            ))
        else:
            chat_log.write(Panel(
                "Agent-Modus: [bold #9ece6a]🛡️ Überwacht[/bold #9ece6a]\n"
                "Sie bestätigen jede Aktion vor der Ausführung.",
                title="[#9ece6a]System[/#9ece6a]",
                border_style="#9ece6a",
                padding=(0, 2),
            ))

    @work(exclusive=True)
    async def process_user_input(self, user_input: str) -> None:
        """Process input with visible Thinking Process."""
        chat_log = self.query_one("#chat_log")
        thinking = ThinkingProcessTUI()
        
        try:
            if not self.generator:
                chat_log.write(Text("  ✗ KI-Engine nicht geladen.", style="bold red"))
                return

            thinking.start(user_input)

            # === Phase 1: VERSTEHEN ===
            chat_log.write(thinking.format_phase_entry(
                ThinkingPhase.VERSTEHEN, "Analysiere Anfrage..."
            ))
            
            analysis = self.evaluator.evaluate(user_input)
            chat_log.write(Text(f"    → {analysis.summary}", style="dim"))
            chat_log.write(thinking.format_phase_complete(ThinkingPhase.VERSTEHEN))
            
            self.history.append({"role": "user", "content": user_input})
            
            # === Phase 2: PLANEN ===
            chat_log.write(thinking.format_phase_entry(
                ThinkingPhase.PLANEN, analysis.to_user_friendly()
            ))
            
            if analysis.complexity == PromptComplexity.COMPLEX and analysis.subtasks:
                tool_calls = self.generator.generate_task_plan(user_input, analysis.subtasks)
                
                # Show plan as table, not JSON
                plan_table = Table(
                    title="[bold #bb9af7]Ausführungsplan[/bold #bb9af7]",
                    border_style="#bb9af7",
                )
                plan_table.add_column("Schritt", style="dim", width=8)
                plan_table.add_column("Aktion")
                for i, tc in enumerate(tool_calls):
                    try:
                        parsed = json.loads(tc)
                        name = parsed.get("tool_name", "?")
                        friendly = TOOL_LABELS.get(name, f"🔧 {name}")
                        plan_table.add_row(f"  {i+1}", friendly)
                    except Exception:
                        plan_table.add_row(f"  {i+1}", "...")
                chat_log.write(plan_table)
            else:
                tool_call_json = self.generator.generate(
                    user_input,
                    history=self.history,
                    agent_mode=self.agent_mode,
                )
                tool_calls = [tool_call_json]
                
                # Show human-friendly plan
                plan_panel = format_tool_plan(tool_call_json)
                chat_log.write(plan_panel)
            
            chat_log.write(thinking.format_phase_complete(ThinkingPhase.PLANEN))
            
            # === Phase 3: AUSFÜHREN ===
            if self.agent_mode:
                chat_log.write(thinking.format_phase_entry(
                    ThinkingPhase.AUSFUEHREN, "Autonome Ausführung..."
                ))
            else:
                chat_log.write(thinking.format_phase_entry(
                    ThinkingPhase.AUSFUEHREN, "Führe Aktion aus..."
                ))

            if len(tool_calls) > 1:
                results = []
                for i, tc in enumerate(tool_calls):
                    result = execute_tool_call(tc)
                    results.append(result)
                    chat_log.write(Text(f"    ✓ Schritt {i+1}/{len(tool_calls)}", style="dim #9ece6a"))
                final_result = "\n".join([f"Schritt {i+1}: {r}" for i, r in enumerate(results)])
            else:
                final_result = execute_tool_call(tool_calls[0])
            
            self.history.append({"role": "model", "content": str(final_result)})
            chat_log.write(thinking.format_phase_complete(ThinkingPhase.AUSFUEHREN))
            
            # === Phase 4: BEWERTEN ===
            chat_log.write(thinking.format_phase_entry(ThinkingPhase.BEWERTEN))
            summary_panel = thinking.format_summary(final_result)
            chat_log.write(summary_panel)
            
            # Trim history
            if len(self.history) > 10:
                self.history = self.history[-10:]
            
        except Exception as e:
            error_message = str(e)
            if any(x in error_message for x in ["401", "API Key", "authentication"]):
                chat_log.write(Panel(
                    "API-Schlüssel ungültig.\nBitte prüfen Sie Ihre .env Datei.",
                    title="[red]✗ Authentifizierung[/red]",
                    border_style="red",
                    padding=(0, 2),
                ))
            elif "429" in error_message:
                chat_log.write(Panel(
                    "Rate-Limit erreicht.\nBitte warten Sie einen Moment.",
                    title="[#e0af68]⚠ Rate-Limit[/#e0af68]",
                    border_style="#e0af68",
                    padding=(0, 2),
                ))
            else:
                logger.error(f"Fehler in TUI process_user_input: {e}")
                chat_log.write(Panel(
                    f"Ein Fehler ist aufgetreten: {e}",
                    title="[red]✗ Fehler[/red]",
                    border_style="red",
                    padding=(0, 2),
                ))


if __name__ == "__main__":
    app = JimmiBotTUI()
    app.run()
