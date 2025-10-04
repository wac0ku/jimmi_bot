import ollama
from jimmi_bot.config import get_config

class CodeGenerator:
    """Generiert Python-Code basierend auf einem Benutzer-Prompt mit Ollama."""

    def __init__(self):
        self.config = get_config()
        self.model = self.config.get("ollama_model", "phi3:mini")

    def generate(self, prompt: str) -> str:
        """Generiert ausführbaren Python-Code."""
        system_prompt = (
            "Du bist ein Assistent, der ausschließlich Python-Code generiert, um Office-Aufgaben zu lösen. "
            "Verwende die bereitgestellten Funktionen aus `jimmi_bot.tools`. Gib nur den Code aus, keinen Text oder Erklärungen."
            "Beispiel: `print(tools.sum_excel_column(file_path='arbeit.xlsx', column='B'))`"
        )

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
            )
            code = response["message"]["content"].strip()
            # Bereinige den Output, um nur den Code zu erhalten
            if code.startswith("```python"):
                code = code.replace("```python", "").strip()
            if code.endswith("```"):
                code = code[:-3].strip()
            return code
        except Exception as e:
            return f"print(f'Fehler bei der Code-Generierung: {e}')"