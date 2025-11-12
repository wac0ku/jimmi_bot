"Module for code generation."

import google.generativeai as genai

from jimmi_bot.config import get_config


class CodeGenerator:
    """Generiert einen JSON-String für einen Tool-Aufruf basierend auf einem Benutzer-Prompt mit Google Gemini."""

    def __init__(self):
        self.config = get_config()
        self.gemini_api_key = self.config.get("gemini_api_key")
        self.gemini_model_name = self.config.get("gemini_model", "gemini-2.5-pro")

        if not self.gemini_api_key:
            raise ValueError(
                "GEMINI_API_KEY ist nicht gesetzt. Bitte setzen Sie es in einer .env-Datei im Format GEMINI_API_KEY='YOUR_API_KEY' oder als Umgebungsvariable."
            )

        genai.configure(api_key=self.gemini_api_key)
        self.gemini_model = genai.GenerativeModel(self.gemini_model_name)

    def generate(self, prompt: str, history: list = None) -> str:
        """Generiert einen JSON-String für einen Tool-Aufruf, optional mit Chat-Verlauf."""
        system_prompt = (
            "Du bist ein hochproduktiver KI-Assistent, spezialisiert auf die Automatisierung von Office-Aufgaben im DACH-Raum. "
            "Deine Aufgabe ist es, die Benutzeranfrage zu analysieren und das am besten geeignete Werkzeug zur Lösung der Aufgabe auszuwählen. "
            "Gib deine Antwort AUSSCHLIESSLICH als JSON-Objekt zurück. Das JSON-Objekt muss die folgenden zwei Schlüssel enthalten: "
            "1. 'tool_name': Der Name des Werkzeugs, das aufgerufen werden soll (z.B. 'sum_excel_column'). "
            "2. 'args': Ein Objekt, das die Argumente für das Werkzeug enthält (z.B. {'file_path': 'bericht.xlsx', 'column': 'Umsatz'}). "
            "Gib NUR das JSON-Objekt aus, ohne zusätzlichen Text, Erklärungen oder Markdown-Codeblöcke. "
            "Denke daran, dass du in einem deutschen Office-Kontext agierst und formelle Sprache sowie spezifische DACH-Anforderungen berücksichtigen solltest. "
            "Verfügbare Tools sind: say, list_files_in_directory, read_text_file, search_string_in_file, sum_excel_column, sort_excel_file, filter_excel_file, read_word_document, read_pdf_document, create_word_document, get_upcoming_ics_events, create_bar_chart, google_search, send_email. "
            "Beispiel-Antwort: {\"tool_name\": \"sum_excel_column\", \"args\": {\"file_path\": \"bericht.xlsx\", \"column\": \"Umsatz\"}}"
        )

        messages = []
        # Gemini API expects alternating roles, so we need to adjust history
        if history:
            for item in history:
                if item["role"] == "user":
                    messages.append({"role": "user", "parts": [item["content"]]})
                elif item["role"] == "model":
                    # In a tool-calling architecture, the model's previous response is the tool output.
                    # We wrap it to show the model what the tool returned.
                    messages.append({"role": "model", "parts": [f"Tool output: {item['content']}"]})

        messages.append({"role": "user", "parts": [system_prompt + "\n\n" + prompt]})

        try:
            response = self.gemini_model.generate_content(messages)
            json_string = response.text.strip()
            # Basic validation to ensure it's likely a JSON
            if not (json_string.startswith('{') and json_string.endswith('}')):
                raise ValueError("LLM did not return a valid JSON object.")
            return json_string
        except Exception as e:
            return f'{{"tool_name": "error", "args": {{"message": "Fehler bei der Tool-Generierung durch Gemini: {e}"}}}}'
