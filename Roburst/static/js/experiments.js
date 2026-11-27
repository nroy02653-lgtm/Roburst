/**
 * Experiments and Comparison Controller.
 */

let lastBenchmarkData = null;
let benchmarkPlots = {};
let activeDist = "random";

document.addEventListener("DOMContentLoaded", () => {
  const btnRunBenchmark = document.getElementById("btn-run-benchmark");
  const btnRunWindowStudy = document.getElementById("btn-run-window-study");
  const btnExportCsv = document.getElementById("btn-export-benchmark-csv");

  btnRunBenchmark.addEventListener("click", async () => {
    await runSelectionBenchmark();
  });

  btnRunWindowStudy.addEventListener("click", async () => {
    await runWindowSizeStudy();
  });

  btnExportCsv.addEventListener("click", async () => {
    if (!lastBenchmarkData) return;
    try {
      const res = await fetch("/api/benchmark/export-csv", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ data: lastBenchmarkData }),
      });
      const csvText = await res.text();
      downloadFile(csvText, "selection_algorithm_benchmarks.csv", "text/csv");
    } catch (err) {
      showBanner("Failed to export benchmark CSV: " + err.message, "error");
    }
  });

  // Tab switcher
  document.querySelectorAll(".dist-tab-btn").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      document.querySelectorAll(".dist-tab-btn").forEach((b) => b.classList.remove("active"));
      e.target.classList.add("active");
      activeDist = e.target.getAttribute("data-dist");
      updateBenchmarkPlot();
    });
  });
});

async function runSelectionBenchmark() {
  const distributions = [];
  if (document.getElementById("dist-random").checked) distributions.push("random");
  if (document.getElementById("dist-sorted").checked) distributions.push("sorted");
  if (document.getElementById("dist-reverse").checked) distributions.push("reverse_sorted");
  if (document.getElementById("dist-duplicate").checked) distributions.push("duplicate_heavy");

  if (distributions.length === 0) {
    showBanner("Please select at least one distribution.", "error");
    return;
  }

  const payload = {
    sizes: [100, 500, 1000, 5000, 10000, 20000],
    distributions: distributions,
    algorithms: ["Sort-Select", "Randomized-Select", "Median-of-Medians"],
    repetitions: 4,
  };

  showBanner("Running micro-benchmarks with high-resolution CPU timing...", "info");

  try {
    const res = await fetchJSON("/api/benchmark/run", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    hideBanner();
    lastBenchmarkData = res.data;
    benchmarkPlots = res.plots_svg || {};

    renderBenchmarkResults(res);
  } catch (err) {
    showBanner(err.message, "error");
  }
}

function renderBenchmarkResults(res) {
  // Show tabs
  const tabs = document.getElementById("dist-tabs");
  tabs.style.display = "flex";

  // Render plot for active distribution
  updateBenchmarkPlot();

  // Render Crossover notes
  const crossoverBox = document.getElementById("crossover-box");
  const notesList = document.getElementById("crossover-notes");
  notesList.innerHTML = "";
  let hasNotes = false;

  Object.entries(res.crossovers || {}).forEach(([dist, notes]) => {
    notes.forEach((note) => {
      hasNotes = true;
      const li = document.createElement("li");
      li.innerHTML = `<strong>${dist.replace('_', ' ').toUpperCase()}</strong>: ${note}`;
      notesList.appendChild(li);
    });
  });

  if (hasNotes) {
    crossoverBox.style.display = "block";
  }

  // Render Table
  const tbody = document.getElementById("benchmark-table-body");
  tbody.innerHTML = "";

  Object.entries(res.data).forEach(([dist, algos]) => {
    Object.entries(algos).forEach(([algo, records]) => {
      records.forEach((r) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${dist}</td>
          <td><strong>${algo}</strong></td>
          <td>${r.n.toLocaleString()}</td>
          <td>${r.mean_ms.toFixed(4)}</td>
          <td>${r.median_ms.toFixed(4)}</td>
          <td>${r.stdev_ms.toFixed(4)}</td>
        `;
        tbody.appendChild(tr);
      });
    });
  });

  document.getElementById("benchmark-table-wrapper").style.display = "block";
  document.getElementById("btn-export-benchmark-csv").style.display = "inline-block";
}

function updateBenchmarkPlot() {
  const container = document.getElementById("benchmark-chart-container");
  if (benchmarkPlots[activeDist]) {
    container.innerHTML = benchmarkPlots[activeDist];
  } else {
    const firstAvailable = Object.keys(benchmarkPlots)[0];
    if (firstAvailable) {
      container.innerHTML = benchmarkPlots[firstAvailable];
    }
  }
}

async function runWindowSizeStudy() {
  showBanner("Evaluating sliding window trade-offs across w in [3, 5, 11, 21, 31, 51]...", "info");

  try {
    const res = await fetchJSON("/api/benchmark/window-study", {
      method: "POST",
      body: JSON.stringify({
        window_sizes: [3, 5, 11, 21, 31, 51],
        fault_type: "impulse",
        fault_params: { fault_rate: 0.05, magnitude_factor: 6.0, seed: 42 },
      }),
    });

    hideBanner();

    // Render Plot
    const chartBox = document.getElementById("window-chart-container");
    chartBox.innerHTML = res.plot_svg;

    // Render Table
    const tbody = document.getElementById("window-table-body");
    tbody.innerHTML = "";

    res.results.forEach((r) => {
      const advantage = (r.mean_mae / Math.max(0.0001, r.median_mae)).toFixed(1);
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><strong>w = ${r.window_size}</strong></td>
        <td>${r.median_mae.toFixed(4)}</td>
        <td>${r.mean_mae.toFixed(4)}</td>
        <td>${advantage}x lower error</td>
        <td>${r.latency_per_update_us.toFixed(3)} μs</td>
      `;
      tbody.appendChild(tr);
    });

    document.getElementById("window-table-wrapper").style.display = "block";
  } catch (err) {
    showBanner(err.message, "error");
  }
}
