/* Sey's Printing — UI kalkulator, preview desain, dan form (memakai SeyCalc dari calc-core.js) */
(function () {
  'use strict';
  var C = window.SeyCalc, H = window.SEY_HARGA || {}, WA = document.body.getAttribute('data-wa') || '';
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function val(el) { return el ? (el.type === 'checkbox' ? el.checked : el.value) : ''; }

  /* 1. Kalkulator Nota NCR */
  var nota = $('[data-nota-calc]');
  if (nota) {
    var fin = $('[data-fin-select]', nota);
    function readNota() {
      return {
        rangkap: (($('[name=rangkap]:checked', nota) || {}).value) || '1', finishing: (($('[name=finishing]:checked', nota) || {}).value) || '',
        ukuran: val($('[name=ukuran]', nota)), rim: val($('[name=rim]', nota)),
        plat: val($('[name=plat]', nota)), warna: val($('[name=warna]', nota))
      };
    }
    function renderNota() {
      var inp = readNota(), r = C.hitungNota(inp, H);
      $('[data-out=rim]', nota).textContent = r.rim + ' rim';
      $('[data-out=buku]', nota).textContent = '± ' + r.buku + ' buku';
      $('[data-out=ukuran]', nota).textContent = r.uk ? r.uk.label + ' (' + r.uk.ukuran + ')' : '-';
      $('[data-out=rangkap]', nota).textContent = inp.rangkap ? inp.rangkap + ' rangkap' : '-';
      $('[data-out=finishing]', nota).textContent = C.FINISHING_NOTA[inp.finishing] || '-';
      var totalEl = $('[data-out=total]', nota), info = $('[data-out=info]', nota), diskonEl = $('[data-out=diskon]', nota);
      if (r.ok) {
        totalEl.textContent = C.rp(r.total);
        info.textContent = 'Estimasi, belum termasuk ongkos kirim. Konfirmasi final tetap via WhatsApp.';
        diskonEl.textContent = r.diskonPct ? 'Diskon ' + r.diskonPct + '% (−' + C.rp(r.diskon) + ')' : (rimHint(r.rim));
      } else {
        totalEl.textContent = C.HUBUNGI.replace('Hubungi kami untuk mendapatkan estimasi harga.', 'Hubungi kami');
        info.textContent = 'Estimasi harga akan tampil setelah tarif Sey\'s Printing diisi.';
        diskonEl.textContent = rimHint(r.rim);
      }
      var wa = $('[data-wa-btn]', nota);
      wa.href = C.waLink(WA, C.pesanNota(inp, r)); wa.target = '_blank'; wa.rel = 'noopener';
    }
    function rimHint(rim) { return ''; }
    nota.addEventListener('input', renderNota);
    nota.addEventListener('change', renderNota);
    $$('[data-step]', nota).forEach(function (b) {
      b.addEventListener('click', function () {
        var el = $('[name=rim]', nota), v = Math.max(1, (parseInt(el.value, 10) || 1) + parseInt(b.dataset.step, 10));
        el.value = v; renderNota();
      });
    });
    renderNota();
  }

  /* 2. Kalkulator Produk Cetak Custom */
  var cu = $('[data-custom-calc]');
  if (cu) {
    var jenis = $('[name=jenis]', cu);
    Object.keys(C.JENIS_CUSTOM).forEach(function (k) {
      var o = document.createElement('option'); o.value = k; o.textContent = C.JENIS_CUSTOM[k].label; jenis.appendChild(o);
    });
    if (location.hash === '#kalkulator' || new URLSearchParams(location.search).get('jenis')) {
      jenis.value = new URLSearchParams(location.search).get('jenis') || jenis.value;
    }
    function renderCustom() {
      var j = C.JENIS_CUSTOM[jenis.value];
      $$('[data-dim]', cu).forEach(function (el) {
        var mode = el.getAttribute('data-dim');
        el.hidden = !j || (mode === 'pl' ? j.dimensi !== 'panjang-lebar' : j.dimensi !== 'preset');
      });
      if (j && j.dimensi === 'preset') $('[name=ukuran]', cu).placeholder = j.preset;
      var inp = { jenis: jenis.value, panjang: val($('[name=panjang]', cu)), lebar: val($('[name=lebar]', cu)),
        ukuran: val($('[name=ukuran]', cu)), jumlah: val($('[name=jumlah]', cu)), bahan: val($('[name=bahan]', cu)),
        gramasi: val($('[name=gramasi]', cu)), warna: val($('[name=warna]', cu)), sisi: val($('[name=sisi]', cu)),
        finishing: $$('[name=finishing]:checked', cu).map(function (x) { return x.value; }).join(', ') };
      var r = C.hitungCustom(inp, H);
      $('[data-out=jumlah]', cu).textContent = r.jumlah + ' pcs';
      $('[data-out=luas]', cu).textContent = r.areaM2 !== null ? r.areaM2.toFixed(2) + ' m²' : 'Isi ukuran untuk menghitung luas';
      $('[data-out=total]', cu).textContent = r.ok ? C.rp(r.total) : 'Hubungi kami';
      $('[data-out=info]', cu).textContent = r.ok ? 'Estimasi, bukan harga final.' : C.HUBUNGI;
      var wa = $('[data-wa-btn]', cu); wa.href = C.waLink(WA, C.pesanCustom(inp, r)); wa.target = '_blank'; wa.rel = 'noopener';
    }
    cu.addEventListener('input', renderCustom); cu.addEventListener('change', renderCustom);
    renderCustom();
  }

  /* 3. Preview desain (canvas): pratinjau saja, bukan file cetak final */
  var pv = $('[data-preview]');
  if (pv) {
    var cv = $('canvas', pv), ctx = cv.getContext('2d'), img = null;
    var SIZES = {
      'kartu-nama': { w: 90, h: 55, label: 'Kartu nama 90 × 55 mm' },
      'undangan-a5': { w: 148, h: 210, label: 'Undangan A5 148 × 210 mm' },
      'banner': { w: 600, h: 1600, label: 'Banner 60 × 160 cm (pratinjau rasio)' },
      'x-banner': { w: 600, h: 1600, label: 'X-Banner 60 × 160 cm (pratinjau rasio)' },
      'paper-bag': { w: 260, h: 320, label: 'Paper bag (pratinjau rasio)' }
    };
    var COLORS = ['#B00000', '#B08030', '#1C1C1E', '#FFFFFF', '#2F6B4F', '#1F4E9A'];
    var st = { size: 'kartu-nama', color: COLORS[0], t1: 'SEY\'S PRINTING', t2: 'Percetakan Sidoarjo', t3: '0812-3137-922' };
    var sizeSel = $('[name=size]', pv), swatch = $('.swatches', pv);
    Object.keys(SIZES).forEach(function (k) { var o = document.createElement('option'); o.value = k; o.textContent = SIZES[k].label; sizeSel.appendChild(o); });
    COLORS.forEach(function (c, i) {
      var b = document.createElement('button'); b.type = 'button'; b.style.background = c;
      b.setAttribute('aria-label', 'Warna ' + c); b.setAttribute('aria-pressed', String(i === 0));
      b.addEventListener('click', function () { st.color = c; $$('button', swatch).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); draw(); });
      swatch.appendChild(b);
    });
    function fitText(t, x, y, maxW, px, weight, color) {
      ctx.font = weight + ' ' + px + 'px Plus Jakarta Sans, Arial, sans-serif';
      ctx.fillStyle = color; var s = px;
      while (ctx.measureText(t).width > maxW && s > 8) { s -= 2; ctx.font = weight + ' ' + s + 'px Plus Jakarta Sans, Arial, sans-serif'; }
      ctx.fillText(t, x, y);
    }
    function draw() {
      var S = SIZES[st.size], W = 600, Hh = Math.round(W * S.h / S.w);
      if (st.size === 'banner' || st.size === 'x-banner') Hh = 1000;
      cv.width = W; cv.height = Hh;
      var dark = st.color === '#1C1C1E' || st.color === '#2F6B4F' || st.color === '#1F4E9A' || st.color === '#B00000';
      var ink = dark ? '#FFFFFF' : '#1C1C1E';
      ctx.fillStyle = st.color; ctx.fillRect(0, 0, W, Hh);
      if (img) {
        var sc = Math.max(W / img.width, Hh / img.height) , dw = img.width * sc, dh = img.height * sc;
        ctx.globalAlpha = .9; ctx.drawImage(img, (W - dw) / 2, (Hh - dh) / 2, dw, dh); ctx.globalAlpha = 1;
      }
      ctx.fillStyle = 'rgba(0,0,0,.0)';
      var pad = W * .08, lineH = Hh * .12;
      ctx.textBaseline = 'alphabetic';
      if (img) { ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.fillRect(0, Hh * .62, W, Hh * .38); }
      var y = Hh * (img ? .72 : .4);
      fitText(st.t1, pad, y, W - pad * 2, Hh * .11, '800', img ? '#fff' : ink);
      fitText(st.t2, pad, y + lineH * .7, W - pad * 2, Hh * .065, '600', img ? '#fff' : ink);
      fitText(st.t3, pad, y + lineH * 1.3, W - pad * 2, Hh * .055, '500', img ? '#fff' : ink);
    }
    pv.addEventListener('input', function (e) {
      if (e.target.name === 't1') st.t1 = e.target.value;
      if (e.target.name === 't2') st.t2 = e.target.value;
      if (e.target.name === 't3') st.t3 = e.target.value;
      draw();
    });
    sizeSel.addEventListener('change', function () { st.size = sizeSel.value; draw(); });
    $('[name=file]', pv).addEventListener('change', function (e) {
      var f = e.target.files && e.target.files[0]; if (!f) { img = null; draw(); return; }
      if (!/^image\/(png|jpeg|webp)$/.test(f.type)) { alert('Pilih file PNG, JPG, atau WebP.'); e.target.value = ''; return; }
      var rd = new FileReader();
      rd.onload = function () { var im = new Image(); im.onload = function () { img = im; draw(); }; im.src = rd.result; };
      rd.readAsDataURL(f);
    });
    $('[data-download]', pv).addEventListener('click', function () {
      var a = document.createElement('a'); a.download = 'pratinjau-seys-printing-' + st.size + '.png';
      a.href = cv.toDataURL('image/png'); document.body.appendChild(a); a.click(); a.remove();
    });
    var wa = $('[data-wa-btn]', pv);
    function waPv() {
      var txt = 'Halo Sey\'s Printing, saya sudah membuat pratinjau desain:\n\nUkuran: ' + SIZES[st.size].label +
        '\nWarna dasar: ' + st.color + '\nTeks 1: ' + st.t1 + '\nTeks 2: ' + st.t2 + '\nTeks 3: ' + st.t3 +
        '\nFile desain: ' + ($('[name=file]', pv).files.length ? 'akan saya lampirkan' : 'belum ada') +
        '\n\nMohon bantuan cek desain dan estimasi harga. Terima kasih.';
      wa.href = C.waLink(WA, txt); wa.target = '_blank'; wa.rel = 'noopener';
    }
    pv.addEventListener('input', waPv); pv.addEventListener('change', waPv);
    draw(); waPv();
  }

  /* 4. Permintaan penawaran B2B & form kontak: ringkasan dikirim via WhatsApp oleh pengguna sendiri */
  $$('[data-form-wa]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = {}; new FormData(form).forEach(function (v, k) { d[k] = String(v).trim(); });
      var errs = C.validasiPenawaran(d);
      $$('.field', form).forEach(function (f) {
        var n = $('[name]', f); var key = n && n.name;
        f.classList.toggle('invalid', !!(key && errs[key]));
        var er = $('.err', f); if (er && key) er.textContent = errs[key] || '';
      });
      var status = $('[data-status]', form);
      if (Object.keys(errs).length) { status.textContent = 'Periksa kembali kolom yang ditandai.'; var first = $('.invalid [name]', form); first && first.focus(); return; }
      var msg = form.dataset.formWa === 'kontak'
        ? 'Halo Sey\'s Printing, saya ingin bertanya:\n\nNama: ' + d.nama + '\nWhatsApp: ' + d.wa + '\n\n' + (d.catatan || '')
        : C.pesanPenawaran(d);
      status.textContent = 'Ringkasan siap. Tekan tombol di bawah untuk mengirim melalui WhatsApp.';
      var go = $('[data-send-wa]', form);
      go.href = C.waLink(WA, msg); go.target = '_blank'; go.rel = 'noopener'; go.hidden = false;
    });
  });
})();
