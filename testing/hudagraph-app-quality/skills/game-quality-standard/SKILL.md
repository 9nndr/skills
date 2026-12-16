---
name: game-quality-standard
description: >-
  Gunakan skill ini saat merancang, membangun, mengoptimalkan, mereview, atau mengaudit
  game versi Mobile (Android/iOS/Mobile Web) maupun Desktop (PC/Web/HTML5 Canvas/Phaser/
  Three.js/Unity/Godot) sebelum dirilis ke produksi.
---

# Standards & Guidelines for Production-Ready Games (Mobile & Desktop)

Panduan standar kualitas pengembangan game lintas platform (**Mobile & Desktop**) agar game tidak hanya jalan di mesin developer, tetapi mulus, nyaman dimainkan di layar sentuh maupun keyboard/mouse, bebas lag, aman dari kecurangan dasar, dan siap rilis.

## 1. Standar Game Loop, Framerate & Fisika

* **Pergerakan Wajib Berbasis `deltaTime`:**
  * Seluruh pergerakan posisi, kecepatan, timer, dan simulasi fisika **WAJIB** menggunakan **`deltaTime` (`dt`)** yang dibatasi (*clamped*, misalnya `Math.min(dt, 0.05)` detik) atau *fixed timestep* (`1/60s`).
  * **DILARANG KERAS** memakai pergerakan berbasis frame mentah (mis. `player.x += 5` tanpa `dt`) atau `setInterval` untuk game loop, karena akan membuat game berjalan `2.4x` lebih cepat di monitor `144Hz` dibanding HP `60Hz`.
* **Pemisahan `update(dt)` dan `render()`:**
  * Pisahkan logika simulasi (`update(dt)`) dari fungsi menggambar (`render()`), gunakan `requestAnimationFrame` (di web) atau lifecycle loop resmi engine (Unity `Update`/`FixedUpdate`, Godot `_process`/`_physics_process`).
* **Auto-Pause Wajib Saat Tidak Aktif:**
  * Game **WAJIB** menjeda gameplay dan mematikan sementara audio saat tab browser tidak terlihat (`visibilitychange`), jendela kehilangan fokus (`blur`), atau aplikasi masuk ke latar belakang di HP (mis. ada panggilan masuk).
  * Ketika pemain kembali, tampilkan overlay **Pause** (`Lanjutkan`) — jangan langsung melanjutkan permainan tanpa aba-aba.

## 2. Standar Kontrol, UI/UX & Game Feel (Mobile vs Desktop)

* **Standar Mobile (Touch & Layar Kecil):**
  * **Area Sentuh & Ergonomi:** Ukuran tombol kontrol virtual (D-Pad, joystick, tombol aksi) minimal **`48 x 48` piksel** dan ditempatkan di area jangkauan jempol (*thumb zone*).
  * **Anti-Scroll / Anti-Zoom Tidak Sengaja:** Pada canvas dan tombol sentuh web mobile, wajib terapkan CSS `touch-action: none` dan `user-select: none`.
  * **Safe Area & Orientasi:** Hormati area poni/notch/home indicator (`env(safe-area-inset-*)` atau Safe Area engine) dan kunci atau tangani perubahan orientasi Portrait/Landscape dengan rapi.
  * **Multi-Touch:** Game aksi wajib mendukung input sentuh bersamaan (misalnya jempol kiri menggerakkan karakter sambil jempol kanan menembak/melompat).
* **Standar Desktop (Keyboard, Mouse & Layar Lebar):**
  * **Dual Input Keyboard:** Untuk kontrol arah, dukung **WASD** dan **Arrow Keys** sekaligus secara bawaan (atau sediakan *key remapping*).
  * **Cegah Scroll Hijack:** Pada game web, cegah tombol `Space`, `ArrowUp`, `ArrowDown`, `ArrowLeft`, `ArrowRight` menggulir halaman browser (`event.preventDefault()`) saat game aktif.
  * **Kontrol Sistem & Layar:** Sediakan pintasan **`Esc` atau `P`** untuk Pause, dukungan mode Fullscreen, serta adaptasi berbagai rasio layar (`16:9`, `16:10`, ultrawide) tanpa memotong elemen HUD penting.
