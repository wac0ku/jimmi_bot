import json
from textual import work
from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Input, Static, Label, RichLog
from textual.binding import Binding
from rich.text import Text
from rich.markdown import Markdown
from rich.panel import Panel

from jimmi_bot.cli import process_prompt
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.executor import execute_tool_call

# Banner from cli.py
BANNER = """
                                                                                
        ██╗██╗███╗   ███╗███╗   ███╗██╗    ██████╗  ██████╗ ████████╗       
        ██║██║████╗ ████║████╗ ████║██║    ██╔══██╗██╔═══██╗╚══██╔══╝       
        ██║██║██╔████╔██║██╔████╔██║██║    ██████╔╝██║   ██║   ██║          
   ██   ██║██║██║╚██╔╝██║██║╚██╔╝██║██║    ██╔══██╗██║   ██║   ██║          
   ╚█████╔╝██║██║ ╚═╝ ██║██║ ╚═╝ ██║██║    ██████╔╝╚██████╔╝   ██║          
    ╚════╝ ╚═╝╚═╝     ╚═╝╚═╝     ╚═╝╚═╝    ╚═════╝  ╚═════╝    ╚═╝          
██████╗ ██╗   ██╗    ██╗    ██╗ █████╗  ██████╗ ██████╗ ██╗  ██╗██╗   ██╗
██╔══██╗╚██╗ ██╔╝    ██║    ██║██╔══██╗██╔════╝██╔═████╗██║ ██╔╝██║   ██║
██████╔╝ ╚████╔╝     ██║ █╗ ██║███████║██║     ██║██╔██║█████╔╝ ██║   ██║
██╔══██╗  ╚██╔╝      ██║███╗██║██╔══██║██║     ████╔╝██║██╔═██╗ ██║   ██║
██████╔╝   ██║       ╚███╔███╔╝██║  ██║╚██████╗╚██████╔╝██║  ██╗╚██████╔╝
╚═════╝    ╚═╝        ╚══╝╚══╝ ╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ 
                                                                                                                                                       
    """

