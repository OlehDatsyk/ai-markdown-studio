/* generator.js - powers the AI Generator page */
(function () {
  let lastDocumentId = null;

  API.get("/api/health").then(h => {
    const hint = document.getElementById("provider-hint");
    hint.textContent = h.ai_configured
      ? `Using ${h.ai_provider} for generation.`
      : `No AI key configured - using built-in offline templates. Add an API key in .env for AI-written content.`;
  }).catch(() => {});

  async function renderMarkdown(text) {
    try {
      const { html } = await API.post("/api/preview", { content: text });
      return html;
    } catch (_) {
      return `<pre>${escapeHtml(text)}</pre>`;
    }
  }

  document.getElementById("generate-btn").addEventListener("click", async () => {
    const projectName = document.getElementById("gen-project-name").value.trim();
    if (!projectName) { toast("Project name is required", "error"); return; }

    const btn = document.getElementById("generate-btn");
    btn.disabled = true;
    btn.textContent = "Generating...";

    const payload = {
      doc_type: document.getElementById("gen-doc-type").value,
      project_name: projectName,
      description: document.getElementById("gen-description").value,
      tech_stack: document.getElementById("gen-tech-stack").value,
      features: document.getElementById("gen-features").value,
      tone: document.getElementById("gen-tone").value,
      extra_instructions: document.getElementById("gen-extra").value,
      save: true,
    };

    try {
      const res = await API.post("/api/generate", payload);
      lastDocumentId = res.document_id;

      document.getElementById("gen-empty").style.display = "none";
      const resultEl = document.getElementById("gen-result");
      resultEl.style.display = "flex";
      document.getElementById("gen-preview").innerHTML = await renderMarkdown(res.content);
      document.getElementById("gen-badge").innerHTML = res.ai_generated
        ? '<span class="badge badge-ai">✦ AI Generated</span>'
        : '<span class="badge badge-neutral">Offline template</span>';
      document.getElementById("gen-edit-btn").href = `/editor?doc=${lastDocumentId}`;
      document.getElementById("gen-copy-btn").onclick = () => copyToClipboard(res.content);
      toast("Document generated", "success");
    } catch (err) {
      toast(err.message || "Generation failed", "error");
    } finally {
      btn.disabled = false;
      btn.textContent = "✦ Generate document";
    }
  });

  document.getElementById("gen-regenerate-btn").addEventListener("click", () => {
    document.getElementById("generate-btn").click();
  });

  // --- GitHub Assistant ---
  document.querySelectorAll("[data-task]").forEach(btn => {
    btn.addEventListener("click", async () => {
      const projectName = document.getElementById("gen-project-name").value.trim() || "my-project";
      const description = document.getElementById("gen-description").value;
      const techStack = document.getElementById("gen-tech-stack").value;
      const out = document.getElementById("gh-result");
      out.textContent = "Working...";
      try {
        const res = await API.post("/api/github-assist", {
          task: btn.dataset.task, project_name: projectName,
          description, tech_stack: techStack, version: "1.0.0",
        });
        out.textContent = res.result;
      } catch (err) {
        out.textContent = "";
        toast(err.message || "GitHub Assistant failed", "error");
      }
    });
  });
})();
