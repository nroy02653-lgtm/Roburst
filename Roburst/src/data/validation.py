"""
Validation utilities for dataset files and columns.
"""
from pathlib import Path
from typing import Optional, Tuple
import pandas as pd


class ValidationError(Exception):
    """Raised when an uploaded dataset or parameter is invalid."""
    pass


def validate_file_upload(filepath: Path, max_bytes: int = 16 * 1024 * 1024) -> Tuple[bool, str]:
    """Validate uploaded file existence, format, and size."""
    if not filepath.exists():
        return False, "File does not exist on disk."

    size = filepath.stat().st_size
    if size == 0:
        return False, "File is empty (0 bytes)."
    if size > max_bytes:
        return False, f"File size ({size / 1024 / 1024:.2f} MB) exceeds maximum allowed size ({max_bytes / 1024 / 1024} MB)."

    allowed_exts = {".csv", ".txt", ".tsv", ".dat"}
    if filepath.suffix.lower() not in allowed_exts:
        return False, f"Unsupported file extension '{filepath.suffix}'. Allowed: {', '.join(allowed_exts)}"

    return True, "Valid file"


def validate_sensor_column(df: pd.DataFrame, column_name: str) -> Tuple[bool, str]:
    """Ensure column exists and contains numeric values."""
    if column_name not in df.columns:
        return False, f"Column '{column_name}' not found in dataset."

    non_null = df[column_name].dropna()
    if len(non_null) == 0:
        return False, f"Column '{column_name}' contains no non-null values."

    try:
        pd.to_numeric(non_null, errors="raise")
    except Exception as e:
        return False, f"Column '{column_name}' contains non-numeric data: {str(e)}"

    return True, "Valid numeric column"
