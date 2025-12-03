"""Module for code generation."""

import os
import google.generativeai as genai
from ratelimit import limits, RateLimitException
from backoff import on_exception, expo

from jimmi_bot.config import get_config
from jimmi_bot.tools import TOOL_REGISTRY


class CodeGenerator:
    """Generiert einen JSON-String für einen Tool-Aufruf basierend auf einem Benutzer-Prompt mit Google Gemini."""

    def __init__(self):
        self.config = get_config()
        self.gemini_api_key = self.config.get("gemini_api_key")
        self.gemini_model_name = self.config.get("gemini_model", "gemini-pro")

        if not self.gemini_api_key:
            raise ValueError(
                "GEMINI_API_KEY ist nicht gesetzt. Bitte setzen Sie ihn in der Konfiguration."
            )

        genai.configure(api_key=self.gemini_api_key)
        self.gemini_model = genai.GenerativeModel(self.gemini_model_name)
        
        # Rate Limiter wird über Decorators auf der generate-Methode gehandhabt


    def _get_tool_descriptions(self) -> str:
        """Generates a detailed string of all available tools and their docstrings."""
        descriptions = []
        for name, func in TOOL_REGISTRY.items():
            doc = func.__doc__.strip() if func.__doc__ else "Keine Beschreibung verfügbar."
            descriptions.append(f"- {name}: {doc.splitlines()[0]}")
        return "\n".join(descriptions)

    def _get_few_shot_examples(self) -> str:
        """Loads prompt/response pairs from the prompts/ directory to create few-shot examples."""
        examples = []
        prompts_dir = os.path.join(os.path.dirname(__file__), '..', 'prompts')
        i = 1
        while True:
            prompt_file = os.path.join(prompts_dir, f'prompt{i}.txt')
            response_file = os.path.join(prompts_dir, f'response{i}.txt')
            if os.path.exists(prompt_file) and os.path.exists(response_file):
                with open(prompt_file, 'r', encoding='utf-8') as f:
                    prompt_content = f.read().strip()
                with open(response_file, 'r', encoding='utf-8') as f:
                    response_content = f.read().strip()
                examples.append(f"Beispiel-Anfrage: {prompt_content}\nBeispiel-Antwort: {response_content}")
                i += 1
            else:
                break
        return "\n\n".join(examples)

    @on_exception(expo, RateLimitException, max_tries=5)
    @limits(calls=1000, period=86400) # 1000 per day
    @limits(calls=60, period=60)      # 60 per minute
    def generate(self, prompt: str, history: list = None) -> str:
        """Generiert einen JSON-String für einen Tool-Aufruf, optional mit Chat-Verlauf."""
        tool_descriptions = self._get_tool_descriptions()
        few_shot_examples = self._get_few_shot_examples()

        system_prompt = (
            "Du bist ein hochproduktiver KI-Assistent, spezialisiert auf die Automatisierung von Office-Aufgaben im DACH-Raum.\n"
            "Deine Aufgabe ist es, die Benutzeranfrage zu analysieren und das am besten geeignete Werkzeug zur Lösung der Aufgabe auszuwählen.\n"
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
        conversation = [
            {"role": "user", "parts": [system_prompt]},
            {"role": "model", "parts": ["Ja, verstanden. Ich werde ausschließlich JSON-Objekte generieren, die zu den verfügbaren Werkzeugen passen. Ich bin bereit für die Anfrage des Benutzers."]}
        ]
        
        # Add existing history if any, formatting it correctly
        if history:
            for item in history:
                if item["role"] == "user":
                    conversation.append({"role": "user", "parts": [item["content"]]})
                elif item["role"] == "model":
                    # In a tool-calling architecture, the model's previous response is the tool output.
                    conversation.append({"role": "model", "parts": [f"Tool output: {item['content']}"]})

        # Add the new user prompt
        conversation.append({"role": "user", "parts": [prompt]})

        try:
            response = self.gemini_model.generate_content(conversation)
            json_string = response.text.strip()
            # Basic validation to ensure it's likely a JSON
            if not (json_string.startswith('{') and json_string.endswith('}')):
                raise ValueError("LLM hat kein valides JSON-Objekt zurückgegeben.")
            return json_string
        except Exception as e:
            # Check for specific content filtering errors from the API
            try:
                if response.prompt_feedback.block_reason:
                    reason = response.prompt_feedback.block_reason
                    return f'{{"tool_name": "error", "args": {{"message": "Anfrage von der API blockiert. Grund: {reason}"}}}}'
            except (AttributeError, IndexError):
                pass # Fallback to generic error
            return f'{{"tool_name": "error", "args": {{"message": "Fehler bei der Tool-Generierung durch Gemini: {e}"}}}}'
