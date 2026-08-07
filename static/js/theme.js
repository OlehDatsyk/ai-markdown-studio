/* theme.js - dark/light mode toggle, persisted across pages via localStorage */
(function () {
  const root = document.documentElement;
  let stored;
  try {
    stored = localStorage.getItem("mdStudioTheme");
  } catch (_) {
    stored = null;
  }
  if (!stored) {
    let prefersDark = false;
    try {
      prefersDark = typeof window.matchMedia === "function" && window.matchMedia("(prefers-color-scheme: dark)").matches;
    } catch (_) {
      prefersDark = false;
    }
    stored = prefersDark ? "dark" : "light";
  }
  root.setAttribute("data-theme", stored);

  function setTheme(theme) {
    root.setAttribute("data-theme", theme);
    try { localStorage.setItem("mdStudioTheme", theme); } catch (_) {}
  }

  function applyIcon(theme) {
    const icon = document.getElementById("theme-icon");
    if (!icon) return;
    if (theme === "dark") {
      icon.innerHTML = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79Z"/>';
    } else {
      icon.innerHTML = '<circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M1 12h2M21 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4"/>';
    }
  }

  // Exposed so other pages (e.g. Settings' Appearance panel) can change the
  // theme through the same code path as the topbar toggle, keeping the
  // topbar icon in sync no matter which control was used.
  window.setStudioTheme = function (theme) {
    setTheme(theme);
    applyIcon(theme);
  };

  document.addEventListener("DOMContentLoaded", () => {
    applyIcon(stored);
    const btn = document.getElementById("theme-toggle");
    if (btn) {
      btn.addEventListener("click", () => {
        const current = root.getAttribute("data-theme");
        const next = current === "dark" ? "light" : "dark";
        setTheme(next);
        applyIcon(next);
      });
    }
    const menuToggle = document.getElementById("menu-toggle");
    const sidebar = document.getElementById("sidebar");
    if (menuToggle && sidebar) {
      menuToggle.addEventListener("click", () => sidebar.classList.toggle("open"));
    }
  });
})();
