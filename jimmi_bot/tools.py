import openpyxl
import docx
from pypdf import PdfReader

# --- Excel Tools ---

def excel_sum_column(file_path: str, column: str) -> float:
    """Sums a numerical column in an Excel file (.xlsx) and returns the total."""
    workbook = openpyxl.load_workbook(file_path)
    sheet = workbook.active
    total = 0.0
    for cell in sheet[column]:
        if isinstance(cell.value, (int, float)):
            total += cell.value
    return total

def excel_sort_column(file_path: str, column: str, ascending: bool = True):
    """Sorts an Excel sheet based on a specific column."""
    # Note: This is a simplified example. Real-world sorting is more complex.
    # For this example, we'll just demonstrate reading and we'll let the LLM generate a script for this.
    pass # Placeholder for LLM to generate code for.

# --- Word Tools ---

def word_extract_text(file_path: str) -> str:
    """Extracts all text from a Word document (.docx)."""
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])

# --- PDF Tools ---

def pdf_extract_text(file_path: str) -> str:
    """Extracts all text from a PDF document."""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

# --- Tool Registry ---

AVAILABLE_TOOLS = {
    "excel_sum_column": excel_sum_column,
    "word_extract_text": word_extract_text,
    "pdf_extract_text": pdf_extract_text,
}

def get_tool_definitions() -> str:
    """Returns a string describing the available tools for the LLM prompt."""
    return """
    Available Python functions:
    - `excel_sum_column(file_path: str, column: str) -> float`: Sums a numerical column in an Excel file.
    - `word_extract_text(file_path: str) -> str`: Extracts all text from a Word document.
    - `pdf_extract_text(file_path: str) -> str`: Extracts all text from a PDF document.
    """
