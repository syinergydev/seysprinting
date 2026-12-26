# Sey's Printing — Redesign Statis

Website CV. SEY'S PRINTING (Sidoarjo). Dibuat sebagai situs statis untuk GitHub Pages.

## Struktur
- `index.html`, `produk/`, `tools/`, dan halaman lain: **hasil build**. Jangan diedit langsung.
- `src/build.py`: generator seluruh halaman.
- `data/site.json`: kontak, alamat, dan URL situs.
- `data/products.json`: daftar produk.
- `data/harga.json`: harga kalkulator (kosong sampai diisi).
- `css/style.css`, `js/main.js`, `js/calc-core.js`, `js/calc-ui.js`: aset.
- `assets/img/`: foto WebP. `assets/original/`: salinan asli, tidak diubah.
- `tests/`: unit test dan pengujian browser.

## Menjalankan lokal
```
python3 src/build.py
python3 -m http.server 8000
```
Buka http://localhost:8000

## Menjalankan tes
```
node tests/test-calc.js
bash tests/run.sh   # butuh playwright dan chromium
```

## Deploy ke GitHub Pages
1. Ganti `USERNAME` di `data/site.json` (`url`) dengan username GitHub Anda. Jalankan `python3 src/build.py` lagi agar canonical dan sitemap benar.
2. Buat repo baru, misalnya `Seys-Printing-Redesign`, lalu unggah seluruh isi folder ini.
3. Di GitHub: Settings → Pages → Source: Deploy from a branch → Branch: `main`, folder `/ (root)`.
4. Tunggu beberapa menit. Situs tersedia di `https://USERNAME.github.io/Seys-Printing-Redesign/`.

Sebelum publish, baca LAPORAN-PENGUJIAN.md dan daftar pekerjaan di RENCANA-REDESIGN.md.