* **Alur Game & Game Feel:**
  * Terapkan alur lengkap: **Main Menu → Gameplay → Pause → Game Over → Instant Restart (`<= 2 klik`)**.
  * Berikan feedback visual dan audio instan (*hitstop*, flash, partikel, atau getar ringan) saat skor bertambah, menabrak, atau kalah.
  * Wajib sediakan tombol **Mute / Pengaturan Volume** yang mudah dijangkau dan patuhi aturan **Audio Unlock** (baru inisialisasi/putar AudioContext setelah klik/tap pertama pengguna agar tidak diblokir iOS/Chrome).

## 3. Standar Performa, Memori & Manajemen Aset

* **Object Pooling & Culling (Anti Memory Leak):**
  * Objek yang sering muncul dan hilang (peluru, partikel, musuh, pop-up angka) **WAJIB** didaur ulang menggunakan **Object Pooling** atau dihapus bersih (*despawn/culling*) begitu keluar dari area pandang/layar.
  * Hindari alokasi array/objek besar berulang di dalam loop `update`/`render` yang memicu *Garbage Collection stutter*.
* **Asset Preloading & Progress Bar:**
  * Seluruh gambar/sprite, font, dan audio utama **WAJIB** di-preload terlebih dahulu dengan tampilan **Loading Progress Bar** sebelum gameplay dimulai.
* **Optimasi GPU & Baterai Mobile:**
  * Batasi skala resolusi render `devicePixelRatio` maksimal **`2`** (`Math.min(window.devicePixelRatio || 1, 2)`) agar GPU HP berlayar `3x`/`4x` DPR tidak cepat panas dan drop FPS.
  * Kompresi sprite/tekstur ke format modern (`WebP`, *sprite atlas*, `ETC2`/`ASTC`) dan audio ke `OGG`/`MP3`/`AAC`.
  * **DILARANG** meninggalkan `console.log` di dalam loop `update`/`render`.

## 4. Standar Save System, State & Keamanan (Anti-Cheat Dasar)

* **Save Data Aman & Anti-Crash:**
  * Data simpanan lokal (`localStorage`, `IndexedDB`, `PlayerPrefs`, file JSON) **WAJIB** memiliki **`schemaVersion`**, dibungkus blok **`try/catch`**, dan memiliki **fallback aman** ke kondisi awal jika data korup, dimodifikasi, atau kapasitas penyimpanan penuh.
* **Anti-Cheat Dasar untuk Skor & Ekonomi Online:**
  * Untuk leaderboard online, mata uang virtual, atau mode multiplayer, terapkan prinsip **Server-Authoritative Validation**.
  * **DILARANG KERAS** mempercayai skor akhir, jumlah koin, atau nilai *damage* yang dikirim mentah dari client tanpa validasi durasi, *signature*, atau verifikasi logika di server.
* **Keamanan Kredensial:**
  * **DILARANG** menyimpan API Key, secret server, atau token admin secara *hardcoded* di dalam kode client game.

## 5. Standar Aksesibilitas Game, QA Playtest & Kesiapan Rilis

* **Aksesibilitas Pemain:**
  * Jangan hanya mengandalkan perbedaan warna (*colorblind-safe*): bedakan musuh, item, atau status berbahaya menggunakan kombinasi **bentuk, ikon, atau pola**.
  * Sediakan opsi mematikan efek getar layar (*screen shake*) dan hormati preferensi `prefers-reduced-motion`.
  * Pastikan teks HUD, skor, dan tombol terbaca jelas di layar HP kecil dengan rasio kontras memadai.
* **Negative Playtest (Uji Kondisi Ekstrem):**
  * Wajib uji skenario: spam tombol klik/tap cepat, tekan Pause-Resume berulang, pindah tab / terima panggilan lalu kembali, ubah ukuran layar/orientasi mendadak, dan putus koneksi internet saat game menyimpan skor.
* **Kesiapan Rilis Store & Web:**
  * **Mobile:** Pastikan ukuran unduhan awal ramping, ikon & *splash screen* lengkap, dan tombol *Back* Android ditangani dengan benar (buka dialog Pause/Konfirmasi Keluar, bukan langsung menutup aplikasi).
  * **Desktop / Web:** Pastikan kompatibel di ukuran jendela berbeda dan terhubung dengan pelacakan error produksi (mis. Sentry) untuk menangkap *runtime crash*.

