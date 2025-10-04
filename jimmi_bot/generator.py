import ollama
from jimmi_bot.tools import get_tool_definitions
from jimmi_bot.config import get_config

def generate_code(prompt: str) -> str:
    """Generates Python code from a prompt using the local Ollama model."""
    config = get_config()
    model = config.get("llm_model", "phi3:mini")
    
    tool_defs = get_tool_definitions()
    
    system_prompt = f"""
    You are an expert Python programmer. Your task is to write a Python script to solve the user's request.
    You have access to the following pre-defined functions:
    {tool_defs}
    
    Rules:
    1.  Only write Python code. Do not add any explanations, comments, or markdown.
    2.  The script should be self-contained and executable.
    3.  Use the provided functions to interact with files.
    4.  If a task requires a file path, assume it's in the current directory.
    5.  The final result of the script should be printed to the console (e.g., `print(result)`).
    
    Example Request: "Sum up column C in `data.xlsx`"
    Example Response:
    ```python
    from jimmi_bot.tools import excel_sum_column
    total = excel_sum_column(file_path="data.xlsx", column="C")
    print(f"The total of column C is: {total}")
    ```
    """

    try:
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
        )
        
        generated_code = response["message"]["content"]
        
        # Clean the response to extract only the Python code
        if "```python" in generated_code:
            generated_code = generated_code.split("```python")[1].split("```")[0].strip()
        
        return generated_code

    except Exception as e:
        return f"print(f'Error communicating with Ollama: {e}')"
