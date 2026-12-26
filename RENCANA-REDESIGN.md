# RENCANA REDESIGN — Sey's Printing

## Prinsip
Redesign dan penyempurnaan, bukan penggantian. Setiap halaman dan fitur lama punya padanan. Fitur yang butuh backend didokumentasikan, tidak dipalsukan.

## Identitas visual
- Palet dari logo: merah #B00000, emas #B08030, arang #1C1C1E, latar putih dan krem #F8F6F3.
- Font: Plus Jakarta Sans (Google Fonts), dengan fallback sistem.
- Komposisi 50:50 bergantian di beranda dan halaman layanan. Bagian beranda juga memakai kartu, bento, daftar langkah, dan accordion FAQ.

## Fase yang sudah selesai
1. Audit dan inventaris arsip (AUDIT-WEBSITE-LAMA.md, INVENTARIS-ASET.md).
2. Data terstruktur: `data/site.json`, `data/products.json`, `data/harga.json`.
3. Generator statis `src/build.py` (34 halaman).
4. Stylesheet responsif 320–1920px dan skrip interaksi.
5. Kalkulator, preview, dan form dengan unit test dan uji browser.
6. Pengujian dan dokumentasi.

## Pekerjaan lanjutan (menunggu data dari owner)
| No | Pekerjaan | Pemilik |
|---|---|---|
| 1 | Ganti foto contoh pihak lain dan mockup bertuliskan placeholder | Owner / tim |
| 2 | Isi harga resmi di `data/harga.json` | Owner |
| 3 | Isi sejarah, visi-misi, dan jumlah minimum tiap produk | Owner |
| 4 | Foto produksi asli dan foto lokasi | Owner |
| 5 | Konfirmasi kode pos, RW, dan jam operasional | Owner |
| 6 | Data rekening pembayaran (bila halaman pembayaran ingin dibuat) | Owner |
| 7 | Backend untuk keranjang, login, dan pengiriman form (lihat INTEGRASI-BACKEND.md) | Developer |
| 8 | Domain sendiri dan 301 redirect di server | Owner / developer |
