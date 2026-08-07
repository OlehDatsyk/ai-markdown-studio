/* editor.js - powers the Markdown Editor page */
(function () {
  const input = document.getElementById("markdown-input");
  const preview = document.getElementById("preview-pane");
  const titleInput = document.getElementById("doc-title");
  const docTypeSelect = document.getElementById("doc-type-select");
  const saveStatus = document.getElementById("save-status");
  const autosaveIndicator = document.getElementById("autosave-indicator");
  const exportLink = document.getElementById("export-link");

  let currentDocId = window.__initialDocId || null;
  let dirty = false;
  let history = [];
  let historyIndex = -1;
  let suppressHistory = false;

  const SAMPLE = `# Welcome to the Markdown Editor

Start writing on the left - the **live preview** renders on the right.

## Features
- Live preview
- Word & character counts
- Table of contents generation
- Find & replace
- Fullscreen focus mode

\`\`\`bash
echo "Happy writing"
\`\`\`
`;

  const renderPreview = debounce(async () => {
    try {
      const { html } = await API.post("/api/preview", { content: input.value });
      preview.innerHTML = html;
    } catch (err) {
      preview.innerHTML = `<p style="color:var(--red)">Preview failed to render.</p>`;
    }
  }, 250);

  async function loadDocument(id) {
    try {
      const doc = await API.get(`/api/documents/${id}`);
      input.value = doc.content;
      titleInput.value = doc.title;
      docTypeSelect.value = doc.doc_type;
      currentDocId = doc.id;
      saveStatus.textContent = "Saved";
      pushHistory(true);
      renderPreview();
      updateStats();
    } catch (err) {
      toast("Couldn't load that document - starting a new one.", "error");
      input.value = SAMPLE;
      renderPreview();
      updateStats();
      pushHistory(true);
    }
  }

  if (currentDocId) {
    loadDocument(currentDocId);
  } else {
    input.value = SAMPLE;
    renderPreview();
    updateStats();
    pushHistory(true);
  }

  function updateStats() {
    const text = input.value;
    const words = text.trim() ? text.trim().split(/\s+/).length : 0;
    document.getElementById("word-count").textContent = `${words} word${words === 1 ? "" : "s"}`;
    document.getElementById("char-count").textContent = `${text.length} characters`;
    const lines = text.split("\n").length;
    document.getElementById("line-count").textContent = `${lines} line${lines === 1 ? "" : "s"}`;
  }

  function updateCursor() {
    const pos = input.selectionStart;
    const before = input.value.slice(0, pos);
    const line = before.split("\n").length;
    const col = pos - before.lastIndexOf("\n");
    document.getElementById("cursor-pos").textContent = `Ln ${line}, Col ${col}`;
  }

  function pushHistory(force) {
    if (suppressHistory) return;
    const val = input.value;
    if (!force && history[historyIndex] === val) return;
    history = history.slice(0, historyIndex + 1);
    history.push(val);
    if (history.length > 200) history.shift();
    historyIndex = history.length - 1;
  }

  const pushHistoryDebounced = debounce(() => pushHistory(false), 400);

  function undo() {
    if (historyIndex <= 0) return;
    historyIndex--;
    suppressHistory = true;
    input.value = history[historyIndex];
    suppressHistory = false;
    renderPreview(); updateStats();
  }

  function redo() {
    if (historyIndex >= history.length - 1) return;
    historyIndex++;
    suppressHistory = true;
    input.value = history[historyIndex];
    suppressHistory = false;
    renderPreview(); updateStats();
  }

  async function performSave({ announce = false } = {}) {
    const payload = {
      title: titleInput.value || "Untitled Document",
      project_name: titleInput.value || "",
      doc_type: docTypeSelect.value,
      content: input.value,
    };
    try {
      if (currentDocId) {
        await API.put(`/api/documents/${currentDocId}`, payload);
      } else {
        const created = await API.post("/api/documents", { ...payload, is_ai_generated: false });
        currentDocId = created.id;
        window.history.replaceState({}, "", `/editor?doc=${currentDocId}`);
      }
      dirty = false;
      saveStatus.textContent = "Saved";
      if (announce) {
        toast("Document saved", "success");
      } else {
        autosaveIndicator.textContent = "Autosaved";
        setTimeout(() => (autosaveIndicator.textContent = ""), 1500);
      }
    } catch (err) {
      saveStatus.textContent = "Save failed";
      toast(err.message || "Save failed", "error");
    }
  }

  const autoSave = debounce(() => {
    if (!dirty) return;
    performSave({ announce: false });
  }, 1200);

  input.addEventListener("input", () => {
    dirty = true;
    saveStatus.textContent = "Unsaved changes";
    renderPreview();
    updateStats();
    updateCursor();
    pushHistoryDebounced();
    autoSave();
  });
  input.addEventListener("keyup", updateCursor);
  input.addEventListener("click", updateCursor);

  [titleInput, docTypeSelect].forEach(el => el.addEventListener("change", () => { dirty = true; autoSave(); }));

  document.getElementById("save-btn").addEventListener("click", () => performSave({ announce: true }));

  exportLink.addEventListener("click", (e) => {
    if (currentDocId) {
      e.preventDefault();
      window.location.href = `/export-center?doc=${currentDocId}`;
    }
  });

  // --- Toolbar commands ---
  function wrapSelection(before, after = before) {
    const start = input.selectionStart, end = input.selectionEnd;
    const val = input.value;
    const selected = val.slice(start, end) || "text";
    input.value = val.slice(0, start) + before + selected + after + val.slice(end);
    input.focus();
    input.selectionStart = start + before.length;
    input.selectionEnd = start + before.length + selected.length;
    input.dispatchEvent(new Event("input"));
  }

  function insertAtLineStart(prefix) {
    const start = input.selectionStart;
    const val = input.value;
    const lineStart = val.lastIndexOf("\n", start - 1) + 1;
    input.value = val.slice(0, lineStart) + prefix + val.slice(lineStart);
    input.focus();
    input.selectionStart = input.selectionEnd = start + prefix.length;
    input.dispatchEvent(new Event("input"));
  }

  function insertAtCursor(text) {
    const start = input.selectionStart, end = input.selectionEnd;
    const val = input.value;
    input.value = val.slice(0, start) + text + val.slice(end);
    input.focus();
    input.selectionStart = input.selectionEnd = start + text.length;
    input.dispatchEvent(new Event("input"));
  }

  const commands = {
    bold: () => wrapSelection("**"),
    italic: () => wrapSelection("_"),
    h2: () => insertAtLineStart("## "),
    link: () => wrapSelection("[", "](https://)"),
    code: () => wrapSelection("`"),
    codeblock: () => insertAtCursor("\n```\ncode here\n```\n"),
    quote: () => insertAtLineStart("> "),
    ul: () => insertAtLineStart("- "),
    ol: () => insertAtLineStart("1. "),
    task: () => insertAtLineStart("- [ ] "),
    undo, redo,
    toc: async () => {
      try {
        const { result } = await API.post("/api/tools/toc", { content: input.value });
        insertAtCursor("\n" + result + "\n");
      } catch (err) { toast("Couldn't generate a table of contents", "error"); }
    },
    table: () => document.getElementById("table-modal").style.display = "block",
    find: () => document.getElementById("find-replace").style.display = "block",
    fullscreen: () => {
      const el = document.getElementById("editor-split");
      el.classList.toggle("fullscreen");
    },
  };

  document.getElementById("toolbar").addEventListener("click", (e) => {
    const btn = e.target.closest(".tb-btn");
    if (!btn) return;
    const cmd = btn.dataset.cmd;
    if (commands[cmd]) commands[cmd]();
  });

  document.addEventListener("keydown", (e) => {
    const meta = e.ctrlKey || e.metaKey;
    if (meta && e.key.toLowerCase() === "z" && !e.shiftKey) { e.preventDefault(); undo(); }
    if (meta && (e.key.toLowerCase() === "y" || (e.shiftKey && e.key.toLowerCase() === "z"))) { e.preventDefault(); redo(); }
    if (meta && e.key.toLowerCase() === "s") { e.preventDefault(); document.getElementById("save-btn").click(); }
    if (meta && e.key.toLowerCase() === "f") { e.preventDefault(); document.getElementById("find-replace").style.display = "block"; document.getElementById("find-input").focus(); }
  });

  // --- Find & Replace ---
  document.getElementById("find-close-btn").addEventListener("click", () => document.getElementById("find-replace").style.display = "none");
  document.getElementById("find-next-btn").addEventListener("click", () => {
    const term = document.getElementById("find-input").value;
    if (!term) return;
    const idx = input.value.indexOf(term, input.selectionEnd);
    if (idx === -1) { toast("No more matches", "info"); return; }
    input.focus();
    input.selectionStart = idx;
    input.selectionEnd = idx + term.length;
  });
  document.getElementById("replace-all-btn").addEventListener("click", () => {
    const term = document.getElementById("find-input").value;
    const replacement = document.getElementById("replace-input").value;
    if (!term) return;
    const count = input.value.split(term).length - 1;
    input.value = input.value.split(term).join(replacement);
    input.dispatchEvent(new Event("input"));
    toast(`Replaced ${count} occurrence${count === 1 ? "" : "s"}`, "success");
  });

  // --- Table insert modal ---
  document.getElementById("table-close-btn").addEventListener("click", () => document.getElementById("table-modal").style.display = "none");
  document.getElementById("table-insert-btn").addEventListener("click", async () => {
    const cols = parseInt(document.getElementById("table-cols").value, 10) || 3;
    const rows = parseInt(document.getElementById("table-rows").value, 10) || 3;
    const headers = Array.from({ length: cols }, (_, i) => `Header ${i + 1}`);
    const rowsData = Array.from({ length: rows }, () => Array.from({ length: cols }, () => ""));
    try {
      const { result } = await API.post("/api/tools/table", { headers, rows: rowsData });
      insertAtCursor("\n" + result + "\n");
      document.getElementById("table-modal").style.display = "none";
    } catch (err) { toast("Couldn't insert table", "error"); }
  });

  updateCursor();
})();
