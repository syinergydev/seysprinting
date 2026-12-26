/* Logika kalkulator Sey's Printing — fungsi murni, bisa diuji tanpa browser.
   Harga diambil dari data/harga.json (disuntikkan build sebagai window.SEY_HARGA).
   Harga null = belum dikonfigurasi → kalkulator TIDAK menampilkan angka palsu. */
(function (root) {
  'use strict';

  var HUBUNGI = 'Hubungi kami untuk mendapatkan estimasi harga.';

  function rp(n) {
    if (typeof n !== 'number' || !isFinite(n)) return '';
    return 'Rp ' + Math.round(n).toLocaleString('id-ID');
  }

  // Ukuran nota F4 (ukuran kertas dan jumlah buku per rim — pembagian pecahan F4 standar)
  var UKURAN_NOTA = {
    'full-f4': { label: 'Full F4', ukuran: '21.5 x 33 cm', buku_per_rim: 10 },
    'half-f4': { label: '1/2 F4', ukuran: '21.5 x 16.5 cm', buku_per_rim: 20 },
    'third-f4': { label: '1/3 F4', ukuran: '21.5 x 11 cm', buku_per_rim: 30 },
    'quarter-f4': { label: '1/4 F4', ukuran: '10.75 x 16.5 cm', buku_per_rim: 40 },
    'sixth-f4': { label: '1/6 F4', ukuran: '10.75 x 11 cm', buku_per_rim: 60 },
    'eighth-f4': { label: '1/8 F4', ukuran: '10.75 x 8.25 cm', buku_per_rim: 80 }
  };
  var FINISHING_NOTA = {
    biasa: 'Nota Biasa', nomerator: 'Nomerator', perforasi: 'Perforasi', nom_perforasi: 'Nomerator & Perforasi'
  };

  // input: { rangkap:'1'..'4', finishing:'biasa'|..., ukuran:'full-f4'|..., rim:int, plat:bool, warna:bool }
  function hitungNota(input, harga) {
    var n = harga && harga.nota_ncr;
    var rim = Math.max(1, parseInt(input.rim, 10) || 1);
    var uk = UKURAN_NOTA[input.ukuran];
    var out = { rim: rim, buku: uk ? uk.buku_per_rim * rim : 0, uk: uk, ok: false, total: null, pesan: HUBUNGI };
    if (!n || !uk || !FINISHING_NOTA[input.finishing]) return out;

    // Harga per rim = matriks rangkap x finishing (diisi di data/harga.json)
    var hargaRim = (n.matriks && n.matriks[input.rangkap] && n.matriks[input.rangkap][input.finishing]);
    if (typeof hargaRim !== 'number') return out;
    if (typeof hargaRim !== 'number') return out;

    var subtotal = hargaRim * rim;
    var diskonPct = 0;
    (n.diskon_bertingkat || []).forEach(function (t) {
      if (rim >= t.min_rim && t.persen > diskonPct) diskonPct = t.persen;
    });
    var diskon = Math.round(subtotal * diskonPct / 100);
    var plat = input.plat ? (typeof n.plat_baru === 'number' ? n.plat_baru : null) : 0;
    var warna = input.warna ? (typeof (n.tambahan_warna_per_rangkap || {})[input.rangkap] === 'number' ? n.tambahan_warna_per_rangkap[input.rangkap] : null) : 0;
    if (plat === null || warna === null) return out; // tambahan belum dikonfigurasi

    out.ok = true;
    out.hargaRim = hargaRim;
    out.subtotal = subtotal;
    out.diskonPct = diskonPct;
    out.diskon = diskon;
    out.plat = plat;
    out.warna = warna;
    out.total = subtotal - diskon + plat + warna;
    out.pesan = null;
    return out;
  }

  function pesanNota(input, hasil) {
    var lines = [
      'Halo Sey\'s Printing, saya ingin meminta penawaran untuk:',
      '',
      'Produk: Nota NCR',
      'Rangkap: ' + input.rangkap + ' rangkap',
      'Finishing: ' + (FINISHING_NOTA[input.finishing] || '-'),
      'Ukuran: ' + (hasil.uk ? hasil.uk.label + ' (' + hasil.uk.ukuran + ')' : '-'),
      'Jumlah: ' + hasil.rim + ' rim (± ' + hasil.buku + ' buku)'
    ];
    if (input.plat) lines.push('Plat baru: ya');
    if (input.warna) lines.push('Tambahan warna: ya');
    if (hasil.ok) lines.push('Estimasi total: ' + rp(hasil.total) + (hasil.diskonPct ? ' (diskon ' + hasil.diskonPct + '%)' : ''));
    lines.push('', 'Mohon informasi estimasi harga dan waktu pengerjaan. Terima kasih.');
    return lines.join('\n');
  }

  // Produk custom: dimensi hanya untuk jenis yang relevan
  var JENIS_CUSTOM = {
    'banner':        { label: 'Banner', dimensi: 'panjang-lebar', area: true },
    'x-banner':      { label: 'X-Banner', dimensi: 'panjang-lebar', area: true },
    'papan-acrylic': { label: 'Papan Nama Acrylic', dimensi: 'panjang-lebar', area: true },
    'paper-bag':     { label: 'Paper Bag Custom', dimensi: 'panjang-lebar', area: true },
    'kartu-nama':    { label: 'Kartu Nama', dimensi: 'preset', preset: '90 x 55 mm', area: false },
    'brosur':        { label: 'Brosur', dimensi: 'preset', preset: 'A4 / A5 / A6 (pilih)', area: false },
    'leaflet':       { label: 'Leaflet', dimensi: 'preset', preset: 'A4 / A5 (pilih)', area: false },
    'undangan':      { label: 'Undangan', dimensi: 'preset', preset: 'Ukuran custom', area: false },
    'buku':          { label: 'Buku / Yasin', dimensi: 'preset', preset: 'Ukuran custom', area: false },
    'stiker':        { label: 'Stiker', dimensi: 'panjang-lebar', area: true },
    'kemasan':       { label: 'Kemasan', dimensi: 'panjang-lebar', area: true }
  };

  function hitungCustom(input, harga) {
    var j = JENIS_CUSTOM[input.jenis];
    var jumlah = Math.max(1, parseInt(input.jumlah, 10) || 1);
    var out = { ok: false, jenis: j, jumlah: jumlah, areaM2: null, total: null, pesan: HUBUNGI };
    if (!j) return out;
    if (j.area) {
      var p = parseFloat(input.panjang), l = parseFloat(input.lebar);
      if (p > 0 && l > 0) out.areaM2 = (p * l / 10000) * jumlah;
    }
    var c = (harga && harga.produk_custom) || {};
    if (typeof c.satuan_harga_per_m2 === 'number' && out.areaM2 !== null) {
      out.total = c.satuan_harga_per_m2 * out.areaM2;
    } else if (typeof c.satuan_harga_per_pcs === 'number') {
      out.total = c.satuan_harga_per_pcs * jumlah;
    }
    if (typeof out.total === 'number') {
      if (input.finishing && typeof c.biaya_finishing === 'number') out.total += c.biaya_finishing * jumlah;
      out.ok = true; out.pesan = null;
    }
    return out;
  }

  function pesanCustom(input, hasil) {
    var lines = [
      'Halo Sey\'s Printing, saya ingin meminta penawaran untuk:',
      '',
      'Produk: ' + (hasil.jenis ? hasil.jenis.label : '-')
    ];
    if (hasil.jenis && hasil.jenis.dimensi === 'panjang-lebar') lines.push('Ukuran: ' + (input.panjang || '?') + ' x ' + (input.lebar || '?') + ' cm');
    else if (input.ukuran) lines.push('Ukuran: ' + input.ukuran);
    lines.push('Jumlah: ' + hasil.jumlah + ' pcs');
    if (input.bahan) lines.push('Bahan: ' + input.bahan);
    if (input.gramasi) lines.push('Gramasi: ' + input.gramasi);
    lines.push('Warna cetak: ' + (input.warna || '-'));
    lines.push('Sisi cetak: ' + (input.sisi || '-'));
    if (input.finishing) lines.push('Finishing: ' + input.finishing);
    if (hasil.areaM2 !== null) lines.push('Perkiraan luas: ' + hasil.areaM2.toFixed(2) + ' m²');
    if (hasil.ok) lines.push('Estimasi total: ' + rp(hasil.total));
    lines.push('', 'Mohon informasi estimasi harga dan waktu pengerjaan. Terima kasih.');
    return lines.join('\n');
  }

  // Penawaran B2B: validasi dan ringkasan
  function validasiPenawaran(d) {
    var err = {};
    if (!d.nama || d.nama.trim().length < 2) err.nama = 'Isi nama lengkap.';
    if (!/^0?8\d{8,11}$|^\+?62\d{8,13}$/.test((d.wa || '').replace(/[\s-]/g, ''))) err.wa = 'Isi nomor WhatsApp yang aktif.';
    if (!d.produk) err.produk = 'Pilih jenis produk.';
    if (!d.jumlah || parseInt(d.jumlah, 10) < 1) err.jumlah = 'Isi jumlah.';
    return err;
  }

  function pesanPenawaran(d) {
    var lines = [
      'Halo Sey\'s Printing, saya ingin meminta penawaran (B2B):',
      '',
      'Nama: ' + d.nama,
      d.perusahaan ? 'Perusahaan: ' + d.perusahaan : null,
      'WhatsApp: ' + d.wa,
      'Jenis produk: ' + d.produk,
      'Jumlah: ' + d.jumlah,
      d.ukuran ? 'Ukuran: ' + d.ukuran : null,
      d.bahan ? 'Bahan: ' + d.bahan : null,
      d.finishing ? 'Finishing: ' + d.finishing : null,
      d.deadline ? 'Deadline: ' + d.deadline : null,
      d.catatan ? 'Catatan: ' + d.catatan : null,
      '',
      'Mohon kirimkan estimasi harga dan waktu pengerjaan. Terima kasih.'
    ];
    return lines.filter(function (x) { return x !== null; }).join('\n');
  }

  function waLink(intl, text) {
    return 'https://wa.me/' + intl + (text ? '?text=' + encodeURIComponent(text) : '');
  }

  var api = {
    rp: rp, HUBUNGI: HUBUNGI, UKURAN_NOTA: UKURAN_NOTA, FINISHING_NOTA: FINISHING_NOTA,
    hitungNota: hitungNota, pesanNota: pesanNota,
    JENIS_CUSTOM: JENIS_CUSTOM, hitungCustom: hitungCustom, pesanCustom: pesanCustom,
    validasiPenawaran: validasiPenawaran, pesanPenawaran: pesanPenawaran, waLink: waLink
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.SeyCalc = api;
})(typeof window !== 'undefined' ? window : globalThis);
