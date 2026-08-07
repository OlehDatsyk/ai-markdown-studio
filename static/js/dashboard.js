/* dashboard.js - loads stats + recent documents */
(async function () {
  try {
    const [docs, templates] = await Promise.all([
      API.get("/api/documents"),
      API.get("/api/templates"),
    ]);

    document.getElementById("stat-total").textContent = docs.length;
    document.getElementById("stat-ai").textContent = docs.filter(d => d.is_ai_generated).length;
    document.getElementById("stat-templates").textContent = templates.length;
    const totalWords = docs.reduce((sum, d) => sum + (d.word_count || 0), 0);
    document.getElementById("stat-words").textContent = totalWords.toLocaleString();

    const container = document.getElementById("recent-docs");
    const recent = docs.slice(0, 6);
    if (recent.length === 0) {
      container.innerHTML = `<div class="empty-state">
        <div class="glyph">📄</div>
        <p>No documents yet. Generate your first one from the AI Generator.</p>
        <a href="/generator" class="btn btn-primary btn-sm" style="margin-top:10px;display:inline-flex;">+ New AI Document</a>
      </div>`;
      return;
    }

    container.innerHTML = recent.map(d => `
      <div class="doc-row">
        <div class="doc-icon">${escapeHtml((d.doc_type || "MD").slice(0, 2))}</div>
        <div class="doc-meta">
          <div class="title">${escapeHtml(d.title)}</div>
          <div class="sub">
            <span class="badge badge-violet">${escapeHtml(docTypeLabel(d.doc_type))}</span>
            ${d.is_ai_generated ? '<span class="badge badge-ai">✦ AI</span>' : ''}
            <span>${d.word_count} words . updated ${timeAgo(d.updated_at)}</span>
          </div>
        </div>
        <div class="doc-actions">
          <a class="btn btn-secondary btn-sm" href="/editor?doc=${d.id}">Open</a>
        </div>
      </div>
    `).join("");
  } catch (err) {
    toast(err.message || "Failed to load dashboard data", "error");
  }
})();
