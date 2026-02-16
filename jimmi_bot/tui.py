"""Modernes TUI-Modul für den Jimmi Bot.

Verwendet Textual für eine moderne, grafische Terminal-Oberfläche
mit cleaner Ästhetik und deutschsprachiger Benutzerführung.
"""

import json
from textual import work
from loguru import logger
from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Input, Static, Label, RichLog
from textual.binding import Binding
from rich.text import Text
from rich.markdown import Markdown
from rich.panel import Panel

from jimmi_bot.config import get_config, set_config_value
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.executor import execute_tool_call

# Banner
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
    """Moderne TUI-App mit cleaner Ästhetik."""
    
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
    ]
    
    def __init__(self):
        super().__init__()
        self.generator = None
        self.history = []
        self.input_history = []
        self.history_index = -1
        config = get_config()
        self.agent_mode = config.get("agent_mode", "supervised") == "autonomous"

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header(show_clock=True)
        
        with Horizontal():
            with Container(id="sidebar"):
                yield Label("Jimmi Bot", id="sidebar-header")
                yield Static("[bold #565f89]WERKZEUGE[/bold #565f89]", classes="sidebar-label")
                yield Static(
                    "• Dateien verwalten\n"
                    "• Excel & Word\n"
                    "• Google-Suche\n"
                    "• Terminal-Befehle\n"
                    "• Kalender & E-Mail\n"
                    "• Sprachausgabe",
                    classes="sidebar-section"
                )
                yield Static("[bold #565f89]STATUS[/bold #565f89]", classes="sidebar-label")
                yield Static("• Verbunden ✓", classes="sidebar-section")
                yield Label("🛡️ Überwacht", id="agent-status")

            with Container(id="main_content"):
                with Container(id="banner_container"):
                    yield Static(BANNER, id="banner")
                
                yield RichLog(id="chat_log", highlight=True, markup=True)
                yield Input(placeholder="Beschreiben Sie Ihre Aufgabe...", id="input_area")
            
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

    def _format_tool_plan(self, tool_call_json: str) -> Panel:
        """Creates a human-readable plan panel from tool call JSON."""
        try:
            plan = json.loads(tool_call_json)
            tool_name = plan.get("tool_name", "Unbekannt")
            args = plan.get("args", {})

            tool_labels = {
                "google_search": "🌐 Google-Suche",
                "read_text_file": "📄 Datei lesen",
                "list_files_in_directory": "📂 Dateien auflisten",
                "execute_terminal_command": "💻 Terminal-Befehl",
                "sum_excel_column": "📊 Excel-Summe",
                "read_word_document": "📝 Word lesen",
                "read_pdf_document": "📕 PDF lesen",
                "create_bar_chart": "📈 Diagramm",
                "get_upcoming_ics_events": "🗓️ Kalender",
                "say": "🔊 Sprachausgabe",
                "get_system_info": "💻 Systeminfo",
                "search_string_in_file": "🔍 Suche in Datei",
            }

            friendly = tool_labels.get(tool_name, f"🔧 {tool_name}")
            
            args_lines = []
            for key, value in args.items():
                val = str(value)
                if len(val) > 50:
                    val = val[:47] + "..."
                args_lines.append(f"  [dim]•[/dim] [#bb9af7]{key}[/#bb9af7]: {val}")

            args_text = "\n".join(args_lines) if args_lines else "  [dim]Keine Parameter[/dim]"
            content = f"[bold]{friendly}[/bold]\n\n{args_text}"

            return Panel(
                content,
                title="[bold #7aa2f7]📋 Geplante Aktion[/bold #7aa2f7]",
                border_style="#7aa2f7",
                padding=(1, 2),
            )
        except Exception:
            return Panel(tool_call_json, title="Plan", border_style="#7aa2f7")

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

    def action_toggle_agent_mode(self):
        self.agent_mode = not self.agent_mode
        chat_log = self.query_one("#chat_log")
        
        # Persist to config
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
        """Process the input in a background worker with step-by-step progress."""
        chat_log = self.query_one("#chat_log")
        
        try:
            if not self.generator:
                chat_log.write(Text("  ✗ KI-Engine nicht geladen.", style="bold red"))
                return

            # Phase 1: Analysieren
            chat_log.write(Text("  🔍 Analysiere Anfrage...", style="italic #7aa2f7"))
            
            tool_call_json = self.generator.generate(
                user_input,
                history=self.history,
                agent_mode=self.agent_mode,
            )
            self.history.append({"role": "user", "content": user_input})
            
            # Phase 2: Plan anzeigen
            plan_panel = self._format_tool_plan(tool_call_json)
            chat_log.write(plan_panel)
            
            # Phase 3: Ausführen
            if self.agent_mode:
                chat_log.write(Text("  ⚡ Führe direkt aus...", style="italic #e0af68"))
            else:
                chat_log.write(Text("  ⚙️ Führe Aktion aus...", style="italic #9ece6a"))

            result = execute_tool_call(tool_call_json)
            self.history.append({"role": "model", "content": str(result)})
            
            # Phase 4: Ergebnis
            response_text = str(result)
            chat_log.write(Panel(
                response_text,
                title="[bold #9ece6a]✓ Ergebnis[/bold #9ece6a]",
                border_style="#9ece6a",
                padding=(1, 2),
            ))
            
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
