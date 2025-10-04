import openpyxl

def sum_excel_column(file_path: str, column: str) -> float:
    """Summiert eine Spalte in einer Excel-Datei."""
    workbook = openpyxl.load_workbook(file_path)
    sheet = workbook.active
    total = 0.0
    for cell in sheet[column]:
        if isinstance(cell.value, (int, float)):
            total += cell.value
    return total

# Hier könnten weitere Tools für Word, PDF etc. registriert werden