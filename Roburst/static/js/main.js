/**
 * Common utilities for Robust Statistics web application.
 */

async function fetchJSON(url, options = {}) {
  const defaultHeaders = {
    "Content-Type": "application/json",
    "Accept": "application/json",
  };
  options.headers = { ...defaultHeaders, ...(options.headers || {}) };

  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok || data.success === false) {
    const errorMsg = data.error || `Server responded with status ${response.status}`;
    throw new Error(errorMsg);
  }
  return data;
}

function showBanner(message, type = "info") {
  const banner = document.getElementById("status-banner");
  if (!banner) return;
  banner.textContent = message;
  banner.className = `status-banner show ${type}`;
}

function hideBanner() {
  const banner = document.getElementById("status-banner");
  if (!banner) return;
  banner.className = "status-banner";
  banner.textContent = "";
}

function downloadFile(content, filename, mimeType = "text/csv") {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}
