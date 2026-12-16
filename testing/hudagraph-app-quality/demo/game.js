(function () {
  "use strict";

  const GAME_CHECKLIST_15 = [
    [1, "Game Loop", "Pergerakan & fisika memakai deltaTime ter-clamp (bukan frame-based / setInterval)."],
    [2, "Game Loop", "Otomatis Pause saat pindah tab, kehilangan fokus, atau aplikasi masuk background."],
    [3, "Kontrol Mobile", "Tombol sentuh virtual minimal 48x48px, touch-action: none, & hormati Safe Area."],
    [4, "Kontrol Desktop", "Dukung WASD + Arrow Keys, Esc/P Pause, & cegah Space/Panah scroll halaman."],
    [5, "Alur & Audio", "Siklus lengkap (Menu -> Main -> Pause -> Game Over -> Restart <= 2 klik) + Mute & Audio Unlock."],
    [6, "Performa", "Memakai Object Pooling & culling objek keluar layar untuk cegah memory leak."],
    [7, "Performa", "Asset preloading + Loading Progress Bar sebelum gameplay dimulai."],
    [8, "Performa", "devicePixelRatio dibatasi maks 2 di mobile, aset terkompresi, & 0 console.log di loop."],
    [9, "Save System", "Save lokal punya schemaVersion, try/catch, & fallback aman saat data korup."],
    [10, "Keamanan", "Skor online / leaderboard / ekonomi divalidasi di server (Server-Authoritative)."],
    [11, "Keamanan", "Tidak ada API Key atau rahasia hardcoded di dalam kode client game."],
    [12, "Aksesibilitas", "Elemen penting colorblind-safe (ikon/bentuk) & opsi kurangi screen shake."],
    [13, "QA Playtest", "Lulus negative playtest: spam input, pause-resume cepat, pindah tab, resize, & offline."],
    [14, "Rilis Platform", "Mobile: bundle ringan & handle Android Back Button; Desktop: adaptif rasio layar."],
    [15, "Operasional", "Error tracking (mis. Sentry) terpasang untuk memantau runtime crash produksi."]
  ];

  function clearEl(node) {
    while (node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }

  function makeEl(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (typeof text === "string") el.textContent = text;
    return el;
  }

  function setupCrispCanvas(canvas, logicalW, logicalH) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = logicalW * dpr;
    canvas.height = logicalH * dpr;
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return ctx;
  }

  /* =========================================================
   * GAME DEMO 1: 60Hz vs 144Hz (FRAME-BASED vs DELTA-TIME)
   * ========================================================= */
  const gd1 = {
    btnRun: document.getElementById("btn-gd1-run"),
    btnReset: document.getElementById("btn-gd1-reset"),
    btn60: document.getElementById("btn-hz-60"),
    btn144: document.getElementById("btn-hz-144"),
    badHz: document.getElementById("gd1-bad-hz"),
    goodHz: document.getElementById("gd1-good-hz"),
    badSpeed: document.getElementById("gd1-bad-speed"),
    goodSpeed: document.getElementById("gd1-good-speed"),
    badStatus: document.getElementById("gd1-bad-status"),
    goodStatus: document.getElementById("gd1-good-status"),
    badCanvas: document.getElementById("gd1-bad-canvas"),
    goodCanvas: document.getElementById("gd1-good-canvas"),
    hz: 144,
    running: false,
    rafId: null,
    lastTime: 0,
    badX: 24,
    goodX: 24,
    finishX: 380,
    badFinished: false,
    goodFinished: false
  };

  const gd1BadCtx = setupCrispCanvas(gd1.badCanvas, 440, 76);
  const gd1GoodCtx = setupCrispCanvas(gd1.goodCanvas, 440, 76);

  function drawRaceTrack(ctx, runnerX, isBad, overshot) {
    ctx.clearRect(0, 0, 440, 76);
    ctx.fillStyle = "#0f172a";
    ctx.fillRect(0, 0, 440, 76);

    ctx.strokeStyle = "#334155";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(20, 56);
    ctx.lineTo(420, 56);
    ctx.stroke();

    ctx.strokeStyle = "#facc15";
    ctx.setLineDash([5, 5]);
    ctx.beginPath();
    ctx.moveTo(gd1.finishX, 12);
    ctx.lineTo(gd1.finishX, 66);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = "#e2e8f0";
    ctx.font = "bold 11px sans-serif";
    ctx.fillText("START", 18, 16);
    ctx.fillStyle = "#facc15";
    ctx.fillText("FINIS", gd1.finishX - 14, 16);

    ctx.fillStyle = overshot ? "#ef4444" : (isBad ? "#f97316" : "#22c55e");
    ctx.fillRect(runnerX, 26, 24, 24);

    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 11px sans-serif";
    ctx.fillText(isBad ? "!" : "OK", runnerX + (isBad ? 10 : 4), 42);
  }

  function updateGd1Labels() {
    const label = gd1.hz + " Hz";
    gd1.badHz.textContent = label;
    gd1.goodHz.textContent = label;

    gd1.btn60.classList.toggle("is-active", gd1.hz === 60);
    gd1.btn60.setAttribute("aria-pressed", String(gd1.hz === 60));
    gd1.btn144.classList.toggle("is-active", gd1.hz === 144);
    gd1.btn144.setAttribute("aria-pressed", String(gd1.hz === 144));

    if (gd1.hz === 144) {
      gd1.badSpeed.textContent = "2.4x Terlalu Cepat";
      gd1.badSpeed.className = "hud-chip hud-chip-bad";
    } else {
      gd1.badSpeed.textContent = "1.0x Normal";
      gd1.badSpeed.className = "hud-chip";
    }
    gd1.goodSpeed.textContent = "1.0x Stabil";
  }

  function resetGd1() {
    if (gd1.rafId) {
      cancelAnimationFrame(gd1.rafId);
      gd1.rafId = null;
    }
    gd1.running = false;
    gd1.badX = 24;
    gd1.goodX = 24;
    gd1.badFinished = false;
    gd1.goodFinished = false;
    updateGd1Labels();

    gd1.badStatus.className = "alert-box alert-warn";
    gd1.badStatus.textContent = "Klik Mulai untuk uji di " + gd1.hz + " Hz.";
    gd1.goodStatus.className = "alert-box alert-good";
    gd1.goodStatus.textContent = "Kecepatan sama di 60 Hz dan 144 Hz.";

    drawRaceTrack(gd1BadCtx, gd1.badX, true, false);
    drawRaceTrack(gd1GoodCtx, gd1.goodX, false, false);
  }

  function stepGd1(timestamp) {
    if (!gd1.running) return;
    if (!gd1.lastTime) gd1.lastTime = timestamp;
    const rawDt = (timestamp - gd1.lastTime) / 1000;
    gd1.lastTime = timestamp;
    const dt = Math.min(rawDt, 0.05);

    const hzFactor = gd1.hz === 144 ? 2.4 : 1.0;

    if (!gd1.badFinished) {
      gd1.badX += 140 * dt * hzFactor;
      if (gd1.hz === 144 && gd1.badX >= 412) {
        gd1.badX = 412;
        gd1.badFinished = true;
        gd1.badStatus.className = "alert-box alert-bad";
        gd1.badStatus.textContent = "Kebablasan! Di 144 Hz karakter 2.4x terlalu cepat.";
      } else if (gd1.hz === 60 && gd1.badX >= gd1.finishX - 28) {
        gd1.badX = gd1.finishX - 28;
        gd1.badFinished = true;
        gd1.badStatus.className = "alert-box alert-warn";
        gd1.badStatus.textContent = "Normal di 60 Hz, tapi coba ganti ke 144 Hz.";
      }
    }

    if (!gd1.goodFinished) {
      gd1.goodX += 140 * dt;
      if (gd1.goodX >= gd1.finishX - 28) {
        gd1.goodX = gd1.finishX - 28;
        gd1.goodFinished = true;
        gd1.goodStatus.className = "alert-box alert-good";
        gd1.goodStatus.textContent = "Pas di garis finis. Kecepatan konsisten di " + gd1.hz + " Hz.";
      }
    }

    drawRaceTrack(gd1BadCtx, gd1.badX, true, gd1.hz === 144 && gd1.badX > gd1.finishX);
    drawRaceTrack(gd1GoodCtx, gd1.goodX, false, false);

    if (gd1.badFinished && gd1.goodFinished) {
      gd1.running = false;
      gd1.rafId = null;
      return;
    }

    gd1.rafId = requestAnimationFrame(stepGd1);
  }

  gd1.btn60.addEventListener("click", function () {
    gd1.hz = 60;
    resetGd1();
  });
  gd1.btn144.addEventListener("click", function () {
    gd1.hz = 144;
    resetGd1();
  });
  gd1.btnRun.addEventListener("click", function () {
    resetGd1();
    gd1.running = true;
    gd1.lastTime = 0;
    gd1.rafId = requestAnimationFrame(stepGd1);
  });
  gd1.btnReset.addEventListener("click", resetGd1);
  resetGd1();

  /* =========================================================
   * GAME DEMO 2: INTERACTIVE CONTROLS (MOBILE + DESKTOP)
   * ========================================================= */
  const gd2 = {
    badCanvas: document.getElementById("gd2-bad-canvas"),
    goodCanvas: document.getElementById("gd2-good-canvas"),
    scoreChip: document.getElementById("gd2-score-chip"),
    btnPause: document.getElementById("btn-gd2-pause"),
    btnMute: document.getElementById("btn-gd2-mute"),
    btnResume: document.getElementById("btn-gd2-resume"),
    pauseOverlay: document.getElementById("gd2-pause-overlay"),
    dpadBtns: Array.from(document.querySelectorAll(".dpad-btn[data-dir]")),
    playerX: 50,
    playerY: 38,
    coinX: 320,
    coinY: 52,
    score: 0,
    paused: false,
    muted: false,
    activeDir: { up: false, down: false, left: false, right: false },
    keys: {},
    audioCtx: null,
    lastTs: 0
  };

  const gd2BadCtx = setupCrispCanvas(gd2.badCanvas, 440, 104);
  const gd2GoodCtx = setupCrispCanvas(gd2.goodCanvas, 440, 104);

  function playPickupSound() {
    if (gd2.muted) return;
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    try {
      if (!gd2.audioCtx) gd2.audioCtx = new AudioCtx();
      if (gd2.audioCtx.state === "suspended") gd2.audioCtx.resume();
      const osc = gd2.audioCtx.createOscillator();
      const gain = gd2.audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(660, gd2.audioCtx.currentTime);
      gain.gain.setValueAtTime(0.06, gd2.audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, gd2.audioCtx.currentTime + 0.12);
      osc.connect(gain);
      gain.connect(gd2.audioCtx.destination);
      osc.start();
      osc.stop(gd2.audioCtx.currentTime + 0.12);
    } catch (_) {
      // Safe fallback
    }
  }

  function drawGd2Bad() {
    gd2BadCtx.clearRect(0, 0, 440, 104);
    gd2BadCtx.fillStyle = "#1e293b";
    gd2BadCtx.fillRect(0, 0, 440, 104);
    gd2BadCtx.fillStyle = "#94a3b8";
    gd2BadCtx.fillRect(42, 38, 26, 26);
    gd2BadCtx.fillStyle = "#cbd5e1";
    gd2BadCtx.font = "13px sans-serif";
    gd2BadCtx.fillText("Cuma Panah keyboard (buntu di HP)", 82, 56);
  }

  function drawGd2Good() {
    gd2GoodCtx.clearRect(0, 0, 440, 104);
    gd2GoodCtx.fillStyle = "#0f172a";
    gd2GoodCtx.fillRect(0, 0, 440, 104);

    gd2GoodCtx.fillStyle = "#facc15";
    gd2GoodCtx.beginPath();
    gd2GoodCtx.arc(gd2.coinX, gd2.coinY, 10, 0, Math.PI * 2);
    gd2GoodCtx.fill();
    gd2GoodCtx.fillStyle = "#0f172a";
    gd2GoodCtx.font = "bold 11px sans-serif";
    gd2GoodCtx.fillText("$", gd2.coinX - 3, gd2.coinY + 4);

    gd2GoodCtx.fillStyle = "#38bdf8";
    gd2GoodCtx.fillRect(gd2.playerX, gd2.playerY, 26, 26);
    gd2GoodCtx.strokeStyle = "#ffffff";
    gd2GoodCtx.lineWidth = 2;
    gd2GoodCtx.strokeRect(gd2.playerX, gd2.playerY, 26, 26);
  }

  function respawnCoin() {
    gd2.coinX = 60 + Math.floor(Math.random() * 320);
    gd2.coinY = 20 + Math.floor(Math.random() * 64);
  }

  function stepGd2(ts) {
    if (!gd2.lastTs) gd2.lastTs = ts;
    const dt = Math.min((ts - gd2.lastTs) / 1000, 0.05);
    gd2.lastTs = ts;

    if (!gd2.paused) {
      let vx = 0;
      let vy = 0;
      if (gd2.activeDir.left || gd2.keys.ArrowLeft || gd2.keys.KeyA) vx -= 1;
      if (gd2.activeDir.right || gd2.keys.ArrowRight || gd2.keys.KeyD) vx += 1;
      if (gd2.activeDir.up || gd2.keys.ArrowUp || gd2.keys.KeyW) vy -= 1;
      if (gd2.activeDir.down || gd2.keys.ArrowDown || gd2.keys.KeyS) vy += 1;

      if (vx !== 0 && vy !== 0) {
        vx *= 0.7071;
        vy *= 0.7071;
      }

      const speed = 190;
      gd2.playerX = Math.max(8, Math.min(404, gd2.playerX + vx * speed * dt));
      gd2.playerY = Math.max(8, Math.min(70, gd2.playerY + vy * speed * dt));

      const dx = (gd2.playerX + 13) - gd2.coinX;
      const dy = (gd2.playerY + 13) - gd2.coinY;
      if (Math.hypot(dx, dy) < 25) {
        gd2.score += 1;
        gd2.scoreChip.textContent = "Koin: " + gd2.score;
        playPickupSound();
        respawnCoin();
      }
    }

    drawGd2Good();
    requestAnimationFrame(stepGd2);
  }

  function clearInputGd2() {
    gd2.keys = {};
    gd2.activeDir.up = false;
    gd2.activeDir.down = false;
    gd2.activeDir.left = false;
    gd2.activeDir.right = false;
  }

  function setPausedGd2(nextPaused) {
    gd2.paused = nextPaused;
    gd2.pauseOverlay.hidden = !nextPaused;
    gd2.btnPause.setAttribute("aria-pressed", String(nextPaused));
    gd2.btnPause.textContent = nextPaused ? "▶ Lanjut" : "⏸ Pause";
    if (nextPaused) {
      clearInputGd2();
      if (gd2.audioCtx && gd2.audioCtx.state === "running") {
        gd2.audioCtx.suspend().catch(function () {});
      }
    } else if (gd2.audioCtx && gd2.audioCtx.state === "suspended" && !gd2.muted) {
      gd2.audioCtx.resume().catch(function () {});
    }
  }

  function pauseOnInactive() {
    clearInputGd2();
    if (!gd2.paused) {
      setPausedGd2(true);
    }
  }

  document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
      pauseOnInactive();
    } else {
      gd1.lastTime = 0;
      gd2.lastTs = 0;
      gd3.lastTs = 0;
    }
  });
  window.addEventListener("blur", pauseOnInactive);

  gd2.btnPause.addEventListener("click", function () { setPausedGd2(!gd2.paused); });
  gd2.btnResume.addEventListener("click", function () { setPausedGd2(false); });
  gd2.btnMute.addEventListener("click", function () {
    gd2.muted = !gd2.muted;
    gd2.btnMute.setAttribute("aria-pressed", String(gd2.muted));
    gd2.btnMute.textContent = gd2.muted ? "🔇 Suara Off" : "🔊 Suara On";
  });

  gd2.dpadBtns.forEach(function (btn) {
    const dir = btn.dataset.dir;
    function press(e) {
      e.preventDefault();
      gd2.activeDir[dir] = true;
    }
    function release() {
      gd2.activeDir[dir] = false;
    }
    btn.addEventListener("pointerdown", press);
    btn.addEventListener("pointerup", release);
    btn.addEventListener("pointercancel", release);
    btn.addEventListener("pointerleave", release);
    btn.addEventListener("click", function () {
      const step = 22;
      if (!gd2.paused) {
        if (dir === "up") gd2.playerY = Math.max(8, gd2.playerY - step);
        if (dir === "down") gd2.playerY = Math.min(70, gd2.playerY + step);
        if (dir === "left") gd2.playerX = Math.max(8, gd2.playerX - step);
        if (dir === "right") gd2.playerX = Math.min(404, gd2.playerX + step);
      }
    });
  });

  window.addEventListener("keydown", function (e) {
    const gameCodes = ["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "KeyW", "KeyA", "KeyS", "KeyD", "Space"];
    if (document.activeElement === gd2.goodCanvas) {
      if (gameCodes.indexOf(e.code) !== -1) {
        e.preventDefault();
      }
      if ((e.code === "Escape" || e.code === "KeyP") && !e.repeat) {
        e.preventDefault();
        setPausedGd2(!gd2.paused);
      }
    }
    gd2.keys[e.code] = true;
  });

  window.addEventListener("keyup", function (e) {
    gd2.keys[e.code] = false;
  });

  drawGd2Bad();
  requestAnimationFrame(stepGd2);

  /* =========================================================
   * GAME DEMO 3: MEMORY LEAK vs OBJECT POOLING
   * ========================================================= */
  const gd3 = {
    btnFire: document.getElementById("btn-gd3-fire"),
    btnReset: document.getElementById("btn-gd3-reset"),
    badCount: document.getElementById("gd3-bad-count"),
    badFps: document.getElementById("gd3-bad-fps"),
    badStatus: document.getElementById("gd3-bad-status"),
    goodCount: document.getElementById("gd3-good-count"),
    goodFps: document.getElementById("gd3-good-fps"),
    goodStatus: document.getElementById("gd3-good-status"),
    badCanvas: document.getElementById("gd3-bad-canvas"),
    goodCanvas: document.getElementById("gd3-good-canvas"),
    badBullets: [],
    goodPool: Array.from({ length: 24 }, function () { return { active: false, x: 0, y: 0, vx: 0 }; }),
    badRenderTick: 0,
    lastTs: 0
  };

  const gd3BadCtx = setupCrispCanvas(gd3.badCanvas, 440, 96);
  const gd3GoodCtx = setupCrispCanvas(gd3.goodCanvas, 440, 96);

  function spawnBurst() {
    for (let i = 0; i < 150; i += 1) {
      gd3.badBullets.push({
        x: 24,
        y: 12 + (i % 10) * 7,
        vx: 150 + (i % 5) * 35
      });
    }

    let spawned = 0;
    for (let j = 0; j < gd3.goodPool.length && spawned < 24; j += 1) {
      if (!gd3.goodPool[j].active) {
        gd3.goodPool[j].active = true;
        gd3.goodPool[j].x = 24 + (spawned % 4) * 18;
        gd3.goodPool[j].y = 12 + (spawned % 6) * 12;
        gd3.goodPool[j].vx = 240;
        spawned += 1;
      }
    }

    gd3.badStatus.className = "alert-box alert-bad";
    gd3.badStatus.textContent = "Bocor! " + gd3.badBullets.length + " objek menumpuk. Game jadi patah-patah.";
    gd3.goodStatus.className = "alert-box alert-good";
    gd3.goodStatus.textContent = "Stabil maks 24 objek. FPS tetap mulus.";
  }

  function resetGd3() {
    gd3.badBullets = [];
    gd3.goodPool.forEach(function (b) { b.active = false; });
    gd3.badCount.textContent = "Objek Aktif: 0";
    gd3.badFps.textContent = "FPS: 60";
    gd3.badFps.className = "hud-chip";
    gd3.badStatus.className = "alert-box alert-warn";
    gd3.badStatus.textContent = "Klik Tembak 150 Peluru untuk lihat memori menumpuk.";

    gd3.goodCount.textContent = "Pool: 0 / 24";
    gd3.goodFps.textContent = "FPS: 60";
    gd3.goodStatus.className = "alert-box alert-good";
    gd3.goodStatus.textContent = "Peluru keluar layar langsung didaur ulang.";
  }

  function stepGd3(ts) {
    if (!gd3.lastTs) gd3.lastTs = ts;
    const dt = Math.min((ts - gd3.lastTs) / 1000, 0.05);
    gd3.lastTs = ts;

    gd3.badBullets.forEach(function (b) {
      b.x += b.vx * dt;
    });
    const isLagging = gd3.badBullets.length > 100;
    gd3.badRenderTick += 1;
    if (!isLagging || gd3.badRenderTick % 4 === 0) {
      gd3BadCtx.clearRect(0, 0, 440, 96);
      gd3BadCtx.fillStyle = "#0f172a";
      gd3BadCtx.fillRect(0, 0, 440, 96);
      gd3BadCtx.fillStyle = "#f97316";
      gd3.badBullets.forEach(function (b) {
        if (b.x <= 445) gd3BadCtx.fillRect(b.x, b.y, 10, 4);
      });
    }
    gd3.badCount.textContent = "Objek Aktif: " + gd3.badBullets.length + (isLagging ? " (Bocor!)" : "");
    gd3.badFps.textContent = isLagging ? "FPS: 18 (Lag!)" : "FPS: 60";
    gd3.badFps.className = isLagging ? "hud-chip hud-chip-bad" : "hud-chip";

    let activePoolCount = 0;
    gd3GoodCtx.clearRect(0, 0, 440, 96);
    gd3GoodCtx.fillStyle = "#0f172a";
    gd3GoodCtx.fillRect(0, 0, 440, 96);
    gd3GoodCtx.fillStyle = "#4ade80";
    gd3.goodPool.forEach(function (b) {
      if (!b.active) return;
      b.x += b.vx * dt;
      if (b.x > 440) {
        b.active = false;
      } else {
        activePoolCount += 1;
        gd3GoodCtx.fillRect(b.x, b.y, 12, 4);
      }
    });
    gd3.goodCount.textContent = "Pool: " + activePoolCount + " / 24";

    requestAnimationFrame(stepGd3);
  }

  gd3.btnFire.addEventListener("click", spawnBurst);
  gd3.btnReset.addEventListener("click", resetGd3);
  resetGd3();
  requestAnimationFrame(stepGd3);

  /* =========================================================
   * GAME DEMO 4: AUTO-PAUSE & CORRUPT SAVE RECOVERY
   * ========================================================= */
  const gd4 = {
    btnTab: document.getElementById("btn-gd4-tab"),
    btnSave: document.getElementById("btn-gd4-save"),
    btnReset: document.getElementById("btn-gd4-reset"),
    badStage: document.getElementById("gd4-bad-stage"),
    goodStage: document.getElementById("gd4-good-stage"),
    state: "playing"
  };

  function renderGd4() {
    clearEl(gd4.badStage);
    clearEl(gd4.goodStage);

    if (gd4.state === "playing" || gd4.state === "restored") {
      const badCard = makeEl("div", "empty-card");
      badCard.appendChild(makeEl("h3", "", "Sedang Main (Skor: 450)"));
      badCard.appendChild(makeEl("p", "", "Tanpa auto-pause dan tanpa proteksi save."));
      gd4.badStage.appendChild(badCard);

      if (gd4.state === "restored") {
        gd4.goodStage.appendChild(
          makeEl("div", "alert-box alert-good", "Game lanjut dengan aman (Skor: 450).")
        );
      }
      const goodCard = makeEl("div", "empty-card");
      goodCard.appendChild(makeEl("h3", "", "Sedang Main (Skor: 450)"));
      goodCard.appendChild(makeEl("p", "", "Auto-pause dan proteksi save aktif."));
      gd4.goodStage.appendChild(goodCard);
      return;
    }

    if (gd4.state === "tab") {
      gd4.badStage.appendChild(
        makeEl("div", "alert-box alert-bad", "Langsung Game Over! Musuh menabrak saat kamu pindah tab.")
      );
      gd4.badStage.appendChild(makeEl("p", "mini-sub", "Skor 450 langsung hilang."));

      gd4.goodStage.appendChild(
        makeEl("div", "alert-box alert-warn", "Game otomatis dijeda saat kamu pindah tab.")
      );
      const pauseBox = makeEl("div", "empty-card");
      pauseBox.appendChild(makeEl("h3", "", "Skor Aman (450)"));
      pauseBox.appendChild(makeEl("p", "", "Lanjut dari posisi terakhir."));
      const resumeBtn = makeEl("button", "btn btn-primary", "Lanjutkan");
      resumeBtn.type = "button";
      resumeBtn.addEventListener("click", function () {
        gd4.state = "restored";
        renderGd4();
      });
      pauseBox.appendChild(resumeBtn);
      gd4.goodStage.appendChild(pauseBox);
      return;
    }

    const crash = makeEl(
      "pre",
      "raw-crash",
      "Uncaught SyntaxError: Unexpected token '}' in JSON at position 14\n    at loadSaveData (save.js:9)\n    [LAYAR HITAM: GAME TIDAK BISA DIBUKA]"
    );
    gd4.badStage.appendChild(crash);

    gd4.goodStage.appendChild(
      makeEl("div", "alert-box alert-warn", "Save rusak terdeteksi. Otomatis dipulihkan tanpa crash.")
    );
    const recoverBox = makeEl("div", "empty-card");
    recoverBox.appendChild(makeEl("h3", "", "Game Tetap Bisa Jalan"));
    recoverBox.appendChild(makeEl("p", "", "Data rusak tidak bikin layar hitam."));
    const restartBtn = makeEl("button", "btn btn-primary", "Main Lagi");
    restartBtn.type = "button";
    restartBtn.addEventListener("click", function () {
      gd4.state = "restored";
      renderGd4();
    });
    recoverBox.appendChild(restartBtn);
    gd4.goodStage.appendChild(recoverBox);
  }

  gd4.btnTab.addEventListener("click", function () {
    gd4.state = "tab";
    renderGd4();
  });
  gd4.btnSave.addEventListener("click", function () {
    gd4.state = "save";
    renderGd4();
  });
  gd4.btnReset.addEventListener("click", function () {
    gd4.state = "playing";
    renderGd4();
  });
  renderGd4();

  /* =========================================================
   * DEVELOPER CHECKLIST & COPY COMMAND
   * ========================================================= */
  const devBody = document.getElementById("dev-game-checklist-tbody");
  GAME_CHECKLIST_15.forEach(function (row) {
    const tr = document.createElement("tr");
    tr.appendChild(makeEl("td", "", String(row[0])));
    tr.appendChild(makeEl("td", "", row[1]));
    tr.appendChild(makeEl("td", "", row[2]));
    tr.appendChild(makeEl("td", "", "Gagal"));
    tr.appendChild(makeEl("td", "", "Lolos"));
    devBody.appendChild(tr);
  });

  function initStickyNavHighlight() {
    const pills = Array.from(document.querySelectorAll(".nav-pill[href^='#']"));
    const sections = pills
      .map(function (p) { return document.getElementById(p.getAttribute("href").slice(1)); })
      .filter(Boolean);

    function setActive(id) {
      pills.forEach(function (pill) {
        const match = pill.getAttribute("href") === "#" + id;
        pill.classList.toggle("is-active", match);
        if (match && pill.scrollIntoView) {
          pill.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
        }
      });
    }

    pills.forEach(function (pill) {
      pill.addEventListener("click", function () {
        setActive(pill.getAttribute("href").slice(1));
      });
    });

    if ("IntersectionObserver" in window && sections.length > 0) {
      const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            setActive(entry.target.id);
          }
        });
      }, { rootMargin: "-25% 0px -60% 0px", threshold: 0.01 });

      sections.forEach(function (sec) { observer.observe(sec); });
    }
  }

  initStickyNavHighlight();
})();
