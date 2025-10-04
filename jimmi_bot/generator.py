import ollama
from jimmi_bot.config import get_config

class CodeGenerator:
    """Generiert Python-Code basierend auf einem Benutzer-Prompt mit Ollama."""

    def __init__(self):
        self.config = get_config()
        self.model = self.config.get("model", "phi3:mini")
        self.backup_model = self.config.get("backup_model", "gemma2:2b")

    def generate(self, prompt: str, history: list = None) -> str:
        """Generiert ausführbaren Python-Code, optional mit Chat-Verlauf."""
        system_prompt = (
            "Du bist ein Assistent, der ausschließlich Python-Code generiert, um Office-Aufgaben zu lösen. "
            "Verwende die bereitgestellten Funktionen aus dem `tools`-Modul. Gib NUR den Code aus, keinen Text oder Erklärungen."
            "Verfügbare Tools sind: sum_excel_column, sort_excel_file, create_bar_chart, say. "
            "Beispiel: `print(tools.sum_excel_column(file_path='arbeit.xlsx', column='B'))`"
        )
        
        messages = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})

        try:
            response = ollama.chat(model=self.model, messages=messages)
        except Exception:
            try:
                response = ollama.chat(model=self.backup_model, messages=messages)
            except Exception as e:
                return f"print(f'Fehler bei der Code-Generierung: Das Modell \'{self.model}\' oder \'{self.backup_model}\' konnte nicht gefunden werden. Bitte stellen Sie sicher, dass Ollama läuft und die Modelle heruntergeladen sind (z.B. \'ollama pull phi3:mini\'). Originalfehler: {e}')"

        code = response["message"]["content"].strip()
        if code.startswith("```python"):
            code = code.replace("```python", "").strip()
        if code.endswith("```"):
            code = code[:-3].strip()
        return code
