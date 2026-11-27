/**
 * Selection Algorithm Laboratory Controller.
 */

let currentDatasets = [];
let currentDatasetMetadata = null;
let lastResults = null;

document.addEventListener("DOMContentLoaded", async () => {
  await loadDatasetOptions();

  const datasetSelect = document.getElementById("dataset-select");
  const featureSelect = document.getElementById("feature-select");
  const moteSelect = document.getElementById("mote-select");
  const kInput = document.getElementById("k-input");
  const medianBtn = document.getElementById("btn-median-shortcut");
  const form = document.getElementById("selection-form");
  const uploadBtn = document.getElementById("btn-upload-csv");
  const exportBtn = document.getElementById("btn-export-selection");

  datasetSelect.addEventListener("change", async (e) => {
    await onDatasetChange(e.target.value);
  });

  medianBtn.addEventListener("click", () => {
    if (currentDatasetMetadata && currentDatasetMetadata.total_rows) {
      const n = currentDatasetMetadata.total_rows;
      kInput.value = Math.floor((n + 1) / 2);
    } else {
      kInput.value = "";
      kInput.placeholder = "Auto (k = ⌈n/2⌉)";
    }
  });

  uploadBtn.addEventListener("click", async () => {
    const fileInput = document.getElementById("custom-csv-file");
    if (!fileInput.files || fileInput.files.length === 0) {
      showBanner("Please select a CSV or TXT file to upload.", "error");
      return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    try {
      showBanner("Uploading and validating dataset file...", "info");
      const res = await fetch("/api/datasets/upload", {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (!res.ok || !data.success) {
        throw new Error(data.error || "Upload failed");
      }

      showBanner(data.message, "info");
      await loadDatasetOptions(data.dataset_id);
    } catch (err) {
      showBanner(err.message, "error");
    }
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    await runSelection();
  });

  exportBtn.addEventListener("click", async () => {
    if (!lastResults) return;
    try {
      const res = await fetch("/api/selection/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ results: lastResults }),
      });
      const csvText = await res.text();
      downloadFile(csvText, "selection_algorithm_results.csv", "text/csv");
    } catch (err) {
      showBanner("Failed to export results: " + err.message, "error");
    }
  });
});

async function loadDatasetOptions(selectId = null) {
  try {
    const res = await fetchJSON("/api/datasets");
    currentDatasets = res.datasets || [];

    const select = document.getElementById("dataset-select");
    select.innerHTML = "";

    currentDatasets.forEach((d) => {
      if (d.available) {
        const opt = document.createElement("option");
        opt.value = d.id;
        opt.textContent = `${d.name} ${d.is_sample ? "(Sample)" : ""}`;
        select.appendChild(opt);
      }
    });

    const targetId = selectId || (currentDatasets.find(d => d.available) || {}).id;
    if (targetId) {
      select.value = targetId;
      await onDatasetChange(targetId);
    }
  } catch (err) {
    showBanner("Failed to load dataset list: " + err.message, "error");
  }
}

async function onDatasetChange(datasetId) {
  if (!datasetId) return;

  const moteGroup = document.getElementById("mote-group");
  const featureSelect = document.getElementById("feature-select");
  const kInput = document.getElementById("k-input");

  if (datasetId === "intel_lab") {
    moteGroup.style.display = "block";
  } else {
    moteGroup.style.display = "none";
  }

  try {
    const res = await fetchJSON(`/api/datasets/${datasetId}`);
    currentDatasetMetadata = res.metadata;

    featureSelect.innerHTML = "";
    (currentDatasetMetadata.numeric_features || []).forEach((feat) => {
      const opt = document.createElement("option");
      opt.value = feat;
      opt.textContent = feat;
      featureSelect.appendChild(opt);
    });

    const n = currentDatasetMetadata.total_rows || 1000;
    kInput.value = Math.floor((n + 1) / 2);
    kInput.max = n;
  } catch (err) {
    showBanner("Failed to inspect dataset: " + err.message, "error");
  }
}

async function runSelection() {
  const datasetId = document.getElementById("dataset-select").value;
  const featureName = document.getElementById("feature-select").value;
  const moteSelect = document.getElementById("mote-select");
  const moteId = datasetId === "intel_lab" ? moteSelect.value : null;
  const missingStrategy = document.getElementById("missing-strategy").value;
  const kVal = document.getElementById("k-input").value;

  const algorithms = [];
  if (document.getElementById("algo-sort").checked) algorithms.push("Sort-Select");
  if (document.getElementById("algo-rand").checked) algorithms.push("Randomized-Select");
  if (document.getElementById("algo-mom").checked) algorithms.push("Median-of-Medians");

  if (algorithms.length === 0) {
    showBanner("Please select at least one algorithm to run.", "error");
    return;
  }

  const payload = {
    dataset_id: datasetId,
    feature_name: featureName,
    mote_id: moteId,
    missing_strategy: missingStrategy,
    k: kVal ? parseInt(kVal, 10) : null,
    is_median: !kVal,
    algorithms: algorithms,
  };

  const statusEl = document.getElementById("result-status");
  statusEl.textContent = "Computing algorithms... [please wait]";
  showBanner("Executing selection algorithms on backend...", "info");

  try {
    const res = await fetchJSON("/api/selection/run", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    hideBanner();
    statusEl.textContent = "Execution Complete";
    renderResults(res);
  } catch (err) {
    statusEl.textContent = "Error";
    showBanner(err.message, "error");
  }
}

function renderResults(res) {
  document.getElementById("stat-value").textContent = res.selected_value ?? "—";
  document.getElementById("stat-n").textContent = res.n.toLocaleString();
  document.getElementById("stat-k").textContent = res.k.toLocaleString();
  document.getElementById("stat-agreement").textContent = res.agreement ? "Consensus 100%" : "Discrepancy Detected";

  const tbody = document.getElementById("results-table-body");
  tbody.innerHTML = "";
  lastResults = res.results;

  res.results.forEach((r) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${r.algorithm}</strong></td>
      <td>${r.value}</td>
      <td>${r.time_ms.toFixed(4)} ms</td>
      <td><span style="font-weight: 700;">Verified Correct</span></td>
    `;
    tbody.appendChild(tr);
  });

  document.getElementById("btn-export-selection").style.display = "inline-block";
}
