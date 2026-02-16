"""Module for code generation using Groq API."""

import os
import json
import re
from groq import Groq
from ratelimit import limits, RateLimitException
from backoff import on_exception, expo

from loguru import logger
from jimmi_bot.config import get_config
from jimmi_bot.tools import TOOL_REGISTRY


class CodeGenerator:
    """Generiert einen JSON-String für einen Tool-Aufruf basierend auf einem Benutzer-Prompt mit Groq (Llama 3.3 70B)."""

    def __init__(self):
        self.config = get_config()
        
        # Try Groq API key first, fall back to environment variable
        self.groq_api_key = self.config.get("groq_api_key") or os.environ.get("GROQ_API_KEY")
        self.model_name = self.config.get("groq_model", "llama-3.3-70b-versatile")

        if not self.groq_api_key:
            raise ValueError(
                "GROQ_API_KEY ist nicht gesetzt. Bitte setzen Sie ihn in der .env Datei oder als Umgebungsvariable."
            )

        self.client = Groq(api_key=self.groq_api_key)

    def _get_tool_descriptions(self) -> str:
        """Generates a detailed string of all available tools, their arguments, and docstrings."""
        import inspect
        descriptions = []
        for name, func in TOOL_REGISTRY.items():
            sig = inspect.signature(func)
            doc = func.__doc__.strip() if func.__doc__ else "Keine Beschreibung verfügbar."
            # Format: - function_name(arg1, arg2=default): Description
            descriptions.append(f"- {name}{sig}: {doc}")
        return "\n".join(descriptions)

    def _get_few_shot_examples(self) -> str:
        """Loads prompt/response pairs from the prompts/ directory to create few-shot examples."""
        examples = []
        # Support both root-level prompts folder and package-level prompts folder
        prompts_dir = os.path.join(os.path.dirname(__file__), '..', 'prompts')
        if not os.path.isdir(prompts_dir):
            prompts_dir = os.path.join(os.path.dirname(__file__), 'prompts')
            
        if not os.path.isdir(prompts_dir):
            return ""

        for i in range(1, 20): # Check up to 20 examples
            prompt_file = os.path.join(prompts_dir, f'prompt{i}.txt')
            response_file = os.path.join(prompts_dir, f'response{i}.txt')
            
            if os.path.exists(prompt_file) and os.path.exists(response_file):
                try:
                    with open(prompt_file, 'r', encoding='utf-8') as f:
                        prompt_content = f.read().strip()
                    with open(response_file, 'r', encoding='utf-8') as f:
                        response_content = f.read().strip()
                    examples.append(f"Beispiel-Anfrage: {prompt_content}\nBeispiel-Antwort: {response_content}")
                except Exception as e:
                    logger.warning(f"Konnte Beispiel {i} nicht laden: {e}")
            elif i > 5 and not os.path.exists(prompt_file): 
                # Stop looking after 5 sequential missing files, or if file 1-5 is missing just skip it
                # Logic: if we are at 6+ and file is missing, assume end of list.
                # If 1-5 is missing, maybe just a gap.
                if not os.path.exists(os.path.join(prompts_dir, f'prompt{i+1}.txt')):
                    break
                    
        return "\n\n".join(examples)

    @on_exception(expo, RateLimitException, max_tries=5)
    @limits(calls=14000, period=86400)  # Groq: ~14k requests/day free tier
    @limits(calls=30, period=60)         # Groq: 30 requests/minute free tier
    def generate(self, prompt: str, history: list = None, agent_mode: bool = False) -> str:
        """Generiert einen JSON-String für einen Tool-Aufruf, optional mit Chat-Verlauf und Agenten-Modus."""
        tool_descriptions = self._get_tool_descriptions()
        few_shot_examples = self._get_few_shot_examples()

        agent_instruction = ""
        if agent_mode:
            agent_instruction = (
                "## AGENT MODE AKTIVIERT:\n"
                "In diesem Modus bist du proaktiver. Du darfst komplexe Aufgaben in strukturierte Teilschritte zerlegen.\n"
                "Verwende das Arbeitsverzeichnis (~/.jimmi_bot/workspace) effizient.\n"
                "Erstelle bei Bedarf neue Ordner, um Dateien sauber zu strukturieren.\n"
                "Gib bei Dateioperationen immer hilfreiches Feedback über den Speicherort.\n\n"
            )

        system_prompt = (
            "Du bist ein hochproduktiver KI-Assistent, spezialisiert auf die Automatisierung von Office-Aufgaben und die Steuerung des Computers per natürlicher Sprache. "
            "Du agierst wie ein Terminal-basiertes Betriebssystem-Interface.\n"
            f"{agent_instruction}"
            "Deine Aufgabe ist es, die Benutzeranfrage zu analysieren und das am besten geeignete Werkzeug zur Lösung der Aufgabe auszuwählen.\n"
            "Wenn eine Aufgabe mehrere Schritte erfordert, löse sie Schritt für Schritt. "
            "Nach jedem Tool-Aufruf erhältst du das Ergebnis und kannst den nächsten Schritt einleiten.\n"
            "Gib deine Antwort AUSSCHLIESSLICH als valides JSON-Objekt zurück. Das JSON-Objekt muss die folgenden zwei Schlüssel enthalten:\n"
            "1. 'tool_name': Der Name des Werkzeugs, das aufgerufen werden soll.\n"
            "2. 'args': Ein Objekt, das die Argumente für das Werkzeug enthält.\n"
            "Gib NUR das JSON-Objekt aus, ohne zusätzlichen Text, Erklärungen oder Markdown-Codeblöcke.\n\n"
            f"## VERFÜGBARE WERKZEUGE:\n{tool_descriptions}\n\n"
            "## BEISPIELE:\n"
            f"{few_shot_examples}\n\n"
            "Analysiere nun die folgende Anfrage des Benutzers und erstelle den entsprechenden JSON-Tool-Aufruf."
        )

        # Build the conversation history for the model
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add existing history if any
        if history:
            for item in history:
                if item["role"] == "user":
                    messages.append({"role": "user", "content": item["content"]})
                elif item["role"] == "model":
                    messages.append({"role": "assistant", "content": f"Tool output: {item['content']}"})

        # Add the new user prompt
        messages.append({"role": "user", "content": prompt})
        logger.info(f"Generiere Tool-Aufruf für Prompt: '{prompt[:50]}...'")

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.1,  # Low temperature for deterministic tool selection
                max_tokens=1024,
            )
            
            json_string = response.choices[0].message.content.strip()
            
            # Helper to clean up markdown code blocks if present
            if "```" in json_string:
                match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", json_string, re.DOTALL)
                if match:
                    json_string = match.group(1)
            
            # Basic validation to ensure it's likely a JSON
            if not (json_string.startswith('{') and json_string.endswith('}')):
                logger.error(f"LLM hat kein valides JSON zurückgegeben: {json_string}")
                raise ValueError(f"LLM hat kein valides JSON-Objekt zurückgegeben: {json_string[:100]}...")
            
            logger.debug(f"Tool-Aufruf generiert: {json_string}")
            return json_string
        except Exception as e:
            error_msg = f"Fehler bei der Tool-Generierung durch Groq: {str(e)}"
            logger.exception(error_msg)
            return json.dumps({"tool_name": "error", "args": {"message": error_msg}}, ensure_ascii=False)
