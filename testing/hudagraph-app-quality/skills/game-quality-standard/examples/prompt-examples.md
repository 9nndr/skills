# Contoh Prompt Pengujian Skill Game

Gunakan contoh-contoh prompt berikut untuk menguji efektivitas `game-quality-standard` pada AI Agent Anda.

---

### Skenario 1: Membuat Game Cross-Platform (Mobile + Desktop)

> **Prompt:**
> "Buatkan mini game Space Shooter 2D menggunakan HTML5 Canvas dan JavaScript yang bisa dimainkan di HP maupun Laptop. Terapkan seluruh aturan di `game-quality-standard`: gunakan `deltaTime` ter-clamp, Object Pooling untuk peluru, kontrol WASD + Panah di Desktop, serta tombol virtual minimal 48x48px dengan `touch-action: none` di HP."

---

### Skenario 2: Audit FPS Drop, Memory Leak & Masalah Layar HP

> **Prompt:**
> "Game HTML5 Canvas saya makin lama makin patah-patah di HP, tombol loncat sering nge-zoom layar, dan di monitor 144Hz karakternya jalan terlalu cepat. Audit kode game berikut menggunakan `game-quality-standard` dan perbaiki masalah game loop, memori, serta kontrol sentuhnya."

---

### Skenario 3: Merancang Save System Aman & Anti-Cheat Leaderboard

> **Prompt:**
> "Saya ingin menyimpan high score lokal pemain dan mengirim skor ke leaderboard online. Terapkan `game-quality-standard` untuk membuat fungsi save/load lokal yang aman jika data korup (`schemaVersion` + fallback), serta rancang arsitektur pengiriman skor online agar tidak mudah ditembak langsung dari Inspect Element."

---

### Skenario 4: Go-Live Readiness Audit Sebelum Rilis Game

> **Prompt:**
> "Kami mau publish game indie ini ke web dan Android minggu depan. Tolong evaluasi codebase game ini menggunakan 15-poin `references/game-go-live-checklist.md` dari skill `game-quality-standard`, lalu buat daftar temuan yang wajib diperbaiki sebelum rilis."
