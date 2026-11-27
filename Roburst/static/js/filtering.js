/**
 * Sliding Window Sensor Analysis Controller.
 */

let lastStreamMetrics = null;

document.addEventListener("DOMContentLoaded", async () => {
  await loadFilterDatasets();

  const datasetSelect = document.getElementById("filter-dataset-select");
  const form = document.getElementById("filtering-form");
  const faultTypeSelect = document.getElementById("fault-type-select");
  const exportBtn = document.getElementById("btn-export-filter");

  datasetSelect.addEventListener("change", async (e) => {
    await onFilterDatasetChange(e.target.value);
  });

  faultTypeSelect.addEventListener("change", (e) => {
    const isNone = e.target.value === "none";
    document.getElementById("group-fault-rate").style.display = isNone ? "none" : "block";
    document.getElementById("group-magnitude").style.display = isNone ? "none" : "block";
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    await runStreamFilter();
  });

  exportBtn.addEventListener("click", async () => {
    if (!lastStreamMetrics) return;
    try {
      const res = await fetch("/api/stream/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ metrics: lastStreamMetrics }),
      });
      const csvText = await res.text();
      downloadFile(csvText, "filter_accuracy_comparison.csv", "text/csv");
    } catch (err) {
      showBanner("Failed to export: " + err.message, "error");
    }
  });
});

async function loadFilterDatasets() {
  try {
    const res = await fetchJSON("/api/datasets");
    const select = document.getElementById("filter-dataset-select");
    select.innerHTML = "";

    (res.datasets || []).forEach((d) => {
      if (d.available) {
        const opt = document.createElement("option");
        opt.value = d.id;
        opt.textContent = `${d.name} ${d.is_sample ? "(Sample)" : ""}`;
        select.appendChild(opt);
      }
    });

    const first = (res.datasets || []).find((d) => d.available);
    if (first) {
      select.value = first.id;
      await onFilterDatasetChange(first.id);
    }
  } catch (err) {
    showBanner("Failed to load dataset list: " + err.message, "error");
  }
}

async function onFilterDatasetChange(datasetId) {
  if (!datasetId) return;

  const moteGroup = document.getElementById("filter-mote-group");
  const featureSelect = document.getElementById("filter-feature-select");

  if (datasetId === "intel_lab") {
    moteGroup.style.display = "block";
  } else {
    moteGroup.style.display = "none";
  }

  try {
    const res = await fetchJSON(`/api/datasets/${datasetId}`);
    featureSelect.innerHTML = "";
    (res.metadata.numeric_features || []).forEach((feat) => {
      const opt = document.createElement("option");
      opt.value = feat;
      opt.textContent = feat;
      featureSelect.appendChild(opt);
    });
  } catch (err) {
    showBanner("Failed to inspect dataset: " + err.message, "error");
  }
}

async function runStreamFilter() {
  const datasetId = document.getElementById("filter-dataset-select").value;
  const featureName = document.getElementById("filter-feature-select").value;
  const moteSelect = document.getElementById("filter-mote-select");
  const moteId = datasetId === "intel_lab" ? moteSelect.value : null;
  const windowSize = parseInt(document.getElementById("window-size-input").value, 10);
  const faultType = document.getElementById("fault-type-select").value;
  const faultRate = parseFloat(document.getElementById("fault-rate-input").value) / 100.0;
  const magnitude = parseFloat(document.getElementById("magnitude-input").value);
  const seed = parseInt(document.getElementById("seed-input").value, 10);

  const payload = {
    dataset_id: datasetId,
    feature_name: featureName,
    mote_id: moteId,
    window_size: windowSize,
    fault_type: faultType,
    fault_params: {
      fault_rate: faultRate,
      magnitude_factor: magnitude,
      seed: seed,
    },
    limit: 400,
  };

  const statusEl = document.getElementById("filter-status");
  statusEl.textContent = "Filtering stream... [two-heap running median]";
  showBanner("Simulating sensor stream and computing sliding window medians...", "info");

  try {
    const res = await fetchJSON("/api/stream/run", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    hideBanner();
    statusEl.textContent = "Completed in " + (res.median_filter.time_ms + res.mean_filter.time_ms).toFixed(2) + " ms";
    renderStreamResults(res);
  } catch (err) {
    statusEl.textContent = "Error";
    showBanner(err.message, "error");
  }
}

function renderStreamResults(res) {
  lastStreamMetrics = res;

  const medMetrics = res.median_filter.metrics || {};
  const meanMetrics = res.mean_filter.metrics || {};

  document.getElementById("val-med-mae").textContent = medMetrics.mae?.toFixed(3) ?? "0.000";
  document.getElementById("val-mean-mae").textContent = meanMetrics.mae?.toFixed(3) ?? "0.000";
  document.getElementById("val-med-rmse").textContent = medMetrics.rmse?.toFixed(3) ?? "0.000";
  document.getElementById("val-fault-count").textContent = res.fault_metadata.fault_count ?? 0;

  // Dual Heap state
  const w = res.window_size;
  const lowerSize = Math.ceil(w / 2);
  const upperSize = Math.floor(w / 2);

  document.getElementById("heap-active").textContent = w;
  document.getElementById("heap-lower").textContent = `${lowerSize} items`;
  document.getElementById("heap-upper").textContent = `${upperSize} items`;
  document.getElementById("heap-stale").textContent = `Bounded (O(${w}))`;

  // Plot SVG
  const container = document.getElementById("stream-chart-container");
  if (res.plot_svg) {
    container.innerHTML = res.plot_svg;
  }

  document.getElementById("btn-export-filter").style.display = "inline-block";
}
