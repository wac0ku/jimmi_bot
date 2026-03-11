"""Thinking Process – Sichtbarer Denkprozess des Agents.

Macht die KI-Verarbeitung für den User transparent und nachvollziehbar.
Zeigt Phasen: VERSTEHEN → PLANEN → AUSFÜHREN → BEWERTEN
Kein JSON wird dem User angezeigt!
"""

import time
from enum import Enum
from typing import Callable, Optional

from loguru import logger
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn

console = Console()


class ThinkingPhase(Enum):
    """Phasen des Denkprozesses."""
    VERSTEHEN = "verstehen"
    PLANEN = "planen"
    AUSFUEHREN = "ausfuehren"
    BEWERTEN = "bewerten"


# Phase display configuration
PHASE_CONFIG = {
    ThinkingPhase.VERSTEHEN: {
        "icon": "🧠",
        "label": "Verstehe Anfrage",
        "color": "#7aa2f7",
        "description": "Analyse der Eingabe und Erkennung der Absicht",
    },
    ThinkingPhase.PLANEN: {
        "icon": "📋",
        "label": "Erstelle Plan",
        "color": "#bb9af7",
        "description": "Auswahl der besten Werkzeuge und Strategie",
    },
    ThinkingPhase.AUSFUEHREN: {
        "icon": "⚙️",
        "label": "Führe aus",
        "color": "#e0af68",
        "description": "Ausführung der geplanten Aktionen",
    },
    ThinkingPhase.BEWERTEN: {
        "icon": "✅",
        "label": "Bewerte Ergebnis",
        "color": "#9ece6a",
        "description": "Überprüfung und Zusammenfassung des Ergebnisses",
    },
}


class ThinkingProcess:
    """Orchestriert und visualisiert den Denkprozess des Agents.
    
    Zeigt dem User einen transparenten, schrittweisen Fortschritt:
    - Verstehen: Was wurde gefragt?
    - Planen: Welches Werkzeug wird benutzt?
    - Ausführen: Tool wird aufgerufen
    - Bewerten: Zusammenfassung des Ergebnisses
    """
    
    def __init__(self, use_rich: bool = True):
        self.use_rich = use_rich
        self.current_phase = None
        self.phase_results = {}
        self._start_time = None
        logger.debug("ThinkingProcess initialisiert")
    
    def start(self, prompt: str):
        """Startet den Denkprozess für einen neuen Prompt."""
        self._start_time = time.time()
        self.phase_results = {}
        self.current_phase = None
        logger.info(f"ThinkingProcess gestartet für: '{prompt[:60]}...'")
    
    def enter_phase(self, phase: ThinkingPhase, detail: str = ""):
        """Betritt eine neue Phase und zeigt sie dem User an."""
        self.current_phase = phase
        config = PHASE_CONFIG[phase]
        
        if self.use_rich:
            self._display_phase_entry(config, detail)
        
        logger.debug(f"Phase: {phase.value} | {detail}")
    
    def update_phase(self, message: str):
        """Aktualisiert die aktuelle Phase mit einer Zwischenmeldung."""
        if self.current_phase:
            config = PHASE_CONFIG[self.current_phase]
            if self.use_rich:
                console.print(f"  [dim]{config['icon']} {message}[/dim]")
            logger.debug(f"Phase-Update [{self.current_phase.value}]: {message}")
    
    def complete_phase(self, phase: ThinkingPhase, result: str):
        """Markiert eine Phase als abgeschlossen und speichert das Ergebnis."""
        self.phase_results[phase] = result
        config = PHASE_CONFIG[phase]
        
        if self.use_rich:
            console.print(f"  [bold {config['color']}]{config['icon']} {config['label']}[/bold {config['color']}] [dim]✓[/dim]")
        
        logger.debug(f"Phase abgeschlossen: {phase.value}")
    
    def show_summary(self, final_result: str):
        """Zeigt eine Zusammenfassung des gesamten Denkprozesses an."""
        elapsed = time.time() - self._start_time if self._start_time else 0
        
        if self.use_rich:
            # Build progress overview
            progress_lines = []
            for phase in ThinkingPhase:
                config = PHASE_CONFIG[phase]
                status = "[bold green]✓[/bold green]" if phase in self.phase_results else "[dim]○[/dim]"
                progress_lines.append(f"  {status} {config['icon']} {config['label']}")
            
            progress_text = "\n".join(progress_lines)
            
            # Truncate result for display
            display_result = final_result
            if len(display_result) > 500:
                display_result = display_result[:497] + "..."
            
            content = (
                f"{progress_text}\n\n"
                f"[bold #9ece6a]Ergebnis:[/bold #9ece6a]\n{display_result}\n\n"
                f"[dim]⏱ Verarbeitung: {elapsed:.1f}s[/dim]"
            )
            
            console.print(Panel(
                content,
                title="[bold #9ece6a]✓ Abgeschlossen[/bold #9ece6a]",
                border_style="#9ece6a",
                width=min(80, console.width - 4),
                padding=(1, 2),
            ), justify="center")
    
    def _display_phase_entry(self, config: dict, detail: str):
        """Zeigt den Eintritt in eine Phase an."""
        msg = f"  [bold {config['color']}]{config['icon']} {config['label']}[/bold {config['color']}]"
        if detail:
            msg += f" [dim]– {detail}[/dim]"
        console.print(msg)


class ThinkingProcessTUI:
    """Thinking Process für die Textual TUI.
    
    Schreibt Phasen-Updates direkt in das RichLog-Widget
    statt auf die Console.
    """
    
    def __init__(self):
        self.phase_results = {}
        self._start_time = None
        logger.debug("ThinkingProcessTUI initialisiert")
    
    def start(self, prompt: str):
        """Startet den Denkprozess."""
        self._start_time = time.time()
        self.phase_results = {}
    
    def format_phase_entry(self, phase: ThinkingPhase, detail: str = "") -> Text:
        """Erstellt eine formatierte Phasen-Anzeige für das RichLog."""
        config = PHASE_CONFIG[phase]
        text = f"  {config['icon']} {config['label']}"
        if detail:
            text += f" – {detail}"
        return Text(text, style=f"italic {config['color']}")
    
    def format_phase_complete(self, phase: ThinkingPhase) -> Text:
        """Erstellt eine Abschluss-Anzeige für eine Phase."""
        self.phase_results[phase] = True
        config = PHASE_CONFIG[phase]
        return Text(f"  {config['icon']} {config['label']} ✓", style=f"bold {config['color']}")
    
    def format_summary(self, final_result: str) -> Panel:
        """Erstellt ein Zusammenfassungs-Panel für das RichLog."""
        elapsed = time.time() - self._start_time if self._start_time else 0
        
        display_result = final_result
        if len(display_result) > 500:
            display_result = display_result[:497] + "..."
        
        content = f"{display_result}\n\n[dim]⏱ {elapsed:.1f}s[/dim]"
        
        return Panel(
            content,
            title="[bold #9ece6a]✓ Ergebnis[/bold #9ece6a]",
            border_style="#9ece6a",
            padding=(1, 2),
        )
