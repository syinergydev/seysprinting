# LAPORAN PENGUJIAN

Tanggal uji: 26 Desember 2026. Lingkungan: Chromium headless (Playwright), Python 3.12, Node 22.

## 1. Unit test kalkulator (`tests/test-calc.js`)
Hasil: **lulus**.
- Harga kosong menghasilkan pesan "Hubungi kami", tanpa angka.
- Hitungan nota dengan harga contoh (diskon 5%/10%, plat, warna, buku per rim) benar.
- Input tidak valid tidak menyebabkan error.
- Luas banner (p×l×jumlah) dan total per m² benar.
- Validasi penawaran dan pembuatan link WA (encoding) benar.
- Nomor WhatsApp Rejeki Cetak tidak ada di kode.

## 2. Pengujian browser (`tests/e2e.py`)
Hasil: **37 dari 37 lulus**.
- Overflow horizontal: tidak ada pada 24 halaman × 9 lebar (320, 375, 390, 430, 768, 1024, 1280, 1440, 1920).
- Error JavaScript: tidak ada.
- Hero: next, prev dengan wrap, indikator, pause, autoplay (±6,5 detik), swipe di layar sentuh.
- Menu mobile: buka, tutup dengan Escape.
- Katalog: filter kategori, pencarian (dengan dan tanpa hasil), urut A–Z, tampilan list.
- Kalkulator produk: luas dan pesan WA, kolom dimensi disembunyikan sesuai jenis.
- Kalkulator nota: stepper rim, ringkasan, status "Hubungi kami".
- Preview: unduh PNG.
- Form penawaran: validasi, tombol WA muncul setelah valid.
- Form kontak: menyiapkan WA tanpa mengirim otomatis.
- Semua tautan WA memakai nomor resmi.

## 3. Uji dengan harga contoh (salinan sementara, tidak dipublikasikan)
Hasil: **lulus**. Nota 5 rim dengan diskon 5% = Rp 9.500. Ditambah plat dan warna = Rp 44.500. Banner 2 m² × Rp 50.000 = Rp 100.000.

## 4. Pemeriksaan tautan dan konten
- 63 berkas HTML, 2.095 tautan dan sumber gambar lokal: **0 rusak**.
- Semua 19 gambar di beranda dimuat (HTTP 200).
- Tidak ada teks Lorem Ipsum, tidak ada identitas Rejeki Cetak di halaman.

## 5. Bug yang ditemukan dan diperbaiki
| Bug | Perbaikan |
|---|---|
| Tautan halaman bertingkat salah | Awalan kedalaman otomatis |
| Overflow 640 px di 320 px | Panel mobile tanpa transform off-canvas |
| Atribut `hidden` tertimpa CSS | Aturan global `[hidden]` |
| Ringkasan nota menampilkan rangkap pertama | Membaca radio yang dipilih |
| Foto produk terpotong | `object-fit: contain` pada kartu |
| Foto placeholder di beranda | Diganti panel brand dengan logo |
| Menu desktop turun baris | `nowrap` dan breakpoint hamburger 1180 px |

## 6. Yang belum diuji
- Browser selain Chromium (Safari iOS, Firefox) belum diuji.
- Pengujian pada perangkat fisik belum dilakukan.
- Google Fonts dan Google Maps tidak bisa diuji di lingkungan sandbox (tanpa akses internet penuh).
- Skor Lighthouse belum diukur.
