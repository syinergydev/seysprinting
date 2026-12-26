# MAPPING URL — Lama ke Baru

Semua URL lama tetap berfungsi melalui halaman pengalihan (`<meta refresh` dan `location.replace`), dibuat otomatis oleh `src/build.py`.
Dengan GitHub Pages, pengalihan ini bersifat sisi klien. Pengalihan 301 di server tidak tersedia. Bila Anda memakai domain sendiri dengan hosting yang mendukung .htaccess, buat 301 sesuai tabel ini.

| URL lama (arsip) | URL baru |
|---|---|
| `acrylic.html` | `produk/?kategori=acrylic` |
| `banner.html` | `produk/banner/` |
| `brochure.html` | `produk/brosur/` |
| `buku-yasin.html` | `produk/buku-yasin/` |
| `contactus.php.html` | `kontak/` |
| `index.html` | `(tidak dipetakan)` |
| `kartu-nama.html` | `produk/kartu-nama/` |
| `konfirmasipembayaran.html` | `kontak/` |
| `label-pakan-ternak.html` | `produk/label-pakan-ternak/` |
| `leaflet.html` | `produk/leaflet/` |
| `megazine.html` | `produk/megazine/` |
| `papan-nama-acrylic.html` | `produk/papan-nama-acrylic/` |
| `paper-bag-custom.html` | `produk/paper-bag-custom/` |
| `produk-pabrik.html` | `produk/?kategori=produk-pabrik` |
| `produk-unggulan.html` | `produk/?kategori=produk-unggulan` |
| `sendtestimonial.php.html` | `testimoni/` |
| `shoppingcart.php.html` | `kontak/` |
| `sitemap.php.html` | `peta-situs/` |
| `testimonial.php.html` | `testimoni/` |
| `undangan-custom.html` | `produk/?kategori=undangan-custom` |
| `undangan-pernikahan.html` | `produk/undangan-pernikahan/` |
| `x-banner.html` | `produk/x-banner/` |
| `content/Tentang-Kami.html` | `tentang-kami/` |
| `content/Cara-Beli.html` | `cara-pemesanan/` |
| `news/cara-memilih-jasa-percetakan-yang-tepat-untuk-kebutuhan-bisnis-anda.html` | `artikel/cara-memilih-jasa-percetakan-yang-tepat-untuk-kebutuhan-bisnis-anda/` |
| `news/index.html` | `artikel/` |
| `news/index.html?m=column.html` | `(tidak dipetakan)` |
| `news/index.html?m=detail.html` | `(tidak dipetakan)` |
| `news/jenis-jenis-finishing-percetakan-yang-membuat-hasil-lebih-premium.html` | `artikel/jenis-jenis-finishing-percetakan-yang-membuat-hasil-lebih-premium/` |
| `news/percetakan-offset-vs-digital-printing-mana-yang-lebih-cocok.html` | `artikel/percetakan-offset-vs-digital-printing-mana-yang-lebih-cocok/` |
| `acrylic/index.html` | `produk/?kategori=acrylic` |
| `produk-pabrik/index.html` | `produk/?kategori=produk-pabrik` |
| `produk-unggulan/index.html` | `produk/?kategori=produk-unggulan` |
| `undangan-custom/index.html` | `produk/?kategori=undangan-custom` |
| `news/index.html?m=column.html` | `artikel/` |
| `news/index.html?m=detail.html` | `artikel/` |

Catatan: varian query lama seperti `?o=terbaru&m=list`, `?o=default`, dan `?utmsource=...` adalah tampilan urutan dan sumber kampanye. Semuanya dipetakan ke katalog `produk/`.
