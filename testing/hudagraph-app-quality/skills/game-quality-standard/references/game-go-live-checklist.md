# Game Go-Live Readiness Checklist (Mobile & Desktop)

Daftar periksa 15 poin untuk memastikan game siap dirilis ke pengguna nyata tanpa bug layar, lag parah, atau save data korup.

| No | Kategori | Kriteria Standar Kualitas Game | Status | Catatan / Bukti Verifikasi |
|---|---|---|---|---|
| 1 | Game Loop | Seluruh pergerakan & fisika memakai `deltaTime` ter-clamp (bukan frame-based / `setInterval`). | [ ] | |
| 2 | Game Loop | Game otomatis masuk ke status **Pause** saat pindah tab, kehilangan fokus, atau app ke background. | [ ] | |
| 3 | Kontrol Mobile | Tombol sentuh virtual minimal `48x48px`, `touch-action: none`, `user-select: none`, & hormati Safe Area. | [ ] | |
| 4 | Kontrol Desktop | Mendukung **WASD + Arrow Keys**, `Esc/P` untuk Pause, dan mencegah `Space`/Panah menggulir halaman. | [ ] | |
| 5 | Alur & Audio | Siklus lengkap (Menu → Main → Pause → Game Over → Restart `<= 2 klik`), ada tombol Mute & Audio Unlock. | [ ] | |
| 6 | Performa | Memakai **Object Pooling** & *culling* objek keluar layar untuk mencegah memory leak & lag spike. | [ ] | |
| 7 | Performa | Seluruh aset utama di-preload dengan Loading Progress Bar sebelum gameplay dimulai. | [ ] | |
| 8 | Performa | `devicePixelRatio` dibatasi maks `2` di mobile, aset terkompresi, & 0 `console.log` di dalam loop. | [ ] | |
| 9 | Save System | Save lokal memiliki `schemaVersion`, dibungkus `try/catch`, & aman saat JSON korup/penuh. | [ ] | |
| 10 | Keamanan | Skor online / leaderboard / ekonomi item divalidasi di server (bukan percaya mentah dari client). | [ ] | |
| 11 | Keamanan | Tidak ada API Key atau rahasia hardcoded di dalam kode client game. | [ ] | |
| 12 | Aksesibilitas | Elemen penting *colorblind-safe* (pakai bentuk/ikon, bukan warna saja) & ada opsi kurangi *screen shake*. | [ ] | |
| 13 | QA Playtest | Lulus uji negatif: spam input, pause-resume cepat, pindah tab, resize layar, dan koneksi offline. | [ ] | |
| 14 | Rilis Platform | Mobile: ukuran bundle ringan & Android Back Button ditangani; Desktop/Web: adaptif berbagai rasio layar. | [ ] | |
| 15 | Operasional | Error tracking (mis. Sentry) terpasang untuk memantau runtime crash di produksi. | [ ] | |
