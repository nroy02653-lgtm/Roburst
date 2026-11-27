"""
Dataset API routes: listing, metadata, preview, and CSV upload.
"""
from pathlib import Path
from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from config import DATA_RAW_DIR
from src.data.dataset_registry import DatasetRegistry
from src.data.validation import validate_file_upload

dataset_bp = Blueprint("dataset_api", __name__, url_prefix="/api/datasets")
registry = DatasetRegistry(DATA_RAW_DIR)


@dataset_bp.route("", methods=["GET"])
def list_datasets():
    """List available datasets."""
    datasets = registry.list_datasets()
    return jsonify({"success": True, "datasets": datasets})


@dataset_bp.route("/<dataset_id>", methods=["GET"])
def get_dataset(dataset_id: str):
    """Get metadata and feature columns for a specific dataset."""
    try:
        meta = registry.get_dataset_info(dataset_id)
        return jsonify({"success": True, "metadata": meta})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 404


@dataset_bp.route("/preview", methods=["POST"])
def preview_dataset():
    """Preview raw dataset features and statistics."""
    payload = request.get_json(silent=True) or {}
    dataset_id = payload.get("dataset_id")
    feature_name = payload.get("feature_name")
    mote_id = payload.get("mote_id")
    limit = int(payload.get("limit", 20))

    if not dataset_id:
        return jsonify({"success": False, "error": "Missing 'dataset_id'"}), 400

    try:
        meta = registry.get_dataset_info(dataset_id)
        # If no feature specified, use first numeric feature
        if not feature_name and meta.get("numeric_features"):
            feature_name = meta["numeric_features"][0]

        vals, ts, series_meta = registry.get_series(
            dataset_id=dataset_id,
            feature_name=feature_name,
            mote_id=int(mote_id) if mote_id else None,
            limit=limit,
        )

        return jsonify({
            "success": True,
            "feature": feature_name,
            "sample_values": [round(float(v), 3) for v in vals[:limit]],
            "sample_timestamps": ts[:limit],
            "series_metadata": series_meta,
            "dataset_metadata": meta,
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@dataset_bp.route("/upload", methods=["POST"])
def upload_dataset():
    """Handle custom CSV sensor data uploads."""
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file part in request"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"success": False, "error": "No selected file"}), 400

    filename = secure_filename(file.filename)
    dest_path = DATA_RAW_DIR / filename
    file.save(dest_path)

    is_valid, msg = validate_file_upload(dest_path)
    if not is_valid:
        dest_path.unlink(missing_ok=True)
        return jsonify({"success": False, "error": msg}), 400

    try:
        meta = registry.get_dataset_info(dest_path.stem)
        return jsonify({
            "success": True,
            "message": f"Successfully loaded {filename}",
            "dataset_id": dest_path.stem,
            "metadata": meta,
        })
    except Exception as e:
        dest_path.unlink(missing_ok=True)
        return jsonify({"success": False, "error": f"Failed to parse uploaded dataset: {str(e)}"}), 400
