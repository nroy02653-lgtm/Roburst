"""
Dataset Registry for managing built-in and user-uploaded datasets.
"""
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from config import DATA_RAW_DIR
from .loaders import load_custom_csv, load_intel_lab_data, load_uci_air_quality
from .preprocessing import clean_sensor_series


class DatasetRegistry:
    """Central registry for dataset discovery, metadata inspection, and series extraction."""

    def __init__(self, raw_dir: Path = DATA_RAW_DIR):
        self.raw_dir = raw_dir

    def list_datasets(self) -> List[Dict[str, Any]]:
        """List all available datasets in the registry."""
        datasets = []

        # 1. UCI Air Quality
        uci_path = self.raw_dir / "uci_air_quality.csv"
        uci_sample_path = self.raw_dir / "uci_air_quality_sample.csv"
        active_uci = uci_path if uci_path.exists() else (uci_sample_path if uci_sample_path.exists() else None)

        datasets.append({
            "id": "uci_air_quality",
            "name": "UCI Air Quality Dataset",
            "source": "https://archive.ics.uci.edu/dataset/360/air+quality",
            "available": active_uci is not None,
            "filepath": str(active_uci) if active_uci else None,
            "is_sample": active_uci == uci_sample_path,
            "description": "Hourly measurements from 5 gas sensors (metal oxide) in an Italian city (March 2004 - Feb 2005).",
        })

        # 2. Intel Berkeley Lab Data
        intel_path = self.raw_dir / "intel_lab_data.txt"
        intel_sample_path = self.raw_dir / "intel_lab_sample.txt"
        active_intel = intel_path if intel_path.exists() else (intel_sample_path if intel_sample_path.exists() else None)

        datasets.append({
            "id": "intel_lab",
            "name": "Intel Berkeley Research Lab Data",
            "source": "https://db.csail.mit.edu/labdata/labdata.html",
            "available": active_intel is not None,
            "filepath": str(active_intel) if active_intel else None,
            "is_sample": active_intel == intel_sample_path,
            "description": "Mica2Dot sensor readings (temperature, humidity, light, voltage) across 54 motes.",
        })

        # 3. User Uploads and other CSV files in raw_dir
        for p in self.raw_dir.glob("*.csv"):
            if p.name not in ["uci_air_quality.csv", "uci_air_quality_sample.csv"]:
                datasets.append({
                    "id": p.stem,
                    "name": f"User Dataset: {p.name}",
                    "source": "User Upload",
                    "available": True,
                    "filepath": str(p),
                    "is_sample": False,
                    "description": f"Custom dataset file {p.name} ({p.stat().st_size / 1024:.1f} KB).",
                })

        return datasets

    def get_dataset_info(self, dataset_id: str) -> Dict[str, Any]:
        """Load dataset metadata and available sensor features."""
        item = next((d for d in self.list_datasets() if d["id"] == dataset_id), None)
        if not item or not item["available"]:
            raise FileNotFoundError(f"Dataset '{dataset_id}' is not available on disk.")

        filepath = Path(item["filepath"])
        if dataset_id == "uci_air_quality":
            df, meta = load_uci_air_quality(filepath)
            meta["id"] = dataset_id
            return meta
        elif dataset_id == "intel_lab":
            df, meta = load_intel_lab_data(filepath)
            meta["id"] = dataset_id
            return meta
        else:
            df, meta = load_custom_csv(filepath)
            meta["id"] = dataset_id
            return meta

    def get_series(
        self,
        dataset_id: str,
        feature_name: str,
        mote_id: Optional[int] = None,
        missing_strategy: str = "drop",
        limit: Optional[int] = None,
    ) -> Tuple[np.ndarray, List[str], Dict[str, Any]]:
        """
        Extract clean numerical series and timestamps for a selected feature.
        """
        item = next((d for d in self.list_datasets() if d["id"] == dataset_id), None)
        if not item or not item["available"]:
            raise FileNotFoundError(f"Dataset '{dataset_id}' is not available on disk.")

        filepath = Path(item["filepath"])

        if dataset_id == "uci_air_quality":
            df, _ = load_uci_air_quality(filepath)
            sentinel = -200.0
            ts_col = df["Timestamp"] if "Timestamp" in df.columns else None
        elif dataset_id == "intel_lab":
            df, _ = load_intel_lab_data(filepath, mote_id=mote_id)
            sentinel = None
            ts_col = df["Timestamp"] if "Timestamp" in df.columns else None
        else:
            df, _ = load_custom_csv(filepath)
            sentinel = None
            ts_col = df["Timestamp"] if "Timestamp" in df.columns else (df.iloc[:, 0] if "time" in df.columns[0].lower() else None)

        if feature_name not in df.columns:
            raise ValueError(f"Feature '{feature_name}' not found in dataset {dataset_id}. Available: {list(df.columns)}")

        raw_series = df[feature_name]
        if limit is not None and limit > 0:
            raw_series = raw_series.iloc[:limit]
            if ts_col is not None:
                ts_col = ts_col.iloc[:limit]

        clean_vals, clean_ts, meta = clean_sensor_series(
            series=raw_series,
            timestamps=ts_col,
            sentinel=sentinel,
            strategy=missing_strategy,
        )

        meta["feature_name"] = feature_name
        meta["dataset_id"] = dataset_id
        if mote_id is not None:
            meta["mote_id"] = mote_id

        return clean_vals, clean_ts, meta
