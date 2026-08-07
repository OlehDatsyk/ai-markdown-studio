/* history.js - powers the Document History page */
(function () {
  const list = document.getElementById("history-list");
  const searchInput = document.getElementById("search-input");
  const typeFilter = document.getElementById("type-filter");

  async function load() {
    list.innerHTML = `<div class="empty-state">Loading...</div>`;
    const params = new URLSearchParams();
    if (searchInput.value.trim()) params.set("q", searchInput.value.trim());
    if (typeFilter.value !== "ALL") params.set("doc_type", typeFilter.value);
    try {
      const docs = await API.get(`/api/documents?${params.toString()}`);
      render(docs);
    } catch (err) {
      list.innerHTML = `<div class="empty-state">Failed to load history.</div>`;
      toast(err.message || "Failed to load history", "error");
    }
  }

  function render(docs) {
    if (docs.length === 0) {
      list.innerHTML = `<div class="empty-state"><div class="glyph">🔎</div><p>No documents match your search.</p></div>`;
      return;
    }
    list.innerHTML = docs.map(d => `
      <div class="doc-row">
        <div class="doc-icon">${escapeHtml((d.doc_type || "MD").slice(0, 2))}</div>
        <div class="doc-meta">
          <div class="title">${escapeHtml(d.title)}</div>
          <div class="sub">
            <span class="badge badge-violet">${escapeHtml(docTypeLabel(d.doc_type))}</span>
            ${d.is_ai_generated ? '<span class="badge badge-ai">✦ AI</span>' : ''}
            <span>${d.project_name ? escapeHtml(d.project_name) + " . " : ""}${d.word_count} words . updated ${timeAgo(d.updated_at)}</span>
          </div>
        </div>
        <div class="doc-actions">
          <a class="btn btn-secondary btn-sm" href="/editor?doc=${d.id}">Open</a>
          <a class="btn btn-ghost btn-sm" href="/export-center?doc=${d.id}">Export</a>
          <button class="btn btn-danger btn-sm" data-delete="${d.id}">Delete</button>
        </div>
      </div>
    `).join("");

    list.querySelectorAll("[data-delete]").forEach(btn => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this document? This can't be undone.")) return;
        try {
          await API.del(`/api/documents/${btn.dataset.delete}`);
          toast("Document deleted", "success");
          load();
        } catch (err) { toast(err.message || "Delete failed", "error"); }
      });
    });
  }

  searchInput.addEventListener("input", debounce(load, 300));
  typeFilter.addEventListener("change", load);
  load();
})();
