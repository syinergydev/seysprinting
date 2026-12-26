import json, sys
from playwright.sync_api import sync_playwright
BASE = 'http://localhost:8765/'
WIDTHS = [320, 375, 390, 430, 768, 1024, 1280, 1440, 1920]
PAGES = ['', 'produk/', 'produk/banner/', 'produk/papan-nama-acrylic/', 'tentang-kami/', 'layanan/',
         'tools/', 'tools/kalkulator-nota-ncr/', 'tools/kalkulator-produk/', 'tools/preview-desain/',
         'tools/permintaan-penawaran/', 'kontak/', 'cara-pemesanan/', 'artikel/', 'artikel/cara-memilih-jasa-percetakan-yang-tepat-untuk-kebutuhan-bisnis-anda/', 'galeri/', 'lokasi/', 'faq/', 'testimoni/', 'peta-situs/', 'pengadaan-tender/', 'solusi-perusahaan/', 'kemasan-branding/']
results = {'overflow': [], 'console_errors': [], 'checks': [], 'failed': []}
def check(name, ok, detail=''):
    results['checks'].append((name, bool(ok), detail))
    if not ok: results['failed'].append(name + ' ' + str(detail))

with sync_playwright() as p:
    b = p.chromium.launch()
    # 1) Overflow horizontal + error konsol di semua halaman dan lebar
    for w in WIDTHS:
        ctx = b.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=1)
        for path in PAGES:
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' and 'net::ERR' not in m.text and 'fonts.g' not in m.text else None)
            pg.goto(BASE + path, wait_until='domcontentloaded')
            pg.wait_for_timeout(150)
            sw = pg.evaluate('document.documentElement.scrollWidth')
            cw = pg.evaluate('document.documentElement.clientWidth')
            if sw > cw + 1: results['overflow'].append((w, path, sw, cw))
            if errs: results['console_errors'].append((w, path, errs[:3]))
            pg.close()
        ctx.close()
    check('overflow horizontal tidak ada', not results['overflow'], results['overflow'][:5])
    check('tidak ada JS error', not results['console_errors'], results['console_errors'][:5])

    # 2) Hero slider di desktop dan mobile: next, prev, dots, pause
    for w in [390, 1440]:
        ctx = b.new_context(viewport={'width': w, 'height': 900}); pg = ctx.new_page()
        pg.goto(BASE); pg.wait_for_timeout(300)
        act = lambda: pg.evaluate("[...document.querySelectorAll('.slide')].findIndex(s=>s.classList.contains('active'))")
        check(f'hero awal slide 0 ({w})', act() == 0)
        pg.click('[data-next]'); pg.wait_for_timeout(120)
        check(f'hero next ke 1 ({w})', act() == 1, act())
        pg.click('[data-prev]'); pg.click('[data-prev]'); pg.wait_for_timeout(120)
        check(f'hero prev wrap ke 2 ({w})', act() == 2, act())
        pg.locator('.dot').nth(0).click(); pg.wait_for_timeout(120)
        check(f'dot ke 0 ({w})', act() == 0)
        pg.click('[data-pause]'); pg.wait_for_timeout(50)
        check(f'pause aria-pressed true ({w})', pg.get_attribute('[data-pause]', 'aria-pressed') == 'true')
        ctx.close()
    # autoplay (satu kali, sekitar 7 detik)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE); pg.wait_for_timeout(7000)
    a = pg.evaluate("[...document.querySelectorAll('.slide')].findIndex(s=>s.classList.contains('active'))")
    check('autoplay berganti slide setelah ~6.5 detik', a == 1, a)
    ctx.close()
    # swipe mobile
    ctx = b.new_context(viewport={'width': 390, 'height': 800}, has_touch=True, is_mobile=True); pg = ctx.new_page()
    pg.goto(BASE); pg.wait_for_timeout(300)
    pg.evaluate("""() => { const h=document.querySelector('[data-slider]'); const t=(x,y)=>new Touch({identifier:1,target:h,clientX:x,clientY:y});
      h.dispatchEvent(new TouchEvent('touchstart',{touches:[t(300,200)],changedTouches:[t(300,200)],bubbles:true}));
      h.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[t(180,205)],bubbles:true})); }""")
    pg.wait_for_timeout(100)
    a = pg.evaluate("[...document.querySelectorAll('.slide')].findIndex(s=>s.classList.contains('active'))")
    check('swipe kiri pindah ke slide 1', a == 1, a)
    ctx.close()

    # 3) Menu mobile
    ctx = b.new_context(viewport={'width': 390, 'height': 800}); pg = ctx.new_page()
    pg.goto(BASE + 'produk/')
    pg.click('.menu-toggle'); pg.wait_for_timeout(400)
    check('menu mobile terbuka', pg.get_attribute('.menu-toggle', 'aria-expanded') == 'true')
    check('panel mobile terlihat', pg.is_visible('#mobile-panel a[href*="tentang"]'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    check('ESC menutup menu', pg.get_attribute('.menu-toggle', 'aria-expanded') == 'false')
    ctx.close()

    # 4) Katalog: filter, cari, urut
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + 'produk/'); pg.wait_for_timeout(200)
    total = pg.evaluate("document.querySelectorAll('.product-list .card:not([hidden])').length")
    check('katalog menampilkan 11 produk', total == 11, total)
    pg.click('[data-filter=acrylic]'); pg.wait_for_timeout(100)
    shown = pg.evaluate("document.querySelectorAll('.product-list .card:not([hidden])').length")
    check('filter acrylic = 1 produk', shown == 1, shown)
    pg.click('[data-filter=all]')
    pg.fill('[data-search]', 'kartu'); pg.wait_for_timeout(100)
    shown = pg.evaluate("document.querySelectorAll('.product-list .card:not([hidden])').length")
    check('cari "kartu" = 1 produk', shown == 1, shown)
    pg.fill('[data-search]', 'xyzzy'); pg.wait_for_timeout(100)
    check('pencarian tanpa hasil menampilkan pesan', pg.is_visible('.empty-state'))
    pg.fill('[data-search]', '')
    pg.select_option('[data-sort]', 'az'); pg.wait_for_timeout(100)
    first = pg.evaluate("document.querySelector('.product-list .card:not([hidden]) h3').innerText")
    check('urut A-Z dimulai "Banner"', first.strip() == 'Banner', first)
    pg.click('[data-view=list]'); pg.wait_for_timeout(100)
    check('tampilan list aktif', 'list' in (pg.get_attribute('.product-list', 'class') or ''))
    ctx.close()

    # 5) Kalkulator produk (estimasi luas dan pesan WA)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + 'tools/kalkulator-produk/'); pg.wait_for_timeout(200)
    pg.select_option('[name=jenis]', 'banner')
    pg.fill('[name=panjang]', '100'); pg.fill('[name=lebar]', '200'); pg.fill('[name=jumlah]', '2')
    pg.wait_for_timeout(100)
    check('luas banner 100x200 x2 = 4.00 m²', '4.00 m²' in pg.inner_text('[data-out=luas]'), pg.inner_text('[data-out=luas]'))
    check('total tanpa harga tampil "Hubungi kami"', 'Hubungi' in pg.inner_text('[data-out=total]'))
    href = pg.get_attribute('[data-wa-btn]', 'href')
    check('tombol WA kalkulator mengarah ke wa.me', href.startswith('https://wa.me/6281231379922?text=') and '4.00' in href, href[:80])
    pg.select_option('[name=jenis]', 'kartu-nama')
    check('kolom panjang disembunyikan untuk kartu nama', not pg.is_visible('[data-dim=pl]'))
    ctx.close()

    # 6) Kalkulator nota (tanpa harga → hubungi, ukuran & rim tampil)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + 'tools/kalkulator-nota-ncr/'); pg.wait_for_timeout(200)
    pg.click('[data-step="1"]'); pg.click('[data-step="1"]')
    check('stepper rim naik ke 3', pg.input_value('[name=rim]') == '3')
    check('ringkasan rim = 3 rim', '3 rim' in pg.inner_text('[data-out=rim]'))
    check('nota tanpa harga → hubungi', 'Hubungi' in pg.inner_text('[data-out=total]'))
    ctx.close()

    # 7) Preview desain: ubah teks, unduh PNG
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True); pg = ctx.new_page()
    pg.goto(BASE + 'tools/preview-desain/'); pg.wait_for_timeout(200)
    pg.fill('[name=t1]', 'TOKO BARU')
    with pg.expect_download() as dl:
        pg.click('[data-download]')
    d = dl.value
    check('unduh PNG pratinjau', d.suggested_filename.endswith('.png'), d.suggested_filename)
    ctx.close()

    # 8) Form penawaran: validasi lalu ringkasan WA
    ctx = b.new_context(viewport={'width': 390, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + 'tools/permintaan-penawaran/'); pg.wait_for_timeout(200)
    pg.click('button[type=submit]')
    check('validasi form menandai invalid', pg.is_visible('.field.invalid .err'))
    pg.fill('#pn', 'Budi Santoso'); pg.fill('#pw', '0812-3137-922'); pg.select_option('#pr', 'Banner'); pg.fill('#pj', '10')
    pg.click('button[type=submit]'); pg.wait_for_timeout(120)
    check('tombol kirim WA muncul setelah valid', pg.is_visible('[data-send-wa]'))
    href = pg.get_attribute('[data-send-wa]', 'href')
    check('link WA penawaran berisi nama & produk', 'Budi' in href and 'Banner' in href, href[:90])
    ctx.close()

    # 9) Kontak: pesan default tidak mengirim otomatis (hanya siapkan)
    ctx = b.new_context(viewport={'width': 390, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE + 'kontak/')
    pg.fill('#k-nama', 'Ani'); pg.fill('#k-wa', '081231379922'); pg.click('button[type=submit]'); pg.wait_for_timeout(120)
    check('form kontak menyiapkan tombol WA tanpa auto-kirim', pg.is_visible('[data-send-wa]'))
    ctx.close()

    # 10) Tautan WA di beranda memakai nomor resmi
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page()
    pg.goto(BASE); pg.wait_for_timeout(200)
    hrefs = pg.evaluate("[...document.querySelectorAll('a[href*=\"wa.me\"]')].map(a=>a.href)")
    check('semua tautan WA memakai nomor Sey\'s', hrefs and all(('wa.me/6281231379922' in h) or ('wa.me/6285100222074' in h) for h in hrefs), len(hrefs))
    check('tidak ada nomor Rejeki', not any('6285235300088' in h for h in hrefs))
    ctx.close()
    b.close()

print(json.dumps({'passed': sum(1 for c in results['checks'] if c[1]), 'total': len(results['checks']),
                  'failed': results['failed'], 'overflow': results['overflow'][:5], 'console_errors': results['console_errors'][:5]}, ensure_ascii=False, indent=1))
