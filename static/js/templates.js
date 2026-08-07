/* templates.js - powers the Template Library page */
(function () {
  let allTemplates = [];

  async function load() {
    try {
      allTemplates = await API.get("/api/templates");
      render();
    } catch (err) {
      toast(err.message || "Failed to load templates", "error");
    }
  }

  function render() {
    const grid = document.getElementById("template-grid");
    const typeFilter = document.getElementById("filter-doc-type").value;
    const search = document.getElementById("filter-search").value.toLowerCase();

    let items = allTemplates;
    if (typeFilter !== "ALL") items = items.filter(t => t.doc_type === typeFilter);
    if (search) items = items.filter(t => t.name.toLowerCase().includes(search) || (t.description || "").toLowerCase().includes(search));

    if (items.length === 0) {
      grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;"><div class="glyph">🗂️</div><p>No templates match your filters.</p></div>`;
      return;
    }

    grid.innerHTML = items.map(t => `
      <div class="card feature-card">
        <div class="flex items-center gap-8" style="justify-content:space-between;margin-bottom:10px;">
          <span class="badge ${t.is_builtin ? 'badge-violet' : 'badge-neutral'}">${t.is_builtin ? "Built-in" : "Custom"}</span>
          <span class="badge badge-neutral">${escapeHtml(docTypeLabel(t.doc_type))}</span>
        </div>
        <h3>${escapeHtml(t.name)}</h3>
        <p>${escapeHtml(t.description || "No description")}</p>
        <div class="flex gap-8" style="margin-top:14px;">
          <button class="btn btn-primary btn-sm" data-use="${t.id}">Use in editor</button>
          ${t.is_builtin ? "" : `<button class="btn btn-danger btn-sm" data-delete="${t.id}">Delete</button>`}
        </div>
      </div>
    `).join("");

    grid.querySelectorAll("[data-use]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const tpl = allTemplates.find(t => t.id === btn.dataset.use);
        try {
          const doc = await API.post("/api/documents", {
            title: tpl.name, project_name: tpl.name, doc_type: tpl.doc_type,
            content: tpl.content, is_ai_generated: false,
          });
          window.location.href = `/editor?doc=${doc.id}`;
        } catch (err) { toast(err.message || "Couldn't create document from template", "error"); }
      });
    });

    grid.querySelectorAll("[data-delete]").forEach(btn => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this template? This can't be undone.")) return;
        try {
          await API.del(`/api/templates/${btn.dataset.delete}`);
          toast("Template deleted", "success");
          load();
        } catch (err) { toast(err.message || "Delete failed", "error"); }
      });
    });
  }

  document.getElementById("filter-doc-type").addEventListener("change", render);
  document.getElementById("filter-search").addEventListener("input", debounce(render, 150));

  // Modal
  const modal = document.getElementById("template-modal");
  const backdrop = document.getElementById("modal-backdrop");
  function openModal() { modal.style.display = "block"; backdrop.style.display = "block"; }
  function closeModal() { modal.style.display = "none"; backdrop.style.display = "none"; }

  document.getElementById("new-template-btn").addEventListener("click", openModal);
  document.getElementById("tpl-cancel-btn").addEventListener("click", closeModal);
  backdrop.addEventListener("click", closeModal);

  document.getElementById("tpl-save-btn").addEventListener("click", async () => {
    const name = document.getElementById("tpl-name").value.trim();
    if (!name) { toast("Template name is required", "error"); return; }
    try {
      await API.post("/api/templates", {
        name,
        doc_type: document.getElementById("tpl-doc-type").value,
        description: document.getElementById("tpl-description").value,
        content: document.getElementById("tpl-content").value,
      });
      toast("Template saved", "success");
      closeModal();
      load();
    } catch (err) { toast(err.message || "Couldn't save template", "error"); }
  });

  load();
})();
