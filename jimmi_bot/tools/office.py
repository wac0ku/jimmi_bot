"""
Office document interaction tools (Word, Excel, PDF, ICS).
"""

from datetime import datetime, timedelta
import pandas as pd
import docx
import ics
import matplotlib
import matplotlib.pyplot as plt
from PyPDF2 import PdfReader

from jimmi_bot.tools.registry import register_tool
from jimmi_bot.tools.security import _secure_path

matplotlib.use("Agg")  # Non-interactive backend

@register_tool
def sum_excel_column(file_path: str, column: str):
    """
    Summiert eine Spalte in einer Excel-Datei (.xlsx) im sicheren Arbeitsbereich.
    """
    try:
        secure_file = _secure_path(file_path)
        df = pd.read_excel(secure_file)
        return df[column].sum()
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: Excel-Datei nicht gefunden."
    except KeyError:
        return f"Fehler: Spalte '{column}' nicht in der Datei gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


@register_tool
def sort_excel_file(file_path: str, by_column: str, output_path: str):
    """
    Sortiert eine Excel-Datei nach einer Spalte und speichert das Ergebnis im sicheren Arbeitsbereich.
    """
    try:
        secure_input = _secure_path(file_path)
        secure_output = _secure_path(output_path)
        df = pd.read_excel(secure_input)
        df_sorted = df.sort_values(by=by_column)
        df_sorted.to_excel(secure_output, index=False)
        return f"Datei erfolgreich nach '{by_column}' sortiert.\nGespeichert unter: {secure_output.absolute()}"
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


@register_tool
def filter_excel_file(file_path: str, column: str, value: str, output_path: str):
    """
    Filtert eine Excel/CSV-Datei im sicheren Arbeitsbereich und speichert das Ergebnis.
    """
    try:
        secure_input = _secure_path(file_path)
        secure_output = _secure_path(output_path)

        if str(secure_input).endswith(".csv"):
            df = pd.read_csv(secure_input)
        else:
            df = pd.read_excel(secure_input)

        df_filtered = df[df[column].astype(str) == value]

        if str(secure_output).endswith(".csv"):
            df_filtered.to_csv(secure_output, index=False)
        else:
            df_filtered.to_excel(secure_output, index=False)

        return f"Datei erfolgreich nach Spalte '{column}' mit Wert '{value}' gefiltert.\nGespeichert unter: {secure_output.absolute()}"
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: Datei nicht gefunden."
    except KeyError:
        return f"Fehler: Spalte '{column}' nicht in der Datei gefunden."
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"


@register_tool
def read_word_document(file_path: str):
    """
    Liest den gesamten Text aus einem Word-Dokument (.docx) im sicheren Arbeitsbereich.
    """
    try:
        secure_file = _secure_path(file_path)
        doc = docx.Document(secure_file)
        return "\n".join([para.text for para in doc.paragraphs])
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Fehler beim Lesen des Word-Dokuments: {e}"


@register_tool
def read_pdf_document(file_path: str):
    """
    Liest den gesamten Text aus einem PDF-Dokument im sicheren Arbeitsbereich.
    """
    try:
        secure_file = _secure_path(file_path)
        reader = PdfReader(secure_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except FileNotFoundError:
        return "Fehler: PDF-Datei nicht gefunden."
    except Exception as e:
        return f"Fehler beim Lesen des PDF-Dokuments: {e}"


@register_tool
def create_word_document(file_path: str, content: str):
    """
    Erstellt ein neues Word-Dokument (.docx) im sicheren Arbeitsbereich.
    """
    try:
        secure_file = _secure_path(file_path)
        document = docx.Document()
        document.add_paragraph(content)
        document.save(secure_file)
        return f"Word-Dokument erfolgreich erstellt.\nPfad: {secure_file.absolute()}"
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Fehler beim Erstellen des Word-Dokuments: {e}"


@register_tool
def get_upcoming_ics_events(file_path: str, days: int = 7):
    """
    Liest eine iCalendar-Datei (.ics) im sicheren Arbeitsbereich und gibt Termine zurück.
    """
    try:
        secure_file = _secure_path(file_path)
        with open(secure_file, "r", encoding="utf-8") as f:
            cal = ics.Calendar(f.read())

        now = datetime.now().astimezone()
        end_date = now + timedelta(days=days)
        upcoming_events = []

        for event in cal.events:
            if now < event.begin < end_date:
                upcoming_events.append(
                    f"{event.begin.strftime('%Y-%m-%d %H:%M')}: {event.name}"
                )

        return (
            upcoming_events
            if upcoming_events
            else "Keine bevorstehenden Termine gefunden."
        )
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Fehler beim Lesen der Kalenderdatei: {e}"


@register_tool
def create_bar_chart(
    file_path: str, x_column: str, y_column: str, output_image_path: str
):
    """
    Erstellt ein Balkendiagramm aus einer Excel/CSV-Datei und speichert es im sicheren Arbeitsbereich.
    """
    try:
        secure_input = _secure_path(file_path)
        secure_output = _secure_path(output_image_path)

        if str(secure_input).endswith(".csv"):
            df = pd.read_csv(secure_input)
        else:
            df = pd.read_excel(secure_input)

        plt.figure(figsize=(10, 6))
        plt.bar(df[x_column], df[y_column])
        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.title(f"Balkendiagramm: {y_column} vs {x_column}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(secure_output)
        return f"Diagramm erfolgreich gespeichert.\nPfad: {secure_output.absolute()}"
    except (ValueError, PermissionError) as e:
        return f"Sicherheitsfehler: {e}"
    except Exception as e:
        return f"Ein Fehler ist aufgetreten: {e}"
