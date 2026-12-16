(function () {
  "use strict";

  const PRODUCTS_SAMPLE = [
    { name: "Kopi Arabika Gayo 250g", price: "Rp 85.000" },
    { name: "Template Notion Finance", price: "Rp 49.000" },
    { name: "Stand Laptop Aluminium", price: "Rp 145.000" }
  ];

  const CHECKLIST_15 = [
    [1, "UI/UX", "Seluruh aksi utama punya 4 Feedback States (Loading, Success, Error, Empty)."],
    [2, "UI/UX", "Kontras warna teks memenuhi WCAG 2.1 AA (minimal 4.5:1)."],
    [3, "UI/UX", "Layout responsif di layar HP (< 768px) & desktop dengan touch target >= 44px."],
    [4, "Arsitektur", "Pemisahan UI, Business Logic (Service), dan Data Access (Repository)."],
    [5, "Database", "Kolom Foreign Key & pencarian utama memiliki INDEX + normalisasi 3NF."],
    [6, "Kebersihan", "Zero console.log, zero dead code, dan tersedia file .env.example."],
    [7, "Keamanan", "Tidak ada API Key atau rahasia hardcoded di repositori."],
    [8, "Keamanan", "Validasi & sanitasi input berlapis (client + server) anti XSS/SQLi."],
    [9, "Keamanan", "RBAC/RLS aktif & token dikelola via cookie HttpOnly/Secure/SameSite."],
    [10, "Performa", "Gambar dikompresi WebP/AVIF dan media di-lazy load."],
    [11, "Performa", "API dengan daftar > 20 baris wajib memakai paginasi + anti N+1 query."],
    [12, "Performa", "Target Google Web Vitals: LCP < 2.5s, CLS < 0.1, INP < 200ms."],
    [13, "QA", "Pengujian skenario utama (Happy Path) berjalan lancar."],
    [14, "QA", "Pengujian skenario negatif (double submit, input salah, offline) tertangani."],
    [15, "Operasional", "Backup database terjadwal & error monitoring (mis. Sentry) aktif."]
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

  /* =========================
   * DEMO 1: DOUBLE ORDER
   * ========================= */
  const d1 = {
    runBtn: document.getElementById("btn-demo1-run"),
    resetBtn: document.getElementById("btn-demo1-reset"),
    badBtn: document.getElementById("d1-bad-btn"),
    badResult: document.getElementById("d1-bad-result"),
    goodBtn: document.getElementById("d1-good-btn"),
    goodSpinner: document.getElementById("d1-good-spinner"),
    goodBtnText: document.getElementById("d1-good-btn-text"),
    goodResult: document.getElementById("d1-good-result"),
    timers: [],
    badOrders: 0,
    goodLocked: false,
    goodOrders: 0
  };

  function clearDemo1Timers() {
    d1.timers.forEach(function (t) { clearTimeout(t); });
    d1.timers = [];
  }

  function renderDemo1() {
    clearEl(d1.badResult);
    clearEl(d1.goodResult);

    if (d1.badOrders > 0) {
      const total = "Rp " + (d1.badOrders * 85000).toLocaleString("id-ID");
      const banner = makeEl(
        "div",
        d1.badOrders > 1 ? "alert-box alert-bad" : "alert-box alert-warn",
        d1.badOrders > 1
          ? "Pesanan dobel (" + d1.badOrders + "x). Saldo terpotong " + total + "."
          : "1 pesanan masuk tanpa notifikasi."
      );
      d1.badResult.appendChild(banner);

      for (let i = 1; i <= d1.badOrders; i += 1) {
        const row = makeEl("div", "order-row");
        row.appendChild(makeEl("span", "", "Order #" + (100 + i) + " · Kopi Arabika Gayo"));
        row.appendChild(makeEl("strong", "", "Rp 85.000"));
        d1.badResult.appendChild(row);
      }
    }

    if (d1.goodOrders > 0) {
      d1.goodResult.appendChild(
        makeEl("div", "alert-box alert-good", "Berhasil. Cuma 1 transaksi masuk (Rp 85.000).")
      );
      const row = makeEl("div", "order-row");
      row.appendChild(makeEl("span", "", "Order #101 · Kopi Arabika Gayo"));
      row.appendChild(makeEl("strong", "", "Rp 85.000"));
      d1.goodResult.appendChild(row);
    }
  }

  function clickBadCheckout() {
    const t = setTimeout(function () {
      d1.badOrders += 1;
      renderDemo1();
    }, 850);
    d1.timers.push(t);
  }

  function clickGoodCheckout() {
    if (d1.goodLocked) return;
    d1.goodLocked = true;
    d1.goodBtn.disabled = true;
    d1.goodSpinner.hidden = false;
    d1.goodBtnText.textContent = "Memproses...";

    const t = setTimeout(function () {
      d1.goodLocked = false;
      d1.goodBtn.disabled = false;
      d1.goodSpinner.hidden = true;
      d1.goodBtnText.textContent = "Bayar Rp 85.000";
      d1.goodOrders = 1;
      renderDemo1();
    }, 950);
    d1.timers.push(t);
  }

  function resetDemo1() {
    clearDemo1Timers();
    d1.badOrders = 0;
    d1.goodOrders = 0;
    d1.goodLocked = false;
    d1.goodBtn.disabled = false;
    d1.goodSpinner.hidden = true;
    d1.goodBtnText.textContent = "Bayar Rp 85.000";
    renderDemo1();
  }

  d1.badBtn.addEventListener("click", clickBadCheckout);
  d1.goodBtn.addEventListener("click", clickGoodCheckout);
  d1.runBtn.addEventListener("click", function () {
    resetDemo1();
    clickBadCheckout();
    clickGoodCheckout();
    const secondTap = setTimeout(function () {
      clickBadCheckout();
      clickGoodCheckout();
    }, 180);
    d1.timers.push(secondTap);
  });
  d1.resetBtn.addEventListener("click", resetDemo1);

  /* =========================
   * DEMO 2: 4 FEEDBACK STATES
   * ========================= */
  const d2 = {
    pills: Array.from(document.querySelectorAll(".pill-btn[data-d2-state]")),
    badTag: document.getElementById("d2-bad-tag"),
    goodTag: document.getElementById("d2-good-tag"),
    badStage: document.getElementById("d2-bad-stage"),
    goodStage: document.getElementById("d2-good-stage")
  };

  function renderDemo2(stateName) {
    d2.pills.forEach(function (btn) {
      btn.classList.toggle("is-active", btn.dataset.d2State === stateName);
    });

    clearEl(d2.badStage);
    clearEl(d2.goodStage);

    if (stateName === "loading") {
      d2.badTag.textContent = "Layar diam saja";
      d2.goodTag.textContent = "Ada skeleton loading";

      d2.badStage.appendChild(makeEl("div", "blank-box", "(Diam tanpa tanda memuat)"));

      const skel = makeEl("div", "skeleton-stack");
      skel.appendChild(makeEl("div", "skeleton-line"));
      skel.appendChild(makeEl("div", "skeleton-line"));
      skel.appendChild(makeEl("div", "skeleton-line"));
      d2.goodStage.appendChild(skel);
      return;
    }

    if (stateName === "success") {
      d2.badTag.textContent = "Tanpa notifikasi";
      d2.goodTag.textContent = "Ada notif sukses";

      const badRow = makeEl("div", "order-row");
      badRow.appendChild(makeEl("span", "", "Produk tersimpan"));
      d2.badStage.appendChild(badRow);
      d2.badStage.appendChild(makeEl("p", "mini-sub", "User bingung: sudah tersimpan belum?"));

      d2.goodStage.appendChild(makeEl("div", "alert-box alert-good", "Produk berhasil disimpan."));
      const goodRow = makeEl("div", "order-row");
      goodRow.appendChild(makeEl("span", "", "Kopi Arabika Gayo"));
      goodRow.appendChild(makeEl("strong", "", "Rp 85.000"));
      d2.goodStage.appendChild(goodRow);
      return;
    }

    if (stateName === "error") {
      d2.badTag.textContent = "Kode error mentah";
      d2.goodTag.textContent = "Pesan jelas + tombol ulang";

      d2.badStage.appendChild(makeEl("div", "alert-box alert-bad", "ERROR 500: ECONNREFUSED 127.0.0.1:5432"));

      const errCard = makeEl("div", "empty-card");
      errCard.appendChild(makeEl("h3", "", "Gagal Menyimpan"));
      errCard.appendChild(makeEl("p", "", "Periksa internet lalu coba lagi."));
      const retry = makeEl("button", "btn btn-primary", "Coba Lagi");
      retry.type = "button";
      retry.addEventListener("click", function () { renderDemo2("success"); });
      errCard.appendChild(retry);
      d2.goodStage.appendChild(errCard);
      return;
    }

    d2.badTag.textContent = "Layar kosong";
    d2.goodTag.textContent = "Ada panduan + tombol";

    d2.badStage.appendChild(makeEl("div", "blank-box", ""));

    const emptyCard = makeEl("div", "empty-card");
    emptyCard.appendChild(makeEl("h3", "", "Belum Ada Produk"));
    emptyCard.appendChild(makeEl("p", "", "Tambahkan produk pertamamu sekarang."));
    const cta = makeEl("button", "btn btn-primary", "+ Tambah Produk");
    cta.type = "button";
    cta.addEventListener("click", function () { renderDemo2("success"); });
    emptyCard.appendChild(cta);
    d2.goodStage.appendChild(emptyCard);
  }

  d2.pills.forEach(function (btn) {
    btn.addEventListener("click", function () {
      renderDemo2(btn.dataset.d2State);
    });
  });
  renderDemo2("empty");

  /* =========================
   * DEMO 3: MOBILE VIEWPORT CALLOUTS
   * ========================= */
  const d3 = {
    toggleBtn: document.getElementById("btn-demo3-highlight"),
    badCallouts: document.getElementById("d3-bad-callouts"),
    goodCallouts: document.getElementById("d3-good-callouts"),
    visible: true
  };

  d3.toggleBtn.addEventListener("click", function () {
    d3.visible = !d3.visible;
    d3.badCallouts.hidden = !d3.visible;
    d3.goodCallouts.hidden = !d3.visible;
    d3.toggleBtn.setAttribute("aria-pressed", String(d3.visible));
    d3.toggleBtn.textContent = d3.visible
      ? "Sembunyikan Catatan"
      : "Tampilkan Catatan";
  });

  /* =========================
   * DEMO 4: OFFLINE / SERVER ERROR
   * ========================= */
  const d4 = {
    runBtn: document.getElementById("btn-demo4-run"),
    resetBtn: document.getElementById("btn-demo4-reset"),
    badStage: document.getElementById("d4-bad-stage"),
    goodStage: document.getElementById("d4-good-stage"),
    broken: false,
    recoveredMsg: ""
  };

  function renderDemo4() {
    clearEl(d4.badStage);
    clearEl(d4.goodStage);

    if (!d4.broken) {
      if (d4.recoveredMsg) {
        d4.goodStage.appendChild(makeEl("div", "alert-box alert-good", d4.recoveredMsg));
      }
      PRODUCTS_SAMPLE.forEach(function (item) {
        const bRow = makeEl("div", "order-row");
        bRow.appendChild(makeEl("span", "", item.name));
        bRow.appendChild(makeEl("strong", "", item.price));
        d4.badStage.appendChild(bRow);

        const gRow = makeEl("div", "order-row");
        gRow.appendChild(makeEl("span", "", item.name));
        gRow.appendChild(makeEl("strong", "", item.price));
        d4.goodStage.appendChild(gRow);
      });
      return;
    }

    const crash = makeEl(
      "pre",
      "raw-crash",
      "Uncaught TypeError: Cannot read properties of undefined (reading 'map')\n    at ProductList (App.jsx:42:18)\n    ERR_INTERNET_DISCONNECTED"
    );
    d4.badStage.appendChild(crash);

    d4.goodStage.appendChild(
      makeEl("div", "alert-box alert-warn", "Internet putus. Data kamu tetap aman.")
    );
    const recoverBox = makeEl("div", "empty-card");
    recoverBox.appendChild(makeEl("h3", "", "Gagal Memuat Data"));
    recoverBox.appendChild(makeEl("p", "", "Cek sinyal lalu tekan Coba Lagi."));
    const retryBtn = makeEl("button", "btn btn-primary", "Coba Lagi");
    retryBtn.type = "button";
    retryBtn.addEventListener("click", function () {
      d4.broken = false;
      d4.recoveredMsg = "Koneksi kembali normal.";
      renderDemo4();
    });
    recoverBox.appendChild(retryBtn);
    d4.goodStage.appendChild(recoverBox);
  }

  d4.runBtn.addEventListener("click", function () {
    d4.broken = true;
    d4.recoveredMsg = "";
    renderDemo4();
  });
  d4.resetBtn.addEventListener("click", function () {
    d4.broken = false;
    d4.recoveredMsg = "";
    renderDemo4();
  });
  renderDemo4();

  /* =========================
   * DEMO 5: XSS & NEGATIVE PRICE
   * ========================= */
  const d5 = {
    runBtn: document.getElementById("btn-demo5-run"),
    resetBtn: document.getElementById("btn-demo5-reset"),
    badName: document.getElementById("d5-bad-name"),
    badPrice: document.getElementById("d5-bad-price"),
    badResult: document.getElementById("d5-bad-result"),
    goodName: document.getElementById("d5-good-name"),
    goodPrice: document.getElementById("d5-good-price"),
    goodNameErr: document.getElementById("d5-good-name-err"),
    goodPriceErr: document.getElementById("d5-good-price-err"),
    goodResult: document.getElementById("d5-good-result")
  };

  function resetDemo5() {
    d5.badName.value = "Kopi Gayo 250g";
    d5.badPrice.value = "85000";
    d5.goodName.value = "Kopi Gayo 250g";
    d5.goodPrice.value = "85000";
    d5.goodNameErr.hidden = true;
    d5.goodPriceErr.hidden = true;
    clearEl(d5.badResult);
    clearEl(d5.goodResult);
    d5.goodResult.appendChild(
      makeEl("div", "alert-box alert-good", "Siap mengecek input sebelum disimpan.")
    );
  }

  d5.runBtn.addEventListener("click", function () {
    const evilPayload = "<img src=x onerror=alert('XSS')>";
    const badPrice = "-50000";

    d5.badName.value = evilPayload;
    d5.badPrice.value = badPrice;
    d5.goodName.value = evilPayload;
    d5.goodPrice.value = badPrice;

    clearEl(d5.badResult);
    d5.badResult.appendChild(
      makeEl(
        "div",
        "alert-box alert-bad",
        "Lolos masuk! Harga jadi minus dan script jahat tidak diblokir."
      )
    );
    const leakedRow = makeEl("div", "order-row");
    leakedRow.appendChild(makeEl("span", "", evilPayload));
    leakedRow.appendChild(makeEl("strong", "", "-Rp 50.000"));
    d5.badResult.appendChild(leakedRow);

    d5.goodNameErr.textContent = "Karakter berbahaya (<, >) diblokir.";
    d5.goodNameErr.hidden = false;
    d5.goodPriceErr.textContent = "Harga harus lebih dari Rp 0.";
    d5.goodPriceErr.hidden = false;

    clearEl(d5.goodResult);
    d5.goodResult.appendChild(
      makeEl(
        "div",
        "alert-box alert-good",
        "Ditolak otomatis. Input berbahaya tidak bisa masuk."
      )
    );
  });

  d5.resetBtn.addEventListener("click", resetDemo5);
  resetDemo5();

  /* =========================
   * DEVELOPER CHECKLIST & COPY BUTTON
   * ========================= */
  const checklistBody = document.getElementById("dev-checklist-tbody");
  CHECKLIST_15.forEach(function (row) {
    const tr = document.createElement("tr");
    tr.appendChild(makeEl("td", "", String(row[0])));
    tr.appendChild(makeEl("td", "", row[1]));
    tr.appendChild(makeEl("td", "", row[2]));
    tr.appendChild(makeEl("td", "", row[0] === 13 ? "Lolos" : "Gagal"));
    tr.appendChild(makeEl("td", "", "Lolos"));
    checklistBody.appendChild(tr);
  });

  /* =========================
   * STICKY NAV ACTIVE STATE
   * ========================= */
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
