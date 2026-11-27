"""
Monochrome Plot Generator implementing the Adcker Editorial Brutalist Design Language.
Strict palette: Bone Canvas (#efedea), Ink Black (#191919), Stone Veil (#e3e1de).
Zero chromatic accents. Lines differentiated via linestyles and markers.
"""
import io
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import numpy as np

from config import Config, PLOTS_DIR

COLOR_INK = Config.COLOR_INK_BLACK      # #191919
COLOR_BONE = Config.COLOR_BONE_CANVAS   # #efedea
COLOR_STONE = Config.COLOR_STONE_VEIL   # #e3e1de


def _apply_adcker_theme(fig, ax):
    """Apply strict monochrome brutalist theme to figure and axis."""
    fig.patch.set_facecolor(COLOR_BONE)
    ax.set_facecolor(COLOR_BONE)

    # Spines
    for spine in ax.spines.values():
        spine.set_color(COLOR_INK)
        spine.set_linewidth(1.2)

    # Ticks and labels
    ax.tick_params(colors=COLOR_INK, which="both", labelsize=9, width=1.0)
    ax.xaxis.label.set_color(COLOR_INK)
    ax.xaxis.label.set_fontsize(11)
    ax.yaxis.label.set_color(COLOR_INK)
    ax.yaxis.label.set_fontsize(11)
    ax.title.set_color(COLOR_INK)
    ax.title.set_fontsize(13)
    ax.title.set_fontweight("bold")

    # Subtle monochrome grid
    ax.grid(True, linestyle="--", linewidth=0.8, color=COLOR_STONE, alpha=0.9)


