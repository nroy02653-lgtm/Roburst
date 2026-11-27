"""
Sliding-Window Sensor Streaming API routes.
"""
import io
import csv
from flask import Blueprint, jsonify, request, Response

from config import DATA_RAW_DIR
from src.data.dataset_registry import DatasetRegistry
from src.experiments.experiment_runner import run_streaming_filter_pipeline

streaming_bp = Blueprint("streaming_api", __name__, url_prefix="/api/stream")
registry = DatasetRegistry(DATA_RAW_DIR)


@streaming_bp.route("/run", methods=["POST"])
def run_streaming():
    """
    Run continuous sliding-window median vs mean filtering under injected faults.
    """
    payload = request.get_json(silent=True) or {}
    dataset_id = payload.get("dataset_id")
    feature_name = payload.get("feature_name")
    mote_id = payload.get("mote_id")
    missing_strategy = payload.get("missing_strategy", "drop")
    window_size = int(payload.get("window_size", 11))
    fault_type = payload.get("fault_type", "impulse")
    fault_params = payload.get("fault_params", {})
    limit = payload.get("limit", 500)

    if not dataset_id or not feature_name:
        return jsonify({"success": False, "error": "dataset_id and feature_name are required."}), 400

    try:
        vals, ts, meta = registry.get_series(
            dataset_id=dataset_id,
            feature_name=feature_name,
            mote_id=int(mote_id) if mote_id else None,
            missing_strategy=missing_strategy,
            limit=int(limit) if limit else None,
        )

        if len(vals) < window_size:
            return jsonify({
                "success": False,
                "error": f"Dataset series length ({len(vals)}) is smaller than window size ({window_size}).",
            }), 400

        result = run_streaming_filter_pipeline(
            clean_series=vals,
            timestamps=ts,
            window_size=window_size,
            fault_type=fault_type,
            fault_params=fault_params,
            generate_plot=True,
        )

        result["success"] = True
        result["dataset_id"] = dataset_id
        result["feature_name"] = feature_name
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@streaming_bp.route("/export", methods=["POST"])
def export_streaming():
    """Export filtered sensor readings as CSV."""
    payload = request.get_json(silent=True) or {}
    metrics = payload.get("metrics", {})

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Filter", "MAE", "RMSE", "Max_Deviation", "Time_ms"])

    med_metrics = metrics.get("median_filter", {}).get("metrics", {})
    mean_metrics = metrics.get("mean_filter", {}).get("metrics", {})

    writer.writerow([
        "Median Filter",
        med_metrics.get("mae"),
        med_metrics.get("rmse"),
        med_metrics.get("max_dev"),
        metrics.get("median_filter", {}).get("time_ms"),
    ])
    writer.writerow([
        "Mean Filter",
        mean_metrics.get("mae"),
        mean_metrics.get("rmse"),
        mean_metrics.get("max_dev"),
        metrics.get("mean_filter", {}).get("time_ms"),
    ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=filter_accuracy_metrics.csv"},
    )