## 6. Protokol Cara Kerja AI Agent

1. **Identifikasi Target & Engine:** Sebelum menulis kode game, pastikan target platform (**Mobile**, **Desktop**, atau **Cross-Platform**) dan engine/stack yang digunakan.
2. **Peringatan Proaktif:** Jika pengguna meminta pola berbahaya — seperti menggerakkan karakter tanpa `deltaTime`, memakai `setInterval` untuk loop game, melupakan `touch-action: none` di mobile, membuat partikel/peluru baru tanpa pooling, atau mengirim skor leaderboard mentah ke backend — **berikan peringatan proaktif** beserta solusi yang sesuai standar.
3. **Audit Otomatis (Opsional):** Jika Node.js tersedia, jalankan `node <folder-skill-ini>/scripts/audit.mjs <root-project> --profile game` untuk pemindaian cepat (`setInterval` loop, DPR tanpa batas, `touch-action`, secret, `console.log`). Hasilnya **heuristik**: konfirmasi setiap temuan dengan membaca kodenya.
4. **Delivery Gate:** Wajib dijalankan sebelum menyerahkan hasil (lihat bagian 7).
5. **Checklist Go-Live Game:** Untuk evaluasi menyeluruh sebelum rilis, gunakan [references/game-go-live-checklist.md](./references/game-go-live-checklist.md). Contoh prompt ada di [examples/prompt-examples.md](./examples/prompt-examples.md).

## 7. Delivery Gate (Wajib Sebelum Menyerahkan Hasil)

Setiap item dilaporkan sebagai `PASS`, `FAIL`, atau `N/A`, dan **setiap `PASS` wajib disertai bukti konkret** (path file + baris, nama fungsi, atau hasil perintah yang benar-benar dijalankan). "Sudah aman" tanpa bukti dihitung `FAIL`.

**Hard Gate (memblokir):** Jika ada satu saja `FAIL`, jangan nyatakan selesai. Perbaiki dulu, lalu jalankan ulang gate.

- **G1 Framerate-Independent:** Semua gerakan, timer, dan fisika memakai `deltaTime` ter-clamp atau *fixed timestep*; tidak ada `setInterval` sebagai game loop.
- **G2 Auto-Pause:** Game berhenti + audio senyap saat `visibilitychange`/`blur`/background, dan kembali lewat overlay Pause.
- **G3 Kontrol Sesuai Target:** Mobile: tombol `>= 48px` + `touch-action: none`. Desktop: WASD + Arrow, `Esc`/`P`, dan `Space`/panah tidak menggulir halaman.
- **G4 Tanpa Leak:** Objek yang sering spawn (peluru, partikel, musuh) di-pool atau di-despawn saat keluar layar; tidak ada alokasi besar per frame.
- **G5 Save Aman:** Save lokal punya `schemaVersion`, dibungkus `try/catch`, dan jatuh ke state awal saat data korup.
- **G6 Server-Authoritative:** Skor/koin/leaderboard online divalidasi server; tidak ada secret di kode client. (`N/A` jika game murni offline.)
- **G7 Terverifikasi:** Game benar-benar dijalankan; sebutkan cara uji (mis. tes pindah tab, spam tombol). Jika tidak bisa dijalankan di lingkungan ini, tulis `FAIL: belum diverifikasi` beserta langkah yang harus user jalankan.

**Rekomendasi (tidak memblokir, tetap dilaporkan):** preload + progress bar, DPR maks `2`, Mute + Audio Unlock, safe area, restart `<= 2 klik`, *colorblind-safe*, opsi kurangi *screen shake*, bebas `console.log` di loop, error tracking.

**Format laporan:**

- **Full** (game baru, mode/level baru, audit rilis): satu baris per item G1–G7, lalu daftar Rekomendasi yang belum terpenuhi.
- **Scoped** (edit kecil: satu mekanik, satu bug): hanya item yang disentuh perubahan, plus satu baris `Tidak tersentuh: G…`. Format ini **tidak boleh** dipakai untuk melewati item yang bisa rusak oleh perubahan (mis. ubah gerakan tetap menyentuh G1, ubah spawn musuh tetap menyentuh G4).

Contoh baris yang benar: `G1 PASS: src/game/loop.js:22 dt = Math.min((now - last) / 1000, 0.05); player.x += speed * dt`.
