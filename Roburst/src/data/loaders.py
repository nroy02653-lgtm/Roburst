"""
Dataset Loaders for UCI Air Quality, Intel Berkeley Lab, and Custom CSVs.
"""
import csv
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd


def load_uci_air_quality(
    filepath: Path,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Load UCI Air Quality dataset.
    The official UCI Air Quality CSV is typically separated by semicolons ';'
    and uses comma ',' as decimal separators, with missing values encoded as -200.
    """
    if not filepath.exists():
        raise FileNotFoundError(f"UCI Air Quality file not found: {filepath}")

    # Inspect first few lines to determine delimiter
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        sample = "".join([f.readline() for _ in range(5)])

    delimiter = ";" if ";" in sample else ","

    try:
        df = pd.read_csv(
            filepath,
            sep=delimiter,
            decimal=",",
            na_values=["-200", -200, "-200.0", -200.0, ""],
            encoding="utf-8",
        )
    except Exception:
        # Fallback to standard comma
        df = pd.read_csv(
            filepath,
            sep=delimiter,
            na_values=["-200", -200, "-200.0", -200.0, ""],
            encoding="utf-8",
        )

    # Drop trailing empty unnamed columns if any
    df = df.loc[:, ~df.columns.str.contains(r"^Unnamed")]

    # Combine Date and Time into Timestamp if present
    if "Date" in df.columns and "Time" in df.columns:
        date_series = df["Date"].astype(str).str.strip()
        time_series = df["Time"].astype(str).str.strip().str.replace(".", ":")
        df["Timestamp"] = date_series + " " + time_series

    # Identify numeric sensor attributes
    numeric_cols = [
        c for c in df.columns
        if c not in ["Date", "Time", "Timestamp"]
        and pd.to_numeric(df[c], errors="coerce").notna().sum() > 0
    ]

    metadata = {
        "dataset_name": "UCI Air Quality",
        "total_rows": len(df),
        "columns": list(df.columns),
        "numeric_features": numeric_cols,
        "delimiter": delimiter,
        "sentinel_value": -200.0,
    }

    return df, metadata


def load_intel_lab_data(
    filepath: Path,
    mote_id: Optional[int] = None,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Load Intel Berkeley Research Lab sensor data.
    Columns: date, time, epoch, moteid, temperature, humidity, light, voltage
    """
    if not filepath.exists():
        raise FileNotFoundError(f"Intel Lab data file not found: {filepath}")

    cols = ["date", "time", "epoch", "moteid", "temperature", "humidity", "light", "voltage"]

    # Parse whitespace/tab delimited
    df = pd.read_csv(
        filepath,
        sep=r"\s+",
        names=cols,
        header=None if "temperature" not in str(filepath).lower() else "infer",
        on_bad_lines="skip",
        encoding="utf-8",
    )

    # If first row contains column headers, adjust
    if str(df.iloc[0]["moteid"]).strip().lower() == "moteid":
        df.columns = df.iloc[0]
        df = df[1:].reset_index(drop=True)

    # Ensure numeric columns
    for col in ["epoch", "moteid", "temperature", "humidity", "light", "voltage"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Combine date and time
    if "date" in df.columns and "time" in df.columns:
        df["Timestamp"] = df["date"].astype(str) + " " + df["time"].astype(str)

    available_motes = sorted([int(m) for m in df["moteid"].dropna().unique() if int(m) > 0])

    if mote_id is not None:
        df = df[df["moteid"] == mote_id].copy()

    # Drop rows where measurement features are empty
    df = df.dropna(subset=["temperature"]).reset_index(drop=True)

    numeric_features = ["temperature", "humidity", "light", "voltage"]
    numeric_features = [f for f in numeric_features if f in df.columns]

    metadata = {
        "dataset_name": "Intel Berkeley Research Lab",
        "total_rows": len(df),
        "available_motes": available_motes,
        "selected_mote": mote_id,
        "numeric_features": numeric_features,
    }

    return df, metadata


def load_custom_csv(
    filepath: Path,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Load arbitrary user-uploaded CSV/TSV."""
    if not filepath.exists():
        raise FileNotFoundError(f"Custom CSV file not found: {filepath}")

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        sample = "".join([f.readline() for _ in range(5)])

    try:
        delimiter = csv.Sniffer().sniff(sample).delimiter
    except Exception:
        delimiter = ";" if ";" in sample else ("," if "," in sample else "\t")

    df = pd.read_csv(filepath, sep=delimiter, on_bad_lines="skip", encoding="utf-8")
    df = df.loc[:, ~df.columns.str.contains(r"^Unnamed")]

    numeric_cols = []
    for c in df.columns:
        converted = pd.to_numeric(df[c], errors="coerce")
        if converted.notna().sum() > 0:
            df[c] = converted
            numeric_cols.append(c)

    metadata = {
        "dataset_name": filepath.stem,
        "total_rows": len(df),
        "columns": list(df.columns),
        "numeric_features": numeric_cols,
        "delimiter": delimiter,
    }

    return df, metadata
