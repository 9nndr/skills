(function () {
  "use strict";

  const REPO_API = "https://api.github.com/repos/hudagraph/app-quality";
  const STAR_GOAL = 100;
  const FALLBACK_STARS = 44;
  const CACHE_KEY = "aq_gh_stars_v1";
  const CACHE_TTL_MS = 15 * 60 * 1000;

  const SKILL_CONFIG = {
    "app-quality-standard": {
      label: "Web & App",
      localUrl: "../skills/app-quality-standard/SKILL.md",
      rawUrl:
        "https://raw.githubusercontent.com/hudagraph/app-quality/main/skills/app-quality-standard/SKILL.md"
    },
    "game-quality-standard": {
      label: "Game",
      localUrl: "../skills/game-quality-standard/SKILL.md",
      rawUrl:
        "https://raw.githubusercontent.com/hudagraph/app-quality/main/skills/game-quality-standard/SKILL.md"
    }
  };

  const WEB_PROMPT_PREFIX =
    'Sebelum kita mulai ngoding, baca dan jadikan aturan berikut sebagai standar wajib untuk seluruh chat ini. Konfirmasi "Siap" kalau sudah paham, lalu tunggu instruksi saya:\n\n';

  function readCachedStars() {
    try {
      const raw = window.sessionStorage.getItem(CACHE_KEY);
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      if (
        parsed &&
        typeof parsed.count === "number" &&
        typeof parsed.ts === "number"
      ) {
        return parsed;
      }
    } catch (_err) {
      return null;
    }
    return null;
  }

  function writeCachedStars(count) {
    try {
      window.sessionStorage.setItem(
        CACHE_KEY,
        JSON.stringify({ count: count, ts: Date.now() })
      );
    } catch (_err) {
      // Ignore storage failures in private browsing modes.
    }
  }

  function renderStars(count) {
    const safeCount =
      typeof count === "number" && count >= 0 ? Math.floor(count) : FALLBACK_STARS;
    const pct = Math.min(100, Math.round((safeCount / STAR_GOAL) * 100));
    const remainingText =
      safeCount >= STAR_GOAL
        ? "Target 100 ⭐ tercapai!"
        : "Kurang " + (STAR_GOAL - safeCount) + " ⭐ lagi untuk unlock v1.3";

    document.querySelectorAll("[data-star-count]").forEach(function (el) {
      el.textContent = String(safeCount);
    });

    document.querySelectorAll("[data-star-remaining]").forEach(function (el) {
      el.textContent = remainingText;
    });

    document.querySelectorAll("[data-star-bar]").forEach(function (el) {
      el.style.width = pct + "%";
    });

    document.querySelectorAll("[data-star-progressbar]").forEach(function (el) {
      el.setAttribute("aria-valuenow", String(safeCount));
    });
  }

  function initStarTracker() {
    const cached = readCachedStars();
    if (cached) {
      renderStars(cached.count);
      if (Date.now() - cached.ts < CACHE_TTL_MS) {
        return;
      }
    } else {
      renderStars(FALLBACK_STARS);
    }

    if (typeof window.fetch !== "function") return;

    window
      .fetch(REPO_API, {
        headers: { Accept: "application/vnd.github+json" }
      })
      .then(function (res) {
        if (!res.ok) throw new Error("GitHub API status " + res.status);
        return res.json();
      })
      .then(function (data) {
        if (data && typeof data.stargazers_count === "number") {
          writeCachedStars(data.stargazers_count);
          renderStars(data.stargazers_count);
        }
      })
      .catch(function () {
        // Keep fallback or cached count when offline or rate-limited.
      });
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).catch(function () {
        return fallbackCopy(text);
      });
    }
    return fallbackCopy(text);
  }

  function fallbackCopy(text) {
    return new Promise(function (resolve, reject) {
      const textarea = document.createElement("textarea");
      textarea.value = text;
      textarea.setAttribute("readonly", "");
      textarea.style.position = "fixed";
      textarea.style.left = "-9999px";
      document.body.appendChild(textarea);
      textarea.select();
      let copied = false;
      try {
        copied = document.execCommand("copy");
      } catch (_err) {
        copied = false;
      } finally {
        document.body.removeChild(textarea);
      }
      if (copied) {
        resolve();
      } else {
        reject(new Error("Clipboard copy unavailable"));
      }
    });
  }

  function fetchSkillText(cfg) {
    if (typeof window.fetch !== "function") {
      return Promise.reject(new Error("Fetch unavailable"));
    }

    return window
      .fetch(cfg.localUrl)
      .then(function (res) {
        if (!res.ok) throw new Error("Local fetch failed");
        return res.text();
      })
      .catch(function () {
        return window.fetch(cfg.rawUrl).then(function (res) {
          if (!res.ok) throw new Error("Raw fetch failed");
          return res.text();
        });
      });
  }

  function initInstallCta() {
    const ctaCard = document.querySelector(".cta-card[data-skill]");
    if (!ctaCard) return;

    const skillKey = ctaCard.dataset.skill || "app-quality-standard";
    const cfg = SKILL_CONFIG[skillKey] || SKILL_CONFIG["app-quality-standard"];

    const tabBtns = Array.from(ctaCard.querySelectorAll("[data-install-tab]"));
    const panelWeb = document.getElementById("panel-install-web");
    const panelCli = document.getElementById("panel-install-cli");
    const copyNudge = document.getElementById("copy-star-nudge");
    const nudgeText = document.getElementById("copy-nudge-text");

    function setInstallMode(mode) {
      const isWeb = mode === "web";
      tabBtns.forEach(function (btn) {
        const active = btn.dataset.installTab === (isWeb ? "web" : "cli");
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", String(active));
      });
      if (panelWeb) panelWeb.hidden = !isWeb;
      if (panelCli) panelCli.hidden = isWeb;
    }

    tabBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        setInstallMode(btn.dataset.installTab);
      });
    });

    const isMobileViewport =
      typeof window.matchMedia === "function" &&
      window.matchMedia("(max-width: 767px)").matches;
    setInstallMode(isMobileViewport ? "web" : "cli");

    function showStarNudge(label) {
      if (!copyNudge) return;
      if (nudgeText) {
        nudgeText.textContent = label;
      }
      copyNudge.hidden = false;
    }

    const cliCopyBtn = document.getElementById("btn-copy-cmd");
    const installCmd = document.getElementById("install-cmd");
    const cmdPresets = Array.from(ctaCard.querySelectorAll("[data-cmd-preset]"));
    let cliResetTimer = null;

    if (installCmd && cmdPresets.length > 0) {
      cmdPresets.forEach(function (btn) {
        btn.addEventListener("click", function () {
          const nextCmd = btn.dataset.cmdPreset || "";
          if (!nextCmd) return;
          installCmd.textContent = nextCmd;
          cmdPresets.forEach(function (other) {
            const active = other === btn;
            other.classList.toggle("is-active", active);
            other.setAttribute("aria-pressed", String(active));
          });
        });
      });
    }

    if (cliCopyBtn && installCmd) {
      cliCopyBtn.addEventListener("click", function () {
        copyText(installCmd.textContent).then(function () {
          cliCopyBtn.textContent = "Tersalin!";
          showStarNudge("Perintah tersalin!");
          if (cliResetTimer) clearTimeout(cliResetTimer);
          cliResetTimer = setTimeout(function () {
            cliCopyBtn.textContent = "Salin";
          }, 2000);
        });
      });
    }

    const webCopyBtn = document.getElementById("btn-copy-web-skill");
    const webCopyErr = document.getElementById("web-copy-error");
    const defaultWebLabel = webCopyBtn ? webCopyBtn.textContent : "";
    let webLocked = false;
    let webResetTimer = null;

    if (webCopyBtn) {
      webCopyBtn.addEventListener("click", function () {
        if (webLocked) return;
        webLocked = true;
        webCopyBtn.disabled = true;
        webCopyBtn.textContent = "Mengambil SKILL.md...";
        if (webCopyErr) webCopyErr.hidden = true;

        fetchSkillText(cfg)
          .then(function (skillMarkdown) {
            return copyText(WEB_PROMPT_PREFIX + skillMarkdown.trim() + "\n");
          })
          .then(function () {
            webCopyBtn.textContent = "✓ Tersalin! Paste ke Gemini/ChatGPT/Claude";
            showStarNudge("Prompt + aturan " + cfg.label + " tersalin!");
            if (webResetTimer) clearTimeout(webResetTimer);
            webResetTimer = setTimeout(function () {
              webCopyBtn.textContent = defaultWebLabel;
            }, 3000);
          })
          .catch(function () {
            webCopyBtn.textContent = defaultWebLabel;
            if (webCopyErr) webCopyErr.hidden = false;
          })
          .finally(function () {
            webLocked = false;
            webCopyBtn.disabled = false;
          });
      });
    }
  }

  initStarTracker();
  initInstallCta();
})();
