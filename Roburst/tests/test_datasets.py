from pathlib import Path
import pytest
from src.data.loaders import load_uci_air_quality, load_intel_lab_data, load_custom_csv
from src.data.preprocessing import clean_sensor_series
from src.data.dataset_registry import DatasetRegistry
from config import DATA_RAW_DIR


def test_dataset_registry_listing():
    registry = DatasetRegistry(DATA_RAW_DIR)
    datasets = registry.list_datasets()
    assert len(datasets) >= 2
    uci = next(d for d in datasets if d["id"] == "uci_air_quality")
    intel = next(d for d in datasets if d["id"] == "intel_lab")
    assert uci["available"] is True
    assert intel["available"] is True


def test_uci_air_quality_loader():
    filepath = DATA_RAW_DIR / "uci_air_quality_sample.csv"
    df, meta = load_uci_air_quality(filepath)
    assert len(df) == 1000
    assert "T" in meta["numeric_features"]
    assert "CO(GT)" in meta["numeric_features"]
    assert "PT08.S1(CO)" in meta["numeric_features"]
    assert meta["sentinel_value"] == -200.0


def test_intel_lab_loader():
    filepath = DATA_RAW_DIR / "intel_lab_sample.txt"
    df, meta = load_intel_lab_data(filepath, mote_id=1)
    assert len(df) > 0
    assert meta["selected_mote"] == 1
    assert "temperature" in meta["numeric_features"]
    assert "humidity" in meta["numeric_features"]


def test_missing_value_strategies():
    raw = [10.0, -200.0, 14.0, -200.0, 18.0]

    # Drop strategy
    clean_drop, _, meta_drop = clean_sensor_series(raw, sentinel=-200.0, strategy="drop")
    assert list(clean_drop) == [10.0, 14.0, 18.0]
    assert meta_drop["missing_records"] == 2
    assert meta_drop["usable_records"] == 3

    # Interpolate strategy
    clean_interp, _, meta_interp = clean_sensor_series(raw, sentinel=-200.0, strategy="interpolate")
    assert len(clean_interp) == 5
    assert clean_interp[1] == 12.0
    assert clean_interp[3] == 16.0


def test_dataset_registry_get_series():
    registry = DatasetRegistry(DATA_RAW_DIR)
    vals, ts, meta = registry.get_series("uci_air_quality", "T", missing_strategy="drop")
    assert len(vals) > 0
    assert len(ts) == len(vals)
    assert meta["feature_name"] == "T"
