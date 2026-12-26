# INTEGRASI BACKEND YANG MASIH DIBUTUHKAN

Fitur di bawah tidak ada di arsip. Tidak ada yang disimulasikan di frontend.

| Fitur | Kebutuhan | Saran |
|---|---|---|
| Keranjang belanja & checkout | Database produk, harga, stok, sesi, pembayaran | Platform toko yang sudah ada, atau backend baru dengan API katalog |
| Login / daftar / lupa password | Database pengguna, hashing password, email | Auth pihak ketiga atau backend dengan bcrypt |
| Konfirmasi pembayaran | Form upload bukti, penyimpanan file, notifikasi | Backend kecil atau layanan form |
| Kirim testimoni | Penyimpanan, moderasi, persetujuan pemilik sebelum tampil | Backend atau layanan form dengan moderasi |
| Form kontak (email) | Layanan email transaksional, anti-spam | Layanan form dengan reCAPTCHA |
| Kalkulator dengan harga | Tabel harga resmi | Isi `data/harga.json` (sudah disiapkan) |
| Unggah desain di preview | Penyimpanan file dan keamanan unggah | Hanya jika diperlukan; saat ini desain tidak dikirim ke server |
| Penjadwalan / pelacakan pesanan | Sistem produksi | Di luar lingkup saat ini |

Catatan keamanan: jangan menaruh API key atau kredensial di frontend. Gunakan proxy atau layanan pihak ketiga yang aman.
