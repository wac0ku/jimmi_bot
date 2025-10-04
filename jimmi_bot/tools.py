import pandas as pd
import pyttsx3
import matplotlib
matplotlib.use('Agg') # Non-interactive backend
import matplotlib.pyplot as plt

# --- Tool Registry ---
TOOL_REGISTRY = {}

def register_tool(func):
    """Ein Dekorator, um eine Funktion als Werkzeug zu registrieren."""
    TOOL_REGISTRY[func.__name__] = func
    return func

# --- Voice Tools ---
@register_tool
def say(text: str):
    """Spricht den gegebenen Text über die Lautsprecher aus."""
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

# --- Excel/Pandas Tools ---
@register_tool
def sum_excel_column(file_path: str, column: str) -> float:
    """Summiert eine Spalte in einer Excel-Datei mit Pandas."""
    df = pd.read_excel(file_path)
    return df[column].sum()

@register_tool
def sort_excel_file(file_path: str, by_column: str, output_path: str):
    """Sortiert eine Excel-Datei nach einer Spalte."""
    df = pd.read_excel(file_path)
    df_sorted = df.sort_values(by=by_column)
    df_sorted.to_excel(output_path, index=False)
    return f"Datei erfolgreich nach '{by_column}' sortiert und als '{output_path}' gespeichert."

# --- Data Analysis Tools ---
@register_tool
def create_bar_chart(file_path: str, x_column: str, y_column: str, output_image_path: str):
    """Erstellt ein Balkendiagramm aus einer Excel/CSV-Datei und speichert es als Bild."""
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)
    
    plt.figure(figsize=(10, 6))
    plt.bar(df[x_column], df[y_column])
    plt.xlabel(x_column)
    plt.ylabel(y_column)
    plt.title(f'Balkendiagramm: {y_column} vs {x_column}')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(output_image_path)
    return f"Diagramm erfolgreich als '{output_image_path}' gespeichert."

# --- Placeholder for other tools ---
# Hier können weitere Tools für Word, PDF, E-Mail etc. hinzugefügt werden.
