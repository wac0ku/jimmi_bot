"""Module for code generation using Groq API.

Generiert JSON-Tool-Aufrufe und Task-Pläne basierend auf Benutzer-Prompts.
Unterstützt Single-Tool und Multi-Step Task-Planung.
"""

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
    """Generiert JSON-Strings für Tool-Aufrufe basierend auf Benutzer-Prompts mit Groq (Llama 3.3 70B)."""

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
        logger.info(f"CodeGenerator initialisiert mit Modell: {self.model_name}")

    def _get_tool_descriptions(self) -> str:
        """Generates a detailed string of all available tools, their arguments, and docstrings."""
        import inspect
        descriptions = []
        for name, func in TOOL_REGISTRY.items():
            sig = inspect.signature(func)
            doc = func.__doc__.strip() if func.__doc__ else "Keine Beschreibung verfügbar."
            descriptions.append(f"- {name}{sig}: {doc}")
        return "\n".join(descriptions)

    def _get_few_shot_examples(self) -> str:
        """Loads prompt/response pairs from the prompts/ directory to create few-shot examples."""
        examples = []
        prompts_dir = os.path.join(os.path.dirname(__file__), '..', 'prompts')
        if not os.path.isdir(prompts_dir):
            prompts_dir = os.path.join(os.path.dirname(__file__), 'prompts')
            
        if not os.path.isdir(prompts_dir):
            return ""

        for i in range(1, 20):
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
                if not os.path.exists(os.path.join(prompts_dir, f'prompt{i+1}.txt')):
                    break
                    
        return "\n\n".join(examples)

    @on_exception(expo, RateLimitException, max_tries=5)
    @limits(calls=14000, period=86400)
    @limits(calls=30, period=60)
    def generate(self, prompt: str, history: list = None, agent_mode: bool = False) -> str:
        """Generiert einen JSON-String für einen Tool-Aufruf."""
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

        messages = [{"role": "system", "content": system_prompt}]
        
        if history:
            for item in history:
                if item["role"] == "user":
                    messages.append({"role": "user", "content": item["content"]})
                elif item["role"] == "model":
                    messages.append({"role": "assistant", "content": f"Tool output: {item['content']}"})

        messages.append({"role": "user", "content": prompt})
        logger.info(f"Generiere Tool-Aufruf für Prompt: '{prompt[:50]}...'")

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.1,
                max_tokens=1024,
            )
            
            json_string = response.choices[0].message.content.strip()
            
            # Clean up markdown code blocks if present
            if "```" in json_string:
                match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", json_string, re.DOTALL)
                if match:
                    json_string = match.group(1)
            
            if not (json_string.startswith('{') and json_string.endswith('}')):
                logger.error(f"LLM hat kein valides JSON zurückgegeben: {json_string}")
                raise ValueError(f"LLM hat kein valides JSON-Objekt zurückgegeben: {json_string[:100]}...")
            
            logger.debug(f"Tool-Aufruf generiert: {json_string}")
            return json_string
        except Exception as e:
            error_msg = f"Fehler bei der Tool-Generierung durch Groq: {str(e)}"
            logger.exception(error_msg)
            return json.dumps({"tool_name": "error", "args": {"message": error_msg}}, ensure_ascii=False)

    @on_exception(expo, RateLimitException, max_tries=3)
    @limits(calls=30, period=60)
    def generate_task_plan(self, prompt: str, subtasks: list) -> list:
        """Generiert einen Ausführungsplan für mehrstufige Aufgaben.
        
        Args:
            prompt: Originaler Benutzer-Prompt
            subtasks: Vom PromptEvaluator erkannte Subtasks
            
        Returns:
            Liste von Tool-Call JSON-Strings für sequentielle Ausführung
        """
        tool_descriptions = self._get_tool_descriptions()
        
        system_prompt = (
            "Du bist ein KI-Assistent, der komplexe Aufgaben in einzelne Werkzeug-Aufrufe zerlegt.\n"
            "Für jeden Teilschritt der Aufgabe, erstelle einen separaten JSON-Tool-Aufruf.\n"
            "Gib deine Antwort als JSON-Array zurück, wobei jedes Element ein Tool-Aufruf ist:\n"
            '[{"tool_name": "...", "args": {...}}, {"tool_name": "...", "args": {...}}]\n\n'
            f"## VERFÜGBARE WERKZEUGE:\n{tool_descriptions}\n\n"
            "Gib NUR das JSON-Array aus, ohne zusätzlichen Text."
        )
        
        subtask_desc = "\n".join([f"- Schritt {s['step']}: {s['description']}" for s in subtasks])
        user_msg = f"Aufgabe: {prompt}\n\nTeilschritte:\n{subtask_desc}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ]
        
        logger.info(f"Generiere Task-Plan für {len(subtasks)} Subtasks")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.1,
                max_tokens=2048,
            )
            
            json_string = response.choices[0].message.content.strip()
            
            # Clean up markdown
            if "```" in json_string:
                match = re.search(r"```(?:json)?\s*(\[.*?\])\s*```", json_string, re.DOTALL)
                if match:
                    json_string = match.group(1)
            
            plan = json.loads(json_string)
            
            if isinstance(plan, list):
                logger.info(f"Task-Plan erstellt: {len(plan)} Schritte")
                return [json.dumps(step, ensure_ascii=False) for step in plan]
            else:
                # Single step returned
                return [json.dumps(plan, ensure_ascii=False)]
                
        except Exception as e:
            logger.exception(f"Fehler bei der Task-Plan-Generierung: {e}")
            # Fallback: generate single tool call
            return [self.generate(prompt)]
