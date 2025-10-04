"""
Dieses Modul enthält alle Werkzeuge, die dem Jimmi Bot zur Verfügung stehen.
Jedes Werkzeug ist eine Funktion, die mit `@register_tool` dekoriert ist,
um sie in der globalen `TOOL_REGISTRY` verfügbar zu machen.
"""
import os
import pandas as pd
import pyttsx3
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import docx
import ics
from googlesearch import search
from datetime import datetime, timedelta
from PyPDF2 import PdfReader

# --- Tool Registry ---
TOOL_REGISTRY = {}

def register_tool(func):
    """Ein Dekorator, um eine Funktion als Werkzeug zu registrieren."""
    TOOL_REGISTRY[func.__name__] = func
    return func

# ==============================================================================
# --- Kategorie: Sprachausgabe ---
# ==============================================================================

@register_tool
def say(text: str):
    """
    Spricht den gegebenen Text über die Lautsprecher aus.
    Nützlich für akustische Benachrichtigungen oder Zusammenfassungen.
    """
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    return "Text wurde ausgesprochen."

# ==============================================================================
# --- Kategorie: Dateiverwaltung ---
# ==============================================================================

@register_tool
def list_files_in_directory(path: str = '.') -> list:
    """
    Listet alle Dateien und Ordner im angegebenen Verzeichnis auf.
    Gibt eine Liste von Dateinamen zurück.
    """
    try:
        return os.listdir(path)
    except FileNotFoundError:
        return "Fehler: Verzeichnis nicht gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"

@register_tool
def read_text_file(file_path: str) -> str:
    """
    Liest den Inhalt einer Textdatei und gibt ihn als String zurück.
    Ideal für .txt, .md, .py, .csv etc.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "Fehler: Datei nicht gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"

@register_tool
def search_string_in_file(file_path: str, search_string: str) -> list:
    """
    Durchsucht eine Textdatei nach einem bestimmten String und gibt alle Zeilen zurück,
    die den String enthalten.
    """
    found_lines = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if search_string in line:
                    found_lines.append(f"Zeile {i+1}: {line.strip()}")
        return found_lines if found_lines else "String nicht gefunden."
    except FileNotFoundError:
        return "Fehler: Datei nicht gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"

# ==============================================================================
# --- Kategorie: Office-Dokumente (Excel, Word) ---
# ==============================================================================

@register_tool
def sum_excel_column(file_path: str, column: str) -> float:
    """
    Summiert eine Spalte in einer Excel-Datei (.xlsx) mit Pandas.
    """
    try:
        df = pd.read_excel(file_path)
        return df[column].sum()
    except FileNotFoundError:
        return "Fehler: Excel-Datei nicht gefunden."
    except KeyError:
        return f"Fehler: Spalte '{column}' nicht in der Datei gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"

@register_tool
def sort_excel_file(file_path: str, by_column: str, output_path: str):
    """
    Sortiert eine Excel-Datei nach einer Spalte und speichert das Ergebnis.
    """
    try:
        df = pd.read_excel(file_path)
        df_sorted = df.sort_values(by=by_column)
        df_sorted.to_excel(output_path, index=False)
        return f"Datei erfolgreich nach '{by_column}' sortiert und als '{output_path}' gespeichert."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"

@register_tool
def filter_excel_file(file_path: str, column: str, value: str, output_path: str) -> str:
    """
    Filtert eine Excel/CSV-Datei basierend auf dem Wert einer Spalte und speichert das Ergebnis.
    """
    try:
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
        
        df_filtered = df[df[column].astype(str) == value]
        
        if output_path.endswith('.csv'):
            df_filtered.to_csv(output_path, index=False)
        else:
            df_filtered.to_excel(output_path, index=False)
            
        return f"Datei erfolgreich nach Spalte '{column}' mit Wert '{value}' gefiltert und als '{output_path}' gespeichert."
    except FileNotFoundError:
        return "Fehler: Datei nicht gefunden."
    except KeyError:
        return f"Fehler: Spalte '{column}' nicht in der Datei gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"

@register_tool
def read_word_document(file_path: str) -> str:
    """
    Liest den gesamten Text aus einem Word-Dokument (.docx).
    """
    try:
        doc = docx.Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        return f"Fehler beim Lesen des Word-Dokuments: {e}"

@register_tool
def read_pdf_document(file_path: str) -> str:
    """
    Liest den gesamten Text aus einem PDF-Dokument.
    """
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except FileNotFoundError:
        return "Fehler: PDF-Datei nicht gefunden."
    except Exception as e:
        return f"Fehler beim Lesen des PDF-Dokuments: {e}"

@register_tool
def create_word_document(file_path: str, content: str) -> str:
    """
    Erstellt ein neues Word-Dokument (.docx) mit dem angegebenen Inhalt.
    """
    try:
        document = docx.Document()
        document.add_paragraph(content)
        document.save(file_path)
        return f"Word-Dokument erfolgreich als '{file_path}' erstellt."
    except Exception as e:
        return f"Fehler beim Erstellen des Word-Dokuments: {e}"

# ==============================================================================
# --- Kategorie: Kalender & Termine (.ics) ---
# ==============================================================================

@register_tool
def get_upcoming_ics_events(file_path: str, days: int = 7) -> list:
    """
    Liest eine iCalendar-Datei (.ics) und gibt die Termine der nächsten 'days' Tage zurück.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            cal = ics.Calendar(f.read())
        
        now = datetime.now().astimezone()
        end_date = now + timedelta(days=days)
        upcoming_events = []

        for event in cal.events:
            if now < event.begin < end_date:
                upcoming_events.append(f"{event.begin.strftime('%Y-%m-%d %H:%M')}: {event.name}")
        
        return upcoming_events if upcoming_events else "Keine bevorstehenden Termine gefunden."
    except Exception as e:
        return f"Fehler beim Lesen der Kalenderdatei: {e}"

# ==============================================================================
# --- Kategorie: Datenanalyse & Visualisierung ---
# ==============================================================================

@register_tool
def create_bar_chart(file_path: str, x_column: str, y_column: str, output_image_path: str):
    """
    Erstellt ein Balkendiagramm aus einer Excel/CSV-Datei und speichert es als Bild.
    """
    try:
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
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"

# ==============================================================================
# --- Kategorie: Web-Suche ---
# ==============================================================================

@register_tool
def google_search(query: str, num_results: int = 5) -> list:
    """
    Führt eine Google-Suche durch und gibt die Top-Ergebnisse zurück.
    """
    try:
        return list(search(query, num_results=num_results))
    except Exception as e:
        return f"Fehler bei der Google-Suche: {e}"

# ==============================================================================
# --- Kategorie: Kommunikation ---
# ==============================================================================

@register_tool
def send_email(to_address: str, subject: str, body: str) -> str:
    """
    Simuliert das Senden einer E-Mail an die angegebene Adresse mit Betreff und Inhalt.
    (Dies ist ein Platzhalter und sendet keine echte E-Mail.)
    """
    return f"Simulierte E-Mail gesendet an: {to_address}\nBetreff: {subject}\nInhalt: {body}"