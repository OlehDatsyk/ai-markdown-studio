/* export.js - powers the Export Center page */
(function () {
  let docs = [];
  let selected = null;

  const listEl = document.getElementById("export-doc-list");
  const searchEl = document.getElementById("export-search");

  async function load() {
    try {
      docs = await API.get("/api/documents");
      renderList();
      const params = new URLSearchParams(window.location.search);
      const preselect = params.get("doc");
      if (preselect) {
        const match = docs.find(d => d.id === preselect);
        if (match) select(match);
      }
    } catch (err) {
      listEl.innerHTML = `<div class="empty-state">Failed to load documents.</div>`;
    }
  }

  function renderList() {
    const term = searchEl.value.toLowerCase();
    const items = docs.filter(d => !term || d.title.toLowerCase().includes(term));
    if (items.length === 0) {
      listEl.innerHTML = `<div class="empty-state">No documents found.</div>`;
      return;
    }
    listEl.innerHTML = items.map(d => `
      <div class="doc-row" data-select="${d.id}" style="cursor:pointer;${selected && selected.id === d.id ? 'border-color:var(--violet);' : ''}">
        <div class="doc-icon">${escapeHtml((d.doc_type || "MD").slice(0, 2))}</div>
        <div class="doc-meta">
          <div class="title">${escapeHtml(d.title)}</div>
          <div class="sub"><span>${d.word_count} words . ${timeAgo(d.updated_at)}</span></div>
        </div>
      </div>
    `).join("");
    listEl.querySelectorAll("[data-select]").forEach(row => {
      row.addEventListener("click", () => {
        const doc = docs.find(d => d.id === row.dataset.select);
        select(doc);
      });
    });
  }

  async function select(doc) {
    selected = doc;
    renderList();
    document.getElementById("export-empty").style.display = "none";
    document.getElementById("export-panel").style.display = "block";
    document.getElementById("export-title").textContent = doc.title;
    document.getElementById("export-meta").textContent =
      `${docTypeLabel(doc.doc_type)} . ${doc.word_count} words . updated ${timeAgo(doc.updated_at)}`;
    try {
      const { html } = await API.post("/api/preview", { content: doc.content });
      document.getElementById("export-preview").innerHTML = html;
    } catch (_) {
      document.getElementById("export-preview").textContent = doc.content;
    }
  }

  document.querySelectorAll("[data-fmt]").forEach(btn => {
    btn.addEventListener("click", () => {
      if (!selected) return;
      window.location.href = `/api/export/${btn.dataset.fmt}?doc_id=${selected.id}`;
    });
  });

  searchEl.addEventListener("input", debounce(renderList, 150));
  load();
})();