class JimmiBotTUI(App):
    """The main TUI App."""
    
    CSS = """
    Screen {
        layout: horizontal;
        background: #111;
    }

    #sidebar {
        width: 25;
        height: 100%;
        background: #0d1117;
        color: #00ff00;
        border-right: vkey #00ff00;
        padding: 1;
    }
    
    #sidebar-header {
        text-align: center;
        text-style: bold;
        color: #00ff00;
        border-bottom: solid #00ff00;
        padding-bottom: 1;
        margin-bottom: 1;
    }

    .sidebar-list {
        color: #8b949e;
    }

    #main_content {
        width: 1fr;
        height: 100%;
        padding: 1;
        background: #161b22;
    }
    
    #banner_container {
        height: auto;
        border-bottom: solid #00ff00;
        margin-bottom: 1;
        color: #00ff00;
    }
    
    #banner {
        color: #00ff00;
    }

    #chat_log {
        height: 1fr;
        border: solid #30363d;
        background: #0d1117;
        padding: 1;
    }
    
    #input_area {
        dock: bottom;
        margin-top: 1;
        border: solid #00ff00;
        background: #0d1117;
        color: #00ff00;
    }
    
    Footer {
        background: #0d1117;
        color: #00ff00;
    }
    
    Header {
        background: #0d1117;
        color: #00ff00;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit"),
        Binding("ctrl+l", "clear_chat", "Clear Chat"),
        Binding("ctrl+a", "toggle_agent_mode", "Toggle Agent Mode"),
    ]
    
    def __init__(self):
        super().__init__()
        self.generator = None
        self.history = []
        self.agent_mode = False

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header(show_clock=True)
        
        # Sidebar
        with Container(id="sidebar"):
            yield Label("JIMMI BOT TOOLS", id="sidebar-header")
            yield Static("• Execute Command\n• Read/Write Files\n• Web Search\n• Analyze Data\n• Calendar Events", classes="sidebar-list")
            yield Static("\n\n[bold]Status:[/bold]\nOnline", classes="sidebar-list")
            yield Label("Mode: Standard", id="mode-status", classes="sidebar-list")

        # Main Content
        with Container(id="main_content"):
            with Container(id="banner_container"):
                 yield Static(BANNER, id="banner")
            
            # Use RichLog for chat history (supports rich text/markdown)
            yield RichLog(id="chat_log", highlight=True, markup=True)
            yield Input(placeholder="Type your command here...", id="input_area")
            
        yield Footer()

    def on_mount(self) -> None:
        """Event handler called when widget is added to the app."""
        self.title = "Jimmi Bot TUI (Cyberpunk Edition)"
        self.query_one(Input).focus()
        
        # Initialize generator in a worker
        self.init_generator()
        
        # Welcome message
        self.query_one("#chat_log").write(Panel("[bold green]Welcome to Jimmi Bot![/bold green]\nI am ready to help you with your tasks.", title="System", border_style="green"))

    @work
    async def init_generator(self):
        try:
           self.generator = CodeGenerator()
           self.query_one("#chat_log").write(Text("Generator initialized successfully.", style="italic green"))
        except Exception as e:
           self.query_one("#chat_log").write(Text(f"Error initializing Generator: {e}", style="bold red"))

    async def on_input_submitted(self, message: Input.Submitted) -> None:
        """Event handler called when user submits input."""
        user_input = message.value
        if not user_input:
            return

        chat_log = self.query_one("#chat_log")
        
        # Add user message
        chat_log.write(Panel(user_input, title="You", border_style="cyan", title_align="right"))
        message.input.value = ""
        
        # Start processing in background
        self.process_user_input(user_input)
    
    def action_clear_chat(self):
        self.query_one("#chat_log").clear()

    def action_toggle_agent_mode(self):
        self.agent_mode = not self.agent_mode
        status_label = self.query_one("#mode-status")
        chat_log = self.query_one("#chat_log")
        
        if self.agent_mode:
            status_label.update("Mode: [bold magenta]Agent Mode[/bold magenta]")
            status_label.styles.color = "#ff00ff"
            chat_log.write(Text("\n[SYSTEM] Agent Mode aktiviert. Ich arbeite jetzt proaktiver.", style="bold magenta"))
        else:
            status_label.update("Mode: Standard")
            status_label.styles.color = "#8b949e"
            chat_log.write(Text("\n[SYSTEM] Agent Mode deaktiviert. Zurück zum Standard-Modus.", style="bold cyan"))

    @work(exclusive=True)
    async def process_user_input(self, user_input: str) -> None:
        """Process the input in a background worker."""
        chat_log = self.query_one("#chat_log")
        
        # Show thinking indicator
        chat_log.write(Text("Jimmi is thinking...", style="italic yellow"))
        
        try:
            # 1. Generate Tool Call
            if not self.generator:
                 chat_log.write(Text("Error: Generator not initialized.", style="bold red"))
                 return

            # Note: generator.generate is synchronous
            tool_call_json = self.generator.generate(user_input, history=self.history, agent_mode=self.agent_mode)
            
            # Update history (internal)
            self.history.append({"role": "user", "content": user_input})
            
            # Show plan
            try:
                plan_data = json.loads(tool_call_json)
                chat_log.write(Panel(json.dumps(plan_data, indent=2), title="Plan", border_style="yellow"))
            except:
                chat_log.write(Panel(tool_call_json, title="Raw Plan", border_style="yellow"))
            
            # 2. Execute Tool
            result = execute_tool_call(tool_call_json)
            
            # Update history
            self.history.append({"role": "model", "content": str(result)})
            
            # Show result
            chat_log.write(Panel(str(result), title="Jimmi", border_style="green"))
            
        except Exception as e:
            error_message = str(e)
            if "401" in error_message or "API Key" in error_message or "authentication" in error_message.lower():
                 chat_log.write(Panel(
                     "[bold red]Authentifizierungsfehler![/bold red]\n\n"
                     "Bitte überprüfen Sie Ihren GROQ_API_KEY in der .env Datei.\n"
                     "Sie benötigen einen kostenlosen Key von https://console.groq.com",
                     title="Fehler",
                     border_style="red"
                 ))
            elif "429" in error_message:
                 chat_log.write(Panel(
                     "[bold red]Rate Limit erreicht![/bold red]\n\n"
                     "Sie haben zu viele Anfragen in kurzer Zeit gesendet.\n"
                     "Bitte warten Sie einen Moment.",
                     title="Fehler",
                     border_style="red"
                 ))
            else:
                chat_log.write(Panel(f"Ein Fehler ist aufgetreten: {e}", title="Error", border_style="red"))



if __name__ == "__main__":
    app = JimmiBotTUI()
    app.run()
