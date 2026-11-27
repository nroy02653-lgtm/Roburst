"""
Benchmark and Parameter Sweeps API routes.
"""
import io
import csv
import json
from flask import Blueprint, jsonify, request, Response

from config import DATA_RAW_DIR
from src.data.dataset_registry import DatasetRegistry
from src.experiments.benchmarking import benchmark_selection_algorithms
from src.experiments.experiment_runner import run_window_size_study
from src.visualization.plot_generator import plot_runtime_vs_n

experiment_bp = Blueprint("experiment_api", __name__, url_prefix="/api/benchmark")
registry = DatasetRegistry(DATA_RAW_DIR)


@experiment_bp.route("/run", methods=["POST"])
def run_benchmark():
    """
    Run selection algorithm runtime benchmark across input sizes and distributions.
    """
    payload = request.get_json(silent=True) or {}
    sizes = payload.get("sizes", [100, 500, 1000, 5000, 10000])
    distributions = payload.get("distributions", ["random", "sorted", "reverse_sorted", "duplicate_heavy"])
    algorithms = payload.get("algorithms", ["Sort-Select", "Randomized-Select", "Median-of-Medians"])
    repetitions = int(payload.get("repetitions", 5))

    try:
        results = benchmark_selection_algorithms(
            sizes=[int(s) for s in sizes],
            distributions=distributions,
            algorithms=algorithms,
            repetitions=repetitions,
        )

        # Generate plots for each distribution
        plots = {}
        for dist in distributions:
            dist_data = results["data"].get(dist, {})
            plots[dist] = plot_runtime_vs_n(dist_data, distribution_name=dist)

        results["success"] = True
        results["plots_svg"] = plots
        return jsonify(results)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@experiment_bp.route("/export-csv", methods=["POST"])
def export_benchmark_csv():
    """Export benchmark data as CSV."""
    payload = request.get_json(silent=True) or {}
    data = payload.get("data", {})

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Distribution", "Algorithm", "n", "Mean_Time_ms", "Median_Time_ms", "Min_Time_ms", "Max_Time_ms", "StdDev_ms"])

    for dist, algos in data.items():
        for algo_name, records in algos.items():
            for r in records:
                writer.writerow([
                    dist,
                    algo_name,
                    r.get("n"),
                    r.get("mean_ms"),
                    r.get("median_ms"),
                    r.get("min_ms"),
                    r.get("max_ms"),
                    r.get("stdev_ms"),
                ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=selection_benchmarks.csv"},
    )


@experiment_bp.route("/window-study", methods=["POST"])
def window_study():
    """Run window size sensitivity study."""
    payload = request.get_json(silent=True) or {}
    dataset_id = payload.get("dataset_id", "uci_air_quality")
    feature_name = payload.get("feature_name", "T")
    window_sizes = payload.get("window_sizes", [3, 5, 11, 21, 31, 51])
    fault_type = payload.get("fault_type", "impulse")
    fault_params = payload.get("fault_params", {"fault_rate": 0.05, "magnitude_factor": 5.0})

    try:
        vals, _, _ = registry.get_series(dataset_id=dataset_id, feature_name=feature_name, limit=400)
        study_res = run_window_size_study(
            clean_series=vals,
            window_sizes=[int(w) for w in window_sizes],
            fault_type=fault_type,
            fault_params=fault_params,
        )
        study_res["success"] = True
        return jsonify(study_res)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@experiment_bp.route("/export-config", methods=["POST"])
def export_config():
    """Export experiment configuration and metadata as JSON."""
    payload = request.get_json(silent=True) or {}
    return Response(
        json.dumps(payload, indent=2),
        mimetype="application/json",
        headers={"Content-Disposition": "attachment;filename=experiment_config.json"},
    )
