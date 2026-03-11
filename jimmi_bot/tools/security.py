"""
Security module for validating file paths and enforcing sandbox constraints.
"""

from pathlib import Path
from loguru import logger

# --- Sicherheits-Sandbox-Konfiguration ---
# Alle Dateioperationen sind auf dieses Verzeichnis beschränkt.
SAFE_WORKDIR = Path.home() / ".jimmi_bot" / "workspace"
SAFE_WORKDIR.mkdir(parents=True, exist_ok=True)


def _secure_path(filename: str) -> Path:
    """
    Validiert einen Dateinamen und stellt sicher, dass er sich innerhalb des
    sicheren Arbeitsverzeichnisses befindet. Verhindert Path Traversal.
    """
    if not filename or ".." in filename or filename.startswith("/"):
        raise ValueError(
            f"Ungültiger Dateiname: '{filename}'. Pfad darf nicht absolut sein oder '..' enthalten."
        )
    
    # Erstellt den vollständigen, absoluten Pfad
    abs_path = SAFE_WORKDIR.joinpath(filename).resolve()

    # Stellt sicher, dass der resultierende Pfad immer noch im SAFE_WORKDIR liegt
    if SAFE_WORKDIR not in abs_path.parents and abs_path != SAFE_WORKDIR:
        logger.warning(f"Sicherheitsverletzung: Zugriff auf Pfad außerhalb des Arbeitsbereichs versucht: {filename}")
        raise PermissionError(
            f"Zugriff verweigert: Der Pfad '{filename}' liegt außerhalb des sicheren Arbeitsverzeichnisses."
        )
    
    return abs_path
