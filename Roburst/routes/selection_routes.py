"""
Selection Algorithm Laboratory API routes.
"""
import io
import csv
from flask import Blueprint, jsonify, request, Response

from config import DATA_RAW_DIR
from src.data.dataset_registry import DatasetRegistry
from src.experiments.experiment_runner import run_static_selection_experiment

selection_bp = Blueprint("selection_api", __name__, url_prefix="/api/selection")
registry = DatasetRegistry(DATA_RAW_DIR)


@selection_bp.route("/run", methods=["POST"])
def run_selection():
    """
    Run selected algorithms on chosen sensor feature.
    """
    payload = request.get_json(silent=True) or {}
    dataset_id = payload.get("dataset_id")
    feature_name = payload.get("feature_name")
    mote_id = payload.get("mote_id")
    missing_strategy = payload.get("missing_strategy", "drop")
    k_input = payload.get("k")
    is_median = payload.get("is_median", False)
    algorithms = payload.get("algorithms", ["Sort-Select", "Randomized-Select", "Median-of-Medians"])
    limit = payload.get("limit")

    if not dataset_id or not feature_name:
        return jsonify({"success": False, "error": "dataset_id and feature_name are required."}), 400

    try:
        vals, _, meta = registry.get_series(
            dataset_id=dataset_id,
            feature_name=feature_name,
            mote_id=int(mote_id) if mote_id else None,
            missing_strategy=missing_strategy,
            limit=int(limit) if limit else None,
        )

        n = len(vals)
        if n == 0:
            return jsonify({"success": False, "error": "Selected feature has 0 usable readings."}), 400

        if is_median or k_input is None:
            k = (n + 1) // 2
        else:
            k = int(k_input)
            if not 1 <= k <= n:
                return jsonify({"success": False, "error": f"k must be between 1 and {n}, got {k}."}), 400

        result = run_static_selection_experiment(
            data=vals,
            k=k,
            algorithms=algorithms,
        )

        result["success"] = True
        result["dataset_id"] = dataset_id
        result["feature_name"] = feature_name
        result["missing_strategy"] = missing_strategy

        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@selection_bp.route("/export", methods=["POST"])
def export_selection():
    """Export selection results as CSV."""
    payload = request.get_json(silent=True) or {}
    results = payload.get("results", [])

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Algorithm", "Selected_Value", "Execution_Time_ms", "k", "n"])

    for r in results:
        writer.writerow([r.get("algorithm"), r.get("value"), r.get("time_ms"), r.get("k"), r.get("n")])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=selection_results.csv"},
    )
