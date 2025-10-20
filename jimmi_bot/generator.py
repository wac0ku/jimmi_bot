"Module for code generation."

import google.generativeai as genai

from jimmi_bot.config import get_config


class CodeGenerator:
    """Generiert Python-Code basierend auf einem Benutzer-Prompt mit Google Gemini."""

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
        """Generiert ausführbaren Python-Code, optional mit Chat-Verlauf."""
        system_prompt = (
            "Du bist ein hochproduktiver KI-Assistent, spezialisiert auf die Automatisierung von Office-Aufgaben im DACH-Raum. "
            "Deine Aufgabe ist es, ausschließlich präzisen und ausführbaren Python-Code zu generieren, um die Benutzeranfrage zu erfüllen. "
            "Verwende dabei ausschließlich die bereitgestellten Funktionen aus dem `tools`-Modul. "
            "Gib NUR den Python-Code aus, ohne zusätzlichen Text, Erklärungen oder Markdown-Codeblöcke (z.B. ```python). "
            "Stelle sicher, dass der generierte Code direkt ausführbar ist und alle notwendigen Argumente für die Tools korrekt übergibt. "
            "Denke daran, dass du in einem deutschen Office-Kontext agierst und formelle Sprache sowie spezifische DACH-Anforderungen berücksichtigen solltest. "
            "Verfügbare Tools sind: say, list_files_in_directory, read_text_file, search_string_in_file, sum_excel_column, sort_excel_file, filter_excel_file, read_word_document, read_pdf_document, create_word_document, get_upcoming_ics_events, create_bar_chart, google_search, send_email. "
            "Beispiel für die Verwendung eines Tools: `print(tools.sum_excel_column(file_path='bericht.xlsx', column='Umsatz'))`"
        )

        messages = []
        # Gemini API expects alternating roles, so we need to adjust history
        if history:
            for item in history:
                if item["role"] == "user":
                    messages.append({"role": "user", "parts": [item["content"]]})
                elif item["role"] == "model":
                    messages.append({"role": "model", "parts": [item["content"]]})

        messages.append({"role": "user", "parts": [system_prompt + "\n\n" + prompt]})

        try:
            response = self.gemini_model.generate_content(messages)
            code = response.text.strip()
            return code
        except Exception as e:
            return f"print(f'Fehler bei der Code-Generierung durch Gemini: {e}')"
