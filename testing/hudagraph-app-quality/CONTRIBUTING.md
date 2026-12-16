# Kontribusi ke `hudagraph/app-quality`

Terima kasih sudah tertarik ikut membangun standar kualitas aplikasi untuk komunitas developer & vibe coder Indonesia!

## Cara Berkontribusi

1. **Usulkan Aturan atau Skill Baru (Issue):**
   Buka [GitHub Issue](https://github.com/hudagraph/app-quality/issues) jika kamu menemukan celah kualitas yang sering terjadi saat *vibe coding* (mis. aturan khusus Next.js, Supabase RLS, Flutter, atau Mobile App Store checklist).
2. **Perbaiki atau Tambah Contoh Prompt (Pull Request):**
   - Fork repositori ini.
   - Buat branch baru: `git checkout -b feat/nama-perubahan`.
   - Pastikan struktur skill tetap mengikuti format `skills/<nama-skill>/SKILL.md` dengan YAML frontmatter (`name` lowercase-hyphenated dan `description` yang jelas).
   - Jalankan guardrail repo sebelum membuka PR (CI menjalankan hal yang sama di Ubuntu & Windows):
     ```bash
     node scripts/check-repo.mjs
     ```
   - Mengubah `scripts/audit.mjs`? Edit di `skills/app-quality-standard/scripts/`, lalu salin persis ke `skills/game-quality-standard/scripts/`. Guardrail akan gagal kalau kedua salinan berbeda.
   - Mengubah versi? Samakan `version` di `plugin.json`, `.claude-plugin/`, `.codex-plugin/`, dan `.cursor-plugin/`.
   - Buka Pull Request dengan penjelasan singkat perubahan yang dilakukan.

## Prinsip Penulisan Skill

- **Konkret & Bisa Diverifikasi:** Hindari aturan normatif yang kabur; tuliskan kriteria terukur (mis. `LCP < 2.5s`, kontras `4.5:1`, paginasi `> 20` item).
- **Ringkas & Hemat Token:** Taruh aturan inti di `SKILL.md` (maks 12 KB, dicek oleh guardrail), dan simpan tabel/dokumen panjang di folder `references/`.
- **Delivery Gate Tetap Lengkap:** Item Hard Gate (`H1`–`H7`, `G1`–`G7`) hanya boleh berisi hal yang benar-benar memblokir rilis. Aturan "sebaiknya" masuk ke daftar Rekomendasi.
- **Bahasa Indonesia yang Jelas:** Gunakan Bahasa Indonesia yang natural untuk developer sambil mempertahankan istilah teknis standar industri (mis. *lazy loading*, *N+1 query*, *RBAC*).