def plot_runtime_vs_n(
    benchmark_data: Dict[str, List[Dict[str, Any]]],
    distribution_name: str,
    log_scale: bool = True,
    save_filename: Optional[str] = None,
) -> str:
    """
    Generate monochrome runtime vs input size plot for selection algorithms.
    Returns SVG string.
    """
    fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=100)
    _apply_adcker_theme(fig, ax)

    style_map = {
        "Sort-Select": {"linestyle": "-", "marker": "o", "label": "Sort-then-Pick (O(n log n))"},
        "Randomized-Select": {"linestyle": "--", "marker": "s", "label": "Randomized Quickselect (Exp. O(n))"},
        "Median-of-Medians": {"linestyle": ":", "marker": "^", "label": "Median-of-Medians (Worst O(n))"},
    }

    for algo_name, records in benchmark_data.items():
        if not records:
            continue
        st = style_map.get(algo_name, {"linestyle": "-.", "marker": "x", "label": algo_name})
        xs = [r["n"] for r in records]
        ys = [r["mean_ms"] for r in records]

        ax.plot(
            xs,
            ys,
            color=COLOR_INK,
            linestyle=st["linestyle"],
            marker=st["marker"],
            linewidth=1.5,
            markersize=5,
            label=st["label"],
        )

    ax.set_xlabel("Input Size (n)")
    ax.set_ylabel("Execution Time (milliseconds)")
    ax.set_title(f"Selection Algorithm Runtime — {distribution_name.replace('_', ' ').title()} Distribution")

    if log_scale:
        ax.set_xscale("log")
        ax.set_yscale("log")

    legend = ax.legend(
        facecolor=COLOR_BONE,
        edgecolor=COLOR_INK,
        fontsize=9,
        framealpha=1.0,
        fancybox=False,
    )
    for text in legend.get_texts():
        text.set_color(COLOR_INK)

    fig.tight_layout()

    # Save to file if specified
    if save_filename:
        out_path = PLOTS_DIR / save_filename
        fig.savefig(out_path, facecolor=fig.get_facecolor(), bbox_inches="tight")

    # Render SVG string
    buf = io.StringIO()
    fig.savefig(buf, format="svg", facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def plot_sensor_stream_filtering(
    timestamps: Sequence[Any],
    clean_series: Sequence[float],
    corrupted_series: Sequence[float],
    median_filtered: Sequence[float],
    mean_filtered: Sequence[float],
    fault_mask: Sequence[bool],
    window_size: int,
    save_filename: Optional[str] = None,
) -> str:
    """
    Generate monochrome comparative chart of original, corrupted, median-filtered,
    and mean-filtered sensor readings. Returns SVG string.
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.0), sharex=True, dpi=100)
    _apply_adcker_theme(fig, ax1)
    _apply_adcker_theme(fig, ax2)

    n = len(corrupted_series)
    xs = np.arange(n)

    # Subplot 1: Stream inputs (Clean vs Corrupted with Outliers)
    ax1.plot(xs, clean_series, color=COLOR_INK, linestyle="-", linewidth=1.0, alpha=0.5, label="Clean Baseline")
    ax1.plot(xs, corrupted_series, color=COLOR_INK, linestyle=":", linewidth=1.2, label="Corrupted Stream (with faults)")

    # Highlight fault locations with subtle vertical lines
    fault_indices = np.where(fault_mask)[0]
    for idx in fault_indices[:40]:  # limit for readability
        ax1.axvline(x=idx, color=COLOR_STONE, linestyle="-", linewidth=1.0, alpha=0.8)

    ax1.set_ylabel("Sensor Reading")
    ax1.set_title(f"Sensor Stream: Clean vs Artificially Injected Faults (Window w={window_size})")
    leg1 = ax1.legend(facecolor=COLOR_BONE, edgecolor=COLOR_INK, fontsize=8, fancybox=False)
    for text in leg1.get_texts():
        text.set_color(COLOR_INK)

    # Subplot 2: Filter Outputs (Median Filter vs Mean Filter)
    filter_start = window_size - 1
    xs_filtered = np.arange(filter_start, filter_start + len(median_filtered))

    ax2.plot(xs_filtered, median_filtered, color=COLOR_INK, linestyle="-", linewidth=1.8, label="Median Filter (Two-Heap, 50% breakdown)")
    ax2.plot(xs_filtered, mean_filtered, color=COLOR_INK, linestyle="--", linewidth=1.2, label="Mean Filter (Running Average, 0% breakdown)")

    ax2.set_xlabel("Sample Step / Time Index")
    ax2.set_ylabel("Filtered Reading")
    ax2.set_title("Filtering Resilience: Median vs Mean Suppression of Outliers")
    leg2 = ax2.legend(facecolor=COLOR_BONE, edgecolor=COLOR_INK, fontsize=8, fancybox=False)
    for text in leg2.get_texts():
        text.set_color(COLOR_INK)

    fig.tight_layout()

    if save_filename:
        out_path = PLOTS_DIR / save_filename
        fig.savefig(out_path, facecolor=fig.get_facecolor(), bbox_inches="tight")

    buf = io.StringIO()
    fig.savefig(buf, format="svg", facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def plot_window_size_study(
    window_sizes: Sequence[int],
    median_maes: Sequence[float],
    mean_maes: Sequence[float],
    latencies_us: Sequence[float],
    save_filename: Optional[str] = None,
) -> str:
    """
    Generate monochrome chart for window size sweep: Error (MAE) and Update Latency.
    Returns SVG string.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=100)
    _apply_adcker_theme(fig, ax1)
    _apply_adcker_theme(fig, ax2)

    # Panel 1: MAE vs Window Size
    ax1.plot(window_sizes, median_maes, color=COLOR_INK, linestyle="-", marker="o", linewidth=1.5, label="Median Filter MAE")
    ax1.plot(window_sizes, mean_maes, color=COLOR_INK, linestyle="--", marker="s", linewidth=1.5, label="Mean Filter MAE")
    ax1.set_xlabel("Window Size (w)")
    ax1.set_ylabel("Mean Absolute Error (MAE)")
    ax1.set_title("Filter Accuracy vs Window Size")
    leg1 = ax1.legend(facecolor=COLOR_BONE, edgecolor=COLOR_INK, fontsize=8, fancybox=False)
    for t in leg1.get_texts():
        t.set_color(COLOR_INK)

    # Panel 2: Update Latency vs Window Size (O(log w))
    ax2.plot(window_sizes, latencies_us, color=COLOR_INK, linestyle="-.", marker="^", linewidth=1.5, label="Median Update (μs)")
    ax2.set_xlabel("Window Size (w)")
    ax2.set_ylabel("Latency per Update (microseconds)")
    ax2.set_title("Computational Cost (O(log w))")
    leg2 = ax2.legend(facecolor=COLOR_BONE, edgecolor=COLOR_INK, fontsize=8, fancybox=False)
    for t in leg2.get_texts():
        t.set_color(COLOR_INK)

    fig.tight_layout()

    if save_filename:
        out_path = PLOTS_DIR / save_filename
        fig.savefig(out_path, facecolor=fig.get_facecolor(), bbox_inches="tight")

    buf = io.StringIO()
    fig.savefig(buf, format="svg", facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()
