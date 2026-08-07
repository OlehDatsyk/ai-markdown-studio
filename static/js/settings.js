/* settings.js - powers the Settings page */
(function () {
  document.getElementById("set-light").addEventListener("click", () => window.setStudioTheme("light"));
  document.getElementById("set-dark").addEventListener("click", () => window.setStudioTheme("dark"));

  API.get("/api/health").then(h => {
    const el = document.getElementById("provider-status");
    el.innerHTML = h.ai_configured
      ? `<span class="badge badge-green">Connected</span> Using <strong>${h.ai_provider}</strong> for AI generation.`
      : `<span class="badge badge-neutral">Offline</span> No provider key detected - using built-in offline templates.`;
  }).catch(() => {
    document.getElementById("provider-status").textContent = "Couldn't reach the API.";
  });

  API.get("/api/settings").then(s => {
    if (s.default_tone) document.getElementById("default-tone").value = s.default_tone;
  }).catch(() => {});

  document.getElementById("save-settings-btn").addEventListener("click", async () => {
    try {
      await API.put("/api/settings", { key: "default_tone", value: document.getElementById("default-tone").value });
      toast("Preferences saved", "success");
    } catch (err) { toast(err.message || "Couldn't save preferences", "error"); }
  });

  document.getElementById("clear-history-btn").addEventListener("click", async () => {
    if (!confirm("This will permanently delete every saved document. Continue?")) return;
    try {
      const docs = await API.get("/api/documents");
      await Promise.all(docs.map(d => API.del(`/api/documents/${d.id}`)));
      toast(`Deleted ${docs.length} document(s)`, "success");
    } catch (err) { toast(err.message || "Couldn't clear history", "error"); }
  });
})();
