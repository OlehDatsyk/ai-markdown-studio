/* app.js - shared helpers used across every page: API client, toasts, utils */

const API = {
  async _req(method, url, body) {
    const opts = { method, headers: {} };
    if (body !== undefined) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(body);
    }
    const res = await fetch(url, opts);
    if (!res.ok) {
      let detail = res.statusText;
      try {
        const j = await res.json();
        detail = j.detail || JSON.stringify(j);
      } catch (_) {}
      throw new Error(detail || `Request failed (${res.status})`);
    }
    if (res.status === 204) return null;
    const ct = res.headers.get("content-type") || "";
    return ct.includes("application/json") ? res.json() : res.text();
  },
  get(url) { return this._req("GET", url); },
  post(url, body) { return this._req("POST", url, body); },
  put(url, body) { return this._req("PUT", url, body); },
  del(url) { return this._req("DELETE", url); },
};

function toast(message, type = "info", timeout = 3800) {
  const root = document.getElementById("toast-root");
  if (!root) return;
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = message;
  root.appendChild(el);
  setTimeout(() => el.remove(), timeout);
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

function timeAgo(isoString) {
  if (!isoString) return "";
  const diffMs = Date.now() - new Date(isoString + "Z").getTime();
  const mins = Math.floor(diffMs / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(isoString + "Z").toLocaleDateString();
}

function debounce(fn, wait) {
  let t;
  return (...args) => {
    clearTimeout(t);
    t = setTimeout(() => fn(...args), wait);
  };
}

const DOC_TYPE_LABELS = {
  README: "README", CHANGELOG: "Changelog", CONTRIBUTING: "Contributing",
  LICENSE: "License", CODE_OF_CONDUCT: "Code of Conduct", INSTALL: "Install Guide",
  INSTRUCTION: "Instruction Guide", PROJECT_REVIEW: "Project Review",
  API_DOCUMENTATION: "API Docs", ARCHITECTURE: "Architecture",
  DEPLOYMENT_GUIDE: "Deployment Guide", USER_GUIDE: "User Guide",
  TECHNICAL_DOCUMENTATION: "Technical Docs", RELEASE_NOTES: "Release Notes",
  CUSTOM: "Custom",
};

function docTypeLabel(t) { return DOC_TYPE_LABELS[t] || t; }

function copyToClipboard(text) {
  navigator.clipboard.writeText(text).then(
    () => toast("Copied to clipboard", "success"),
    () => toast("Couldn't copy - select and copy manually", "error")
  );
}

function downloadBlobUrl(url, filename) {
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
}
