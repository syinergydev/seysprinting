# AUDIT WEBSITE LAMA — seysprinting.com (arsip)

Sumber: `Seys-Printing-Aset.zip`, salinan publik website lama. Platform: template PHP/HTML dengan keranjang belanja gaya toko daring (ditandai "vkios.com" dan `template174`).

## Ringkasan temuan
- **Frontend saja.** Tidak ada database, file PHP asli, atau panel admin dalam arsip. Halaman `.php.html` adalah salinan HTML statis.
- **Konten produk belum lengkap.** Deskripsi setiap produk berisi Lorem Ipsum. Tidak ada harga yang terlihat. Ketersediaan tertulis "Tersedia".
- **Keranjang, checkout, login, dan konfirmasi pembayaran** memerlukan backend yang tidak ada di arsip.
- **Formulir testimoni dan kontak** memerlukan pengiriman server dan reCAPTCHA.
- **Beberapa foto** berisi contoh pihak lain (lihat INVENTARIS-ASET.md).
- **Teks berita** lengkap dan berguna. Ketiga artikel dipertahankan utuh.
- **Mesin pencari:** ada JSON-LD WebSite dengan `search.php`, tetapi `search.php` tidak ada di arsip.
- **Metadata:** title dan description ada, tetapi belum unik per halaman.

## Halaman utama lama (23 HTML + 2 content + 3 artikel)
Beranda, Produk Unggulan, Produk Pabrik, Undangan Custom, Acrylic, 8 detail produk, Kontak, Testimoni, Kirim Testimoni, Peta Situs, Keranjang, Hapus Keranjang, Konfirmasi Pembayaran, Cara Beli, Tentang Kami, dan artikel.

## Kualitas redesign
Tidak ada yang diganti dengan landing page satu halaman. Semua halaman lama punya pengganti (lihat DAFTAR-HALAMAN.md dan MAPPING-URL.md).
