#!/usr/bin/env python3
"""Generator situs statis Sey's Printing.
Dijalankan dari root project:  python3 src/build.py
Membaca data/*.json dan arsip artikel, lalu menulis semua halaman HTML.
Tidak menyentuh folder assets/original (salinan cadangan)."""
import json, os, re, html, shutil, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = json.load(open(os.path.join(ROOT, 'data/site.json'), encoding='utf-8'))
PRODUCTS = json.load(open(os.path.join(ROOT, 'data/products.json'), encoding='utf-8'))
HARGA = json.load(open(os.path.join(ROOT, 'data/harga.json'), encoding='utf-8'))
ARCHIVE = os.environ.get('SEYS_ARCHIVE', '/home/claude/src/seys/www.seysprinting.com')
WA = SITE['whatsapp'][0]['intl']
WA2 = SITE['whatsapp'][1]['intl']
CATS = [('produk-unggulan', 'Produk Unggulan'), ('produk-pabrik', 'Produk Pabrik'),
        ('undangan-custom', 'Undangan Custom'), ('acrylic', 'Acrylic')]
CATNAME = dict(CATS)
JENIS = {'banner': 'banner', 'x-banner': 'x-banner', 'kartu-nama': 'kartu-nama', 'brosur': 'brosur',
         'leaflet': 'leaflet', 'buku-yasin': 'buku', 'paper-bag-custom': 'paper-bag',
         'undangan-pernikahan': 'undangan', 'papan-nama-acrylic': 'papan-acrylic'}
ARTICLES = [
    ('cara-memilih-jasa-percetakan-yang-tepat-untuk-kebutuhan-bisnis-anda', 'Cara Memilih Jasa Percetakan yang Tepat untuk Kebutuhan Bisnis Anda', 'news-cara-memilih-jasa-percetakan-yang-tepat-untuk-kebutuhan-bisnis-anda-1-1786071290'),
    ('percetakan-offset-vs-digital-printing-mana-yang-lebih-cocok', 'Percetakan Offset vs Digital Printing, Mana yang Lebih Cocok?', 'news-percetakan-offset-vs-digital-printing-mana-yang-lebih-cocok-2-1786071271'),
    ('jenis-jenis-finishing-percetakan-yang-membuat-hasil-lebih-premium', 'Jenis-Jenis Finishing Percetakan yang Membuat Hasil Lebih Premium', 'news-jenis-jenis-finishing-percetakan-yang-membuat-hasil-lebih-premium-3-1786071279'),
]
ICON_WA = '<svg viewBox="0 0 24 24" aria-hidden="true" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M3 21l1.3-4.1A9 9 0 1 1 7.2 19.8L3 21z"/><path d="M9 10c0 2.8 2.2 5 5 5l1.2-1.2-2-1-.8.8c-.9-.4-1.9-1.4-2.3-2.3l.8-.8-1-2L9 10z" fill="currentColor" stroke="none"/></svg>'

# ---------- util ----------
def esc(s): return html.escape(str(s), quote=True)

def wa_text_attr(text): return esc(text)

def depth_prefix(out):
    return '../' * out.count('/')

def canonical(out):
    d = out[:-len('index.html')] if out.endswith('index.html') else out
    return SITE['url'].rstrip('/') + '/' + d

def tel_link(num): return 'tel:' + re.sub(r'\D', '', num)

PAGES = []  # (out, title, desc)

# ---------- layout ----------
def head(out, title, desc, extra_js_ld=None, img=None, tools=False):
    pre = depth_prefix(out)
    can = canonical(out)
    og_img = SITE['url'].rstrip('/') + '/' + (img or 'assets/img/logo-seys.png')
    ld = [{"@context": "https://schema.org", "@type": "LocalBusiness", "@id": SITE['url'] + "#bisnis",
           "name": SITE['name'], "description": desc, "url": SITE['url'],
           "telephone": "+" + WA, "email": SITE['email'],
           "address": {"@type": "PostalAddress", "streetAddress": "Perumahan Griya Bhayangkara Permai Blok D/3-4, Jedongdukuh, Urangagung",
                       "addressLocality": "Sidoarjo", "addressRegion": "Jawa Timur", "postalCode": "61221", "addressCountry": "ID"},
           "openingHours": "Mo-Sa 07:30-16:30", "logo": SITE['url'] + 'assets/img/logo-seys.png'}]
    if extra_js_ld: ld += extra_js_ld
    ld_html = ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in ld)
    return f'''<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{esc(can)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(SITE['name'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(can)}">
<meta property="og:image" content="{esc(og_img)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="theme-color" content="#B00000">
<link rel="icon" href="{pre}assets/img/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}css/style.css">
{ld_html}
</head>
'''

def header(out, active):
    pre = depth_prefix(out)
    def a(path, label, key):
        cur = ' aria-current="page"' if active == key else ''
        return f'<li><a href="{pre}{path}"{cur}>{label}</a></li>'
    prod_items = ''.join(f'<li><a href="{pre}produk/?kategori={k}">{v}</a></li>' for k, v in CATS)
    tools_items = ''.join(f'<li><a href="{pre}tools/{p}/">{l}</a></li>' for p, l in TOOLS)
    return f'''<a class="skip" href="#konten">Langsung ke konten</a>
<header class="site-header">
  <div class="wrap nav">
    <a class="brand" href="{pre}" aria-label="{esc(SITE['name'])} — beranda"><img src="{pre}assets/img/logo-seys.png" alt="Logo Sey's Printing" width="180" height="43"></a>
    <nav aria-label="Navigasi utama">
      <ul class="nav-links">
        {a('', 'Beranda', 'home')}
        {a('tentang-kami/', 'Tentang Kami', 'about')}
        <li class="dropdown"><button type="button" aria-expanded="false" aria-haspopup="true">Produk <span aria-hidden="true">▾</span></button>
          <ul class="dropdown-menu"><li><a href="{pre}produk/">Semua Produk</a></li>{prod_items}</ul></li>
        {a('layanan/', 'Layanan', 'service')}
        {a('solusi-perusahaan/', 'Solusi Perusahaan', 'b2b')}
        <li class="dropdown"><button type="button" aria-expanded="false" aria-haspopup="true">Tools <span aria-hidden="true">▾</span></button>
          <ul class="dropdown-menu">{tools_items}</ul></li>
        {a('galeri/', 'Galeri', 'gallery')}
        {a('artikel/', 'Artikel', 'blog')}
        {a('kontak/', 'Kontak', 'contact')}
      </ul>
    </nav>
    <div class="nav-cta">
      <a class="btn btn-wa btn-desk btn-wa-desk" data-wa-text="Halo Sey's Printing, saya ingin konsultasi kebutuhan cetak." href="https://wa.me/{WA}" style="min-height:44px;padding:10px 16px;font-size:14px">{ICON_WA}<span>WhatsApp</span></a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-panel" aria-label="Buka menu"><span></span></button>
    </div>
  </div>
  <div class="mobile-panel" id="mobile-panel">
    <a href="{pre}">Beranda</a>
    <a href="{pre}tentang-kami/">Tentang Kami</a>
    <details><summary>Produk</summary><ul><li><a href="{pre}produk/">Semua Produk</a></li>{prod_items}</ul></details>
    <a href="{pre}layanan/">Layanan</a>
    <a href="{pre}solusi-perusahaan/">Solusi Perusahaan</a>
    <details><summary>Tools</summary><ul>{tools_items}</ul></details>
    <a href="{pre}galeri/">Galeri</a>
    <a href="{pre}artikel/">Artikel</a>
    <a href="{pre}kontak/">Kontak</a>
    <a class="btn btn-wa" data-wa-text="Halo Sey's Printing, saya ingin konsultasi kebutuhan cetak." href="https://wa.me/{WA}">{ICON_WA}<span>Konsultasi WhatsApp</span></a>
  </div>
</header>
'''

def footer(out):
    pre = depth_prefix(out)
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-brand">
        <img src="{pre}assets/img/logo-seys.png" alt="Sey's Printing" width="200" height="48" loading="lazy">
        <p style="margin-top:16px;max-width:36ch">Solusi percetakan berkualitas untuk kebutuhan bisnis, instansi, UMKM, dan perorangan.</p>
        <div class="socials" aria-label="Media sosial">
          <a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a>
          <a href="{esc(SITE['facebook_url'])}" target="_blank" rel="noopener">Facebook</a>
          <a href="{esc(SITE['maps_url'])}" target="_blank" rel="noopener">Google Maps</a>
          <a href="{esc(SITE['tender_url'])}" target="_blank" rel="noopener">Ayo Tender</a>
          <a href="{esc(SITE['line_url'])}" target="_blank" rel="noopener">LINE</a>
        </div>
      </div>
      <div><h3>Layanan</h3><ul>
        <li><a href="{pre}produk/">Katalog Produk</a></li><li><a href="{pre}layanan/">Layanan Percetakan</a></li>
        <li><a href="{pre}solusi-perusahaan/">Solusi Perusahaan</a></li><li><a href="{pre}kemasan-branding/">Kemasan &amp; Branding</a></li>
        <li><a href="{pre}pengadaan-tender/">Pengadaan &amp; Tender</a></li></ul></div>
      <div><h3>Bantuan</h3><ul>
        <li><a href="{pre}cara-pemesanan/">Cara Pemesanan</a></li><li><a href="{pre}tools/">Tools &amp; Kalkulator</a></li>
        <li><a href="{pre}faq/">FAQ</a></li><li><a href="{pre}artikel/">Artikel</a></li><li><a href="{pre}testimoni/">Testimoni</a></li>
        <li><a href="{pre}peta-situs/">Peta Situs</a></li></ul></div>
      <div><h3>Kontak</h3><ul>
        <li>{esc(SITE['address'])}</li>
        <li>Telp. <a href="{tel_link(SITE['phone'])}">{esc(SITE['phone'])}</a> · Fax {esc(SITE['fax'])}</li>
        <li>WA: <a href="https://wa.me/{WA}">0812-3137-922</a> · <a href="https://wa.me/{WA2}">0851-0022-2074</a></li>
        <li><a href="mailto:{esc(SITE['email'])}">{esc(SITE['email'])}</a></li>
        <li>{esc(SITE['hours'])}</li></ul></div>
    </div>
    <div class="foot-bottom"><span>© <span data-year>2026</span> {esc(SITE['name'])}. Semua hak dilindungi.</span><span>Pemilik: {esc(SITE['owner'])}</span></div>
  </div>
</footer>
<a class="wa-float" data-wa-text="Halo Sey's Printing, saya ingin konsultasi kebutuhan cetak." href="https://wa.me/{WA}" aria-label="Konsultasi via WhatsApp">{ICON_WA}<span>Konsultasi WA</span></a>
'''

def scripts(out, calc=False):
    pre = depth_prefix(out)
    s = f'<script src="{pre}js/main.js" defer></script>\n'
    if calc:
        s = (f'<script>window.SEY_HARGA={json.dumps({k: v for k, v in HARGA.items() if not k.startswith("_")}, ensure_ascii=False)};</script>\n'
             f'<script src="{pre}js/calc-core.js" defer></script>\n<script src="{pre}js/calc-ui.js" defer></script>\n') + s
    return s

REL_ATTR = re.compile(r'(href|src)="(?!https?:|#|mailto:|tel:|\.\./|/|data:)([^"]*)"')
def page(out, title, desc, body, active='', calc=False, ld=None, img=None, bodyextra=''):
    PAGES.append((out, title, desc))
    pre_b = depth_prefix(out)
    if pre_b:  # tulis path di body relatif terhadap root, lalu sesuaikan kedalaman halaman
        body = REL_ATTR.sub(lambda m: f'{m.group(1)}="{pre_b}{m.group(2)}"', body)
    doc = head(out, title, desc, ld, img) + f'<body data-wa="{WA}" class="{bodyextra}">\n' + header(out, active) + \
          '<main id="konten">\n' + body + '\n</main>\n' + footer(out) + scripts(out, calc) + '</body>\n</html>\n'
    path = os.path.join(ROOT, out)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(doc)

def crumbs(out, items):
    pre = depth_prefix(out)
    parts = [f'<a href="{pre}">Beranda</a>'] + [f'<a href="{pre}{h}">{t}</a>' if h else t for h, t in items]
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<span>/</span>'.join(parts) + '</nav>'

def bc_ld(out, items):
    base = SITE['url'].rstrip('/')
    els = [{"@type": "ListItem", "position": 1, "name": "Beranda", "item": base + '/'}]
    for i, (h, t) in enumerate(items, start=2):
        els.append({"@type": "ListItem", "position": i, "name": t, "item": base + '/' + h})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": els}

def pagehero(out, title, lead, items):
    return f'''<section class="page-hero"><div class="wrap">{crumbs(out, items)}
<span class="eyebrow">Sey's Printing</span><h1>{esc(title)}</h1><p class="lead" style="max-width:62ch">{esc(lead)}</p></div></section>'''

def cta_band(out, h, p, wa_msg, extra=''):
    pre = depth_prefix(out)
    return f'''<section style="padding-top:0"><div class="wrap"><div class="band reveal">
<div><h2>{esc(h)}</h2><p>{esc(p)}</p></div>
<div class="btn-row"><a class="btn btn-wa" data-wa-text="{wa_text_attr(wa_msg)}" href="https://wa.me/{WA}">{ICON_WA}Konsultasi WhatsApp</a>{extra}</div>
</div></div></section>'''

def img_tag(name, alt, w=1200, h=None, loading='lazy', cls=''):
    src = f'assets/img/{name}.webp'
    return f'<img src="{{P}}{src}" alt="{esc(alt)}" loading="{loading}" decoding="async"' + (f' class="{cls}"' if cls else '') + '>'

def img_for(out, name, alt, loading='lazy', cls=''):
    pre = depth_prefix(out)
    return f'<img src="{pre}assets/img/{name}.webp" alt="{esc(alt)}" loading="{loading}" decoding="async"' + (f' class="{cls}"' if cls else '') + '>'

def prod_by_slug(s):
    return next(p for p in PRODUCTS if p['slug'] == s)

def product_card(out, p, order):
    pre = depth_prefix(out)
    if p.get('img'):
        im = f'<img src="{pre}assets/img/{p["img"]}.webp" alt="Contoh produk {esc(p["name"])}" loading="lazy" decoding="async" width="600" height="450">'
        cls = 'card-img'
    else:
        im = '<span>Foto produk segera ditambahkan</span>'; cls = 'card-img empty'
    kw = (p['name'] + ' ' + CATNAME.get(p['category'], '')).lower()
    return f'''<article class="card reveal" data-name="{esc(p['name'])}" data-cat="{p['category']}" data-order="{order}" data-keywords="{esc(kw)}">
<a href="{pre}produk/{p['slug']}/" class="{cls}" tabindex="-1" aria-hidden="true">{im}</a>
<div class="card-body"><span class="tag">{esc(CATNAME.get(p['category'],''))}</span><h3><a href="{pre}produk/{p['slug']}/" style="color:inherit">{esc(p['name'])}</a></h3>
<p>{esc(p['desc_source'])}</p><a class="more" href="{pre}produk/{p['slug']}/">Lihat detail →</a></div></article>'''

def faq_items():
    return [
        ("Apakah harga bisa langsung dilihat di website?", "Tidak semua harga kami tampilkan langsung, karena harga tergantung ukuran, bahan, jumlah, warna, dan finishing. Gunakan kalkulator di menu Tools untuk gambaran awal, lalu konsultasikan via WhatsApp untuk estimasi resmi."),
        ("Bagaimana cara memesan?", "Mulai dari konsultasi kebutuhan, pemilihan produk, pengiriman spesifikasi, estimasi harga, persetujuan desain, produksi, hingga pengiriman. Rincian ada di halaman Cara Pemesanan."),
        ("Apakah bisa cetak dalam jumlah kecil?", "Silakan tanyakan jumlah minimum tiap produk melalui WhatsApp, karena ketentuan dapat berbeda per jenis cetak."),
        ("Bisakah saya mengirim desain sendiri?", "Bisa. Kirim file desain melalui WhatsApp. Tim kami akan memeriksa kesesuaian ukuran dan resolusi sebelum produksi."),
        ("Apakah Sey's Printing melayani perusahaan dan instansi?", "Ya. Kami melayani kebutuhan perusahaan, UMKM, instansi, dan perorangan. Untuk kebutuhan pengadaan, lihat halaman Pengadaan &amp; Tender."),
        ("Di mana lokasi percetakan?", "Kami berlokasi di Perumahan Griya Bhayangkara Permai, Urangagung–Jedongdukuh, Sidoarjo. Lihat halaman Lokasi untuk peta dan petunjuk arah."),
        ("Jam operasional kapan?", "Senin sampai Sabtu, pukul 07.30–16.30 WIB."),
    ]

UKURAN_NOTA = {
    'full-f4': {'label': 'Full F4', 'ukuran': '21.5 x 33 cm', 'buku_per_rim': 10},
    'half-f4': {'label': '1/2 F4', 'ukuran': '21.5 x 16.5 cm', 'buku_per_rim': 20},
    'third-f4': {'label': '1/3 F4', 'ukuran': '21.5 x 11 cm', 'buku_per_rim': 30},
    'quarter-f4': {'label': '1/4 F4', 'ukuran': '10.75 x 16.5 cm', 'buku_per_rim': 40},
    'sixth-f4': {'label': '1/6 F4', 'ukuran': '10.75 x 11 cm', 'buku_per_rim': 60},
    'eighth-f4': {'label': '1/8 F4', 'ukuran': '10.75 x 8.25 cm', 'buku_per_rim': 80}}
PRODUK_FORM = ['Banner', 'X-Banner', 'Kartu Nama', 'Brosur', 'Leaflet', 'Megazine', 'Buku Yasin', 'Paper Bag Custom', 'Label Pakan Ternak', 'Undangan Pernikahan', 'Papan Nama Acrylic']
TOOLS = [
    ('kalkulator-nota-ncr', 'Kalkulator Nota NCR'),
    ('kalkulator-produk', 'Kalkulator Produk Cetak'),
    ('preview-desain', 'Preview Desain'),
    ('permintaan-penawaran', 'Permintaan Penawaran B2B'),
]


# ---------- Beranda ----------
def build_home():
    out = 'index.html'
    pre = ''
    slides = [
        # (eyebrow, h1, lead, cta1=(href,label,class), cta2=('wa',label,class,pesan)|('link',label,class,href), foto, alt)
        ('Solusi Percetakan Bisnis', 'Solusi Percetakan Bisnis untuk Kebutuhan Perusahaan',
         'Dari kartu nama dan brosur hingga banner dan label, Sey\'s Printing membantu bisnis mencetak materi promosi dan operasional dengan hasil rapi dan sesuai kebutuhan.',
         ('produk/', 'Lihat Produk', 'btn-primary'), ('wa', 'Konsultasi WhatsApp', 'btn-wa', 'Halo Sey\'s Printing, saya ingin konsultasi kebutuhan percetakan perusahaan.'), 'img1-1502346034', 'Mesin cetak banner Sey\'s Printing'),
        ('Kemasan dan Branding', 'Kemasan dan Branding yang Konsisten',
         'Paper bag custom, brosur, leaflet, dan materi branding lain untuk memperkuat identitas bisnis Anda di setiap titik sentuh pelanggan.',
         ('produk/', 'Jelajahi Katalog', 'btn-primary'), ('wa', 'Konsultasi Kebutuhan', 'btn-ghost', 'Halo Sey\'s Printing, saya ingin konsultasi kebutuhan kemasan dan branding.'), 'img3-1502346050', 'Contoh brosur lipat tiga untuk branding'),
        ('Percetakan Custom', 'Percetakan Custom untuk Undangan dan Kebutuhan Khusus',
         'Undangan custom, banner, x-banner, papan nama acrylic, dan buku. Setiap pesanan kami sesuaikan dengan ukuran, bahan, dan jumlah yang Anda butuhkan.',
         ('layanan/', 'Lihat Layanan', 'btn-primary'), ('link', 'Ajukan Penawaran', 'btn-ghost', 'tools/permintaan-penawaran/'), 'img17-1503996528', 'Contoh desain undangan custom'),
    ]
    sl = ''
    for i, (eyebrow, h, p, cta1, cta2, img, alt) in enumerate(slides):
        if cta2[0] == 'wa':
            c2 = f'<a class="btn {cta2[2]}" data-wa-text="{wa_text_attr(cta2[3])}" href="https://wa.me/{WA}">{ICON_WA}{cta2[1]}</a>'
        else:
            c2 = f'<a class="btn {cta2[2]}" href="{cta2[3]}">{cta2[1]}</a>'
        sl += (f'<div class="slide{" active" if i == 0 else ""}" role="group" aria-roledescription="slide" aria-label="{i+1} dari 3" aria-hidden="{"false" if i == 0 else "true"}">'
               f'<div class="slide-text"><span class="eyebrow">{eyebrow}</span><h1>{h}</h1><p>{p}</p>'
               f'<div class="btn-row slide-cta"><a class="btn {cta1[2]}" href="{cta1[0]}">{cta1[1]}</a>{c2}</div></div>'
               f'<div class="slide-media"><img src="assets/img/{img}.webp" alt="{esc(alt)}" width="960" height="677" '
               f'{"fetchpriority=\"high\"" if i == 0 else "loading=\"lazy\""} decoding="async"></div></div>\n')
    hero = f'''<section class="hero" data-slider aria-roledescription="carousel" aria-label="Sorotan layanan">
<div class="slides">{sl}</div>
<div class="hero-controls"><div class="dots" role="group" aria-label="Pilih slide"></div>
<div class="arrows"><button class="arrow" type="button" data-prev aria-label="Slide sebelumnya">‹</button>
<button class="arrow" type="button" data-next aria-label="Slide berikutnya">›</button>
<button class="pause" type="button" data-pause aria-pressed="false" aria-label="Jeda slide otomatis">❚❚</button></div></div>
</section>'''
    trust = '''<div class="trust"><div class="wrap"><ul>
<li><span>Kualitas</span>Hasil cetak rapi dan tajam</li><li><span>Ketepatan</span>Komitmen ketepatan waktu</li>
<li><span>Pelayanan</span>Tim responsif via WhatsApp</li><li><span>Lengkap</span>Banyak jenis produk cetak</li></ul></div></div>'''
    about = f'''<section><div class="wrap split">
<div class="split-text reveal"><span class="eyebrow">Tentang Sey's Printing</span><h2>Mitra cetak untuk bisnis, UMKM, dan instansi</h2>
<p class="lead">Sey's Printing menghadirkan layanan cetak profesional dengan mengutamakan kualitas hasil, ketepatan waktu, dan pelayanan yang responsif.</p>
<p>Mulai dari kartu nama, brosur, leaflet, banner, stiker, katalog, hingga kemasan produk dan media promosi lainnya, kami siap membantu mewujudkan hasil cetak yang menarik dan sesuai kebutuhan bisnis Anda.</p>
<ul class="checks"><li>Hasil cetak rapi, tajam, dan berkualitas</li><li>Didukung proses produksi yang modern</li><li>Melayani perusahaan, UMKM, instansi, maupun perorangan</li></ul>
<div class="btn-row" style="margin-top:24px"><a class="btn btn-primary" href="tentang-kami/">Profil Perusahaan</a></div></div>
<div class="brand-panel reveal"><img src="assets/img/logo-seys.png" alt="Logo Sey's Printing" width="532" height="126" loading="lazy"><p>Percetakan kantor, promosi, dan kemasan di Sidoarjo</p></div></div></section>'''
    prods = [p for p in PRODUCTS if p['category'] == 'produk-unggulan']
    grid = ''.join(product_card(out, p, i) for i, p in enumerate(prods))
    catalog = f'''<section style="background:var(--soft)"><div class="wrap">
<div class="section-head reveal"><span class="eyebrow">Produk Unggulan</span><h2>Produk cetak yang paling sering dipesan</h2><p class="muted">Pilih produk untuk melihat detail, atau hitung estimasi awal di menu Tools.</p></div>
<div class="grid">{grid}</div>
<div class="btn-row" style="margin-top:28px"><a class="btn btn-ghost" href="produk/">Lihat semua produk</a></div></div></section>'''
    b2b = f'''<section><div class="wrap split reverse">
<div class="split-text reveal"><span class="eyebrow">Solusi Percetakan Perusahaan</span><h2>Untuk pabrik, perkantoran, dan distributor</h2>
<p>Kebutuhan cetak perusahaan biasanya berulang dan menuntut kepastian jumlah, ukuran, dan waktu. Kami membantu menyiapkan penawaran yang jelas untuk kebutuhan tersebut.</p>
<div class="btn-row" style="margin-top:20px"><a class="btn btn-primary" href="solusi-perusahaan/">Lihat solusi perusahaan</a><a class="btn btn-ghost" href="tools/permintaan-penawaran/">Permintaan penawaran</a></div></div>
<div class="split-media reveal">{img_for(out,'img4-1502346088','Contoh x-banner untuk promosi')}</div></div></section>'''
    kemasan = f'''<section style="padding-top:0"><div class="wrap split">
<div class="split-media reveal">{img_for(out,'img7-1503994774','Contoh paper bag custom')}</div>
<div class="split-text reveal"><span class="eyebrow">Kemasan &amp; Branding</span><h2>Paper bag custom dan kemasan yang mendukung brand</h2>
<p>Paper bag custom, label, dan materi branding kami siapkan sesuai ukuran dan kebutuhan usaha Anda.</p>
<div class="btn-row" style="margin-top:20px"><a class="btn btn-primary" href="kemasan-branding/">Pelajari kemasan &amp; branding</a></div></div></div></section>'''
    steps = [('Konsultasi kebutuhan', 'Ceritakan produk, jumlah, dan tujuan penggunaan.'), ('Pemilihan produk', 'Kami bantu memilih jenis dan spesifikasi yang sesuai.'),
             ('Pengiriman spesifikasi', 'Kirim ukuran, bahan, dan file desain bila sudah siap.'), ('Estimasi harga', 'Anda menerima estimasi harga dan waktu pengerjaan.'),
             ('Persetujuan desain', 'Desain diperiksa dan disetujui sebelum produksi.'), ('Produksi', 'Pesanan dikerjakan sesuai spesifikasi yang disepakati.'),
             ('Pengiriman', 'Pesanan dikirim atau diambil sesuai kesepakatan.')]
    st = ''.join(f'<li><div><h3>{h}</h3><p>{p}</p></div></li>' for h, p in steps)
    process = f'''<section style="background:var(--soft)"><div class="wrap">
<div class="section-head reveal"><span class="eyebrow">Cara Pemesanan</span><h2>Tujuh langkah sederhana</h2></div>
<ol class="steps reveal" style="max-width:820px">{st}</ol>
<div class="btn-row" style="margin-top:24px"><a class="btn btn-primary" href="cara-pemesanan/">Detail cara pemesanan</a></div></div></section>'''
    tl = ''.join(f'<a class="tool" href="tools/{p}/" style="text-decoration:none;color:inherit"><span class="tool-ico" aria-hidden="true">{i+1}</span><h3>{l}</h3><p>{d}</p><span class="more">Buka tools →</span></a>' for i, ((p, l), d) in enumerate(zip(TOOLS, [
        'Hitung estimasi nota NCR dengan rangkap, finishing, dan jumlah rim.',
        'Hitung luas dan estimasi untuk banner, kartu nama, brosur, dan produk lain.',
        'Lihat pratinjau kartu nama, banner, atau undangan, lalu unduh gambarnya.',
        'Susun permintaan penawaran untuk kebutuhan perusahaan dalam satu pesan.'])))
    tools = f'''<section><div class="wrap">
<div class="section-head reveal"><span class="eyebrow">Tools</span><h2>Bantu perhitungan sebelum memesan</h2><p class="muted">Hasil kalkulator adalah estimasi awal. Harga final ditentukan setelah konfirmasi spesifikasi.</p></div>
<div class="tool-grid reveal">{tl}</div></div></section>'''
    tender = f'''<section style="padding-top:0"><div class="wrap"><div class="band reveal">
<div><h2>Kebutuhan pengadaan dan tender?</h2><p>Kami melayani kebutuhan cetak untuk perusahaan dan instansi, termasuk penyusunan penawaran dan informasi layanan pengadaan.</p></div>
<div class="btn-row"><a class="btn btn-primary" href="pengadaan-tender/">Info pengadaan</a><a class="btn btn-ghost" style="background:#fff" href="{esc(SITE['tender_url'])}" target="_blank" rel="noopener">Profil Ayo Tender</a></div></div></div></section>'''
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq_items()[:5])
    faqs = f'''<section style="background:var(--soft)"><div class="wrap">
<div class="section-head center reveal"><span class="eyebrow">FAQ</span><h2>Pertanyaan yang sering diajukan</h2></div>
<div class="faq reveal">{faq}</div><div class="btn-row" style="justify-content:center;margin-top:24px"><a class="btn btn-ghost" href="faq/">Lihat semua FAQ</a></div></div></section>'''
    arts = ''.join(f'''<article class="card reveal"><a href="artikel/{s}/" class="card-img" tabindex="-1" aria-hidden="true"><img src="assets/img/{im}.webp" alt="" loading="lazy" width="600" height="300"></a>
<div class="card-body"><h3><a href="artikel/{s}/" style="color:inherit">{t}</a></h3><a class="more" href="artikel/{s}/">Baca artikel →</a></div></article>''' for s, t, im in ARTICLES)
    blog = f'''<section><div class="wrap"><div class="section-head reveal"><span class="eyebrow">Artikel</span><h2>Panduan percetakan</h2></div>
<div class="grid">{arts}</div></div></section>'''
    loc = f'''<section style="padding-top:0"><div class="wrap"><div class="band reveal" style="background:var(--red)">
<div><h2>Kunjungi atau hubungi kami</h2><p style="color:#f6e7e7">{esc(SITE['address'])}. Senin–Sabtu, 07.30–16.30 WIB.</p></div>
<div class="btn-row"><a class="btn btn-ghost" style="background:#fff" href="lokasi/">Lihat lokasi</a><a class="btn btn-wa" data-wa-text="Halo Sey's Printing, saya ingin konsultasi kebutuhan cetak." href="https://wa.me/{WA}">{ICON_WA}WhatsApp</a></div></div></div></section>'''
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": SITE['name'], "url": SITE['url']},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": re.sub('<[^>]+>', '', q), "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in faq_items()[:5]]}]
    body = hero + trust + about + catalog + b2b + kemasan + process + tools + tender + faqs + blog + loc
    page(out, "Percetakan Sidoarjo & Digital Printing | Sey's Printing",
         'Sey\'s Printing, percetakan di Sidoarjo untuk kartu nama, brosur, leaflet, banner, paper bag, undangan, dan kebutuhan cetak perusahaan.',
         body, active='home', ld=ld, bodyextra='home')

# ---------- Halaman statis ----------
def build_static():
    # Tentang
    out = 'tentang-kami/index.html'
    body = pagehero(out, 'Tentang Sey\'s Printing', 'Mitra percetakan untuk bisnis, instansi, UMKM, dan perorangan di Sidoarjo.', [('', 'Tentang Kami')]) + f'''
<section><div class="wrap split"><div class="split-text reveal"><span class="eyebrow">Profil perusahaan</span><h2>CV. SEY'S PRINTING</h2>
<p>Sey's Printing adalah usaha percetakan yang berlokasi di Sidoarjo. Kami melayani berbagai kebutuhan cetak, mulai dari materi promosi, kebutuhan kantor, hingga kemasan produk.</p>
<p>Kami mengutamakan kualitas hasil, ketepatan waktu, dan pelayanan yang responsif dalam setiap pesanan.</p></div>
<div class="brand-panel reveal"><img src="assets/img/logo-seys.png" alt="Logo Sey's Printing" width="532" height="126" loading="lazy"><p>Mitra cetak untuk bisnis, instansi, dan perorangan</p></div></div></section>
<section style="background:var(--soft)"><div class="wrap"><div class="section-head reveal"><span class="eyebrow">Bidang usaha</span><h2>Yang kami kerjakan</h2></div>
<div class="grid">''' + ''.join(f'<div class="card reveal" style="padding:20px"><h3>{t}</h3><p class="muted" style="font-size:14.5px;margin:0">{d}</p></div>' for t, d in [
    ('Percetakan Promosi', 'Brosur, leaflet, kartu nama, banner, x-banner, dan megazine.'),
    ('Percetakan Kantor & Perusahaan', 'Kebutuhan cetak rutin untuk perkantoran, instansi, dan perusahaan.'),
    ('Undangan & Buku', 'Undangan custom, buku yasin, dan cetak buku.'),
    ('Kemasan & Label', 'Paper bag custom dan label produk, termasuk label pakan ternak.'),
    ('Display & Papan', 'Papan nama acrylic dan media display lainnya.')]) + f'''</div></div></section>
<section><div class="wrap split reverse"><div class="split-text reveal"><span class="eyebrow">Keunggulan layanan</span><h2>Yang bisa Anda harapkan</h2>
<ul class="checks"><li>Hasil cetak rapi, tajam, dan berkualitas</li><li>Proses produksi yang modern dan tim yang berpengalaman</li><li>Pelayanan responsif melalui WhatsApp dan telepon</li><li>Pilihan produk untuk perusahaan, UMKM, instansi, dan individu</li></ul></div>
<div class="split-media reveal">{img_for(out,'img1-1502346034','Mesin cetak banner di workshop')}</div></div></section>
<section style="padding-top:0"><div class="wrap"><div class="section-head reveal"><span class="eyebrow">Informasi perusahaan</span><h2>Data resmi</h2></div>
<div class="panel reveal" style="max-width:820px"><table class="spec-table"><tbody>
<tr><th>Nama</th><td>{esc(SITE['name'])}</td></tr><tr><th>Pemilik</th><td>{esc(SITE['owner'])}</td></tr>
<tr><th>Alamat</th><td>{esc(SITE['address'])}</td></tr><tr><th>Telepon</th><td><a href="{tel_link(SITE['phone'])}">{esc(SITE['phone'])}</a> · Fax {esc(SITE['fax'])}</td></tr>
<tr><th>WhatsApp</th><td><a href="https://wa.me/{WA}">0812-3137-922</a> · <a href="https://wa.me/{WA2}">0851-0022-2074</a></td></tr>
<tr><th>Email</th><td><a href="mailto:{esc(SITE['email'])}">{esc(SITE['email'])}</a></td></tr>
<tr><th>Jam operasional</th><td>{esc(SITE['hours'])}</td></tr></tbody></table></div></div></section>
''' + cta_band(out, 'Ceritakan kebutuhan cetak Anda', 'Kami bantu menentukan produk dan spesifikasi yang tepat.', 'Halo Sey\'s Printing, saya ingin tahu lebih banyak tentang layanan Anda.')
    page(out, 'Tentang Kami | Sey\'s Printing Sidoarjo', 'Profil CV. Sey\'s Printing, percetakan di Sidoarjo: bidang usaha, keunggulan layanan, dan informasi perusahaan.', body, active='about',
         ld=[bc_ld(out, [('', 'Tentang Kami')])])

    # Layanan
    out = 'layanan/index.html'
    svc = [('Percetakan Offset & Digital', 'Pilih metode cetak sesuai jumlah dan kebutuhan. Artikel kami membahas perbedaannya.', 'artikel/percetakan-offset-vs-digital-printing-mana-yang-lebih-cocok/'),
           ('Finishing Cetak', 'Laminasi, lipat, jilid, dan finishing lain untuk hasil yang lebih premium.', 'artikel/jenis-jenis-finishing-percetakan-yang-membuat-hasil-lebih-premium/'),
           ('Kartu Nama & Brosur', 'Cetak kartu nama, brosur, dan leaflet untuk promosi usaha.', 'produk/kartu-nama/'),
           ('Banner & Display', 'Banner, x-banner, dan papan nama acrylic untuk promosi di lokasi.', 'produk/banner/'),
           ('Undangan & Buku', 'Undangan custom dan cetak buku, termasuk buku yasin.', 'produk/undangan-pernikahan/'),
           ('Kemasan & Paper Bag', 'Paper bag custom dan label produk untuk kebutuhan kemasan.', 'kemasan-branding/')]
    cards = ''.join(f'<a class="card reveal" href="{h}" style="text-decoration:none;color:inherit;padding:22px"><h3>{t}</h3><p class="muted" style="font-size:14.5px;margin:0 0 12px">{d}</p><span class="more" style="color:var(--red);font-weight:700">Pelajari →</span></a>' for t, d, h in svc)
    body = pagehero(out, 'Layanan Percetakan', 'Layanan cetak untuk promosi, kantor, kemasan, dan kebutuhan custom.', [('', 'Layanan')]) + f'''
<section><div class="wrap"><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(260px,1fr))">{cards}</div>
<div class="btn-row" style="margin-top:32px"><a class="btn btn-primary" href="tools/">Buka tools &amp; kalkulator</a><a class="btn btn-ghost" href="produk/">Lihat katalog</a></div></div></section>''' + cta_band(out, 'Butuh layanan lain?', 'Tanyakan kebutuhan Anda melalui WhatsApp. Kami bantu carikan solusinya.', 'Halo Sey\'s Printing, saya ingin menanyakan layanan cetak.')
    page(out, 'Layanan Percetakan Sidoarjo | Sey\'s Printing', 'Layanan percetakan Sey\'s Printing: offset dan digital, finishing, kartu nama, brosur, banner, undangan, dan paper bag custom.', body, active='service',
         ld=[bc_ld(out, [('layanan/', 'Layanan')])])

    # Solusi perusahaan
    out = 'solusi-perusahaan/index.html'
    segs = [('Pabrik', 'Label, label produk, dan dokumen operasional dalam jumlah berulang.'), ('Perkantoran', 'Formulir, nota, map, dan materi internal dan eksternal.'),
            ('Manufaktur', 'Label, katalog produk, dan materi standar operasional.'), ('Distributor', 'Brosur produk, leaflet, dan materi promosi lapangan.'),
            ('UMKM', 'Kartu nama, brosur, banner, dan paper bag untuk mulai usaha.'), ('Perusahaan B2B', 'Penawaran terstruktur untuk pembelian berulang dan proyek cetak.')]
    cards = ''.join(f'<div class="card reveal" style="padding:22px"><h3>{t}</h3><p class="muted" style="font-size:14.5px;margin:0">{d}</p></div>' for t, d in segs)
    body = pagehero(out, 'Solusi Percetakan Perusahaan', 'Untuk pabrik, perkantoran, manufaktur, distributor, UMKM, dan perusahaan B2B.', [('', 'Solusi Perusahaan')]) + f'''
<section><div class="wrap split"><div class="split-text reveal"><span class="eyebrow">Untuk perusahaan</span><h2>Kebutuhan cetak yang rutin dan terukur</h2>
<p>Untuk pembelian berulang, kami bantu menyusun penawaran yang jelas: jenis produk, ukuran, bahan, jumlah, finishing, dan tenggat waktu.</p>
<div class="btn-row" style="margin-top:20px"><a class="btn btn-primary" href="tools/permintaan-penawaran/">Ajukan penawaran B2B</a><a class="btn btn-ghost" href="pengadaan-tender/">Info pengadaan</a></div></div>
<div class="split-media reveal">{img_for(out,'img4-1502346088','Contoh x-banner untuk perusahaan')}</div></div></section>
<section style="background:var(--soft)"><div class="wrap"><div class="section-head reveal"><span class="eyebrow">Segmen</span><h2>Kami melayani</h2></div><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(240px,1fr))">{cards}</div></div></section>''' + cta_band(out, 'Minta penawaran untuk perusahaan', 'Kirim kebutuhan dalam satu pesan. Tim kami akan menghubungi kembali.', 'Halo Sey\'s Printing, saya ingin meminta penawaran untuk kebutuhan perusahaan.', '<a class="btn btn-ghost" style="background:#fff" href="tools/permintaan-penawaran/">Form penawaran</a>')
    page(out, 'Solusi Percetakan Perusahaan | Sey\'s Printing', 'Solusi cetak untuk pabrik, perkantoran, manufaktur, distributor, UMKM, dan perusahaan B2B di Sidoarjo.', body, active='b2b',
         ld=[bc_ld(out, [('solusi-perusahaan/', 'Solusi Perusahaan')])])

    # Kemasan & branding
    out = 'kemasan-branding/index.html'
    pk = [prod_by_slug(s) for s in ['paper-bag-custom', 'label-pakan-ternak', 'brosur', 'leaflet']]
    cards = ''.join(product_card(out, p, i) for i, p in enumerate(pk))
    body = pagehero(out, 'Kemasan & Branding', 'Paper bag custom, label, dan materi branding untuk memperkuat identitas usaha.', [('', 'Kemasan & Branding')]) + f'''
<section><div class="wrap split"><div class="split-media reveal">{img_for(out,'img7-1503994774','Contoh paper bag custom')}</div>
<div class="split-text reveal"><span class="eyebrow">Paper bag & label</span><h2>Kemasan yang mendukung brand Anda</h2>
<p>Kemasan adalah bagian dari pengalaman pelanggan. Kami siapkan paper bag, label, dan materi pendukung sesuai ukuran dan kebutuhan Anda.</p>
<ul class="checks"><li>Paper bag custom dengan ukuran sesuai produk</li><li>Label produk untuk berbagai kebutuhan</li><li>Brosur dan leaflet sebagai materi pendukung</li></ul></div></div></section>
<section style="background:var(--soft)"><div class="wrap"><div class="section-head reveal"><span class="eyebrow">Produk terkait</span><h2>Pilih produk kemasan &amp; branding</h2></div><div class="grid">{cards}</div></div></section>''' + cta_band(out, 'Konsultasi kemasan Anda', 'Kirim ukuran dan jumlah. Kami bantu menentukan spesifikasi dan estimasinya.', 'Halo Sey\'s Printing, saya ingin konsultasi kebutuhan kemasan dan branding.')
    page(out, 'Kemasan & Branding | Paper Bag Custom Sidoarjo | Sey\'s Printing', 'Paper bag custom, label produk, brosur, dan leaflet dari Sey\'s Printing untuk kebutuhan kemasan dan branding usaha.', body, active='',
         ld=[bc_ld(out, [('kemasan-branding/', 'Kemasan & Branding')])])

    # Cara pemesanan
    out = 'cara-pemesanan/index.html'
    steps = [('Konsultasi kebutuhan', 'Ceritakan jenis produk, jumlah, ukuran, dan tujuan penggunaan melalui WhatsApp atau form.'),
             ('Pemilihan produk', 'Kami bantu memilih produk dan bahan yang sesuai dengan kebutuhan dan anggaran.'),
             ('Pengiriman spesifikasi', 'Kirim ukuran, bahan, jumlah, dan file desain bila sudah siap.'),
             ('Estimasi harga', 'Anda menerima estimasi harga dan perkiraan waktu pengerjaan.'),
             ('Persetujuan desain', 'Desain dikirim untuk diperiksa. Produksi dimulai setelah Anda menyetujui.'),
             ('Produksi', 'Pesanan dikerjakan sesuai spesifikasi yang sudah disepakati.'),
             ('Pengiriman', 'Pesanan dikirim atau diambil sesuai kesepakatan.')]
    st = ''.join(f'<li><div><h3>{h}</h3><p>{p}</p></div></li>' for h, p in steps)
    body = pagehero(out, 'Cara Pemesanan', 'Tujuh langkah dari konsultasi hingga pengiriman.', [('', 'Cara Pemesanan')]) + f'''
<section><div class="wrap split"><div class="split-text reveal"><span class="eyebrow">Proses</span><h2>Dari konsultasi sampai pesanan siap</h2>
<p>Setiap pesanan diproses dengan persetujuan Anda di tiap tahap, supaya hasil cetak sesuai harapan.</p>
<div class="btn-row" style="margin-top:20px"><a class="btn btn-primary" href="tools/kalkulator-produk/">Hitung estimasi</a><a class="btn btn-ghost" href="kontak/">Hubungi kami</a></div></div>
<div class="split-media reveal">{img_for(out,'img3-1502346050','Contoh brosur hasil cetak')}</div></div></section>
<section style="background:var(--soft)"><div class="wrap"><ol class="steps reveal" style="max-width:820px">{st}</ol></div></section>''' + cta_band(out, 'Siap memesan?', 'Mulai dari satu pesan WhatsApp.', 'Halo Sey\'s Printing, saya ingin memesan cetak.')
    page(out, 'Cara Pemesanan | Sey\'s Printing', 'Cara memesan cetak di Sey\'s Printing: konsultasi, pemilihan produk, estimasi harga, persetujuan desain, produksi, dan pengiriman.', body, active='',
         ld=[bc_ld(out, [('cara-pemesanan/', 'Cara Pemesanan')])])

    # Pengadaan & tender
    out = 'pengadaan-tender/index.html'
    body = pagehero(out, 'Pengadaan & Tender', 'Informasi layanan percetakan untuk kebutuhan pengadaan perusahaan dan instansi.', [('', 'Pengadaan & Tender')]) + f'''
<section><div class="wrap split"><div class="split-text reveal"><span class="eyebrow">Pengadaan</span><h2>Melayani kebutuhan cetak untuk perusahaan dan instansi</h2>
<p>Kami dapat membantu menyiapkan penawaran cetak untuk kebutuhan pengadaan. Silakan cantumkan spesifikasi, jumlah, dan tenggat waktu dalam permintaan Anda.</p>
<p>Profil kami juga tercantum di direktori Ayo Tender.</p>
<div class="btn-row" style="margin-top:20px"><a class="btn btn-primary" href="{esc(SITE['tender_url'])}" target="_blank" rel="noopener">Lihat profil Ayo Tender</a><a class="btn btn-ghost" href="tools/permintaan-penawaran/">Ajukan penawaran</a></div></div>
<div class="split-media reveal">{img_for(out,'img18-1503996530','Contoh desain undangan')}</div></div></section>
<section style="background:var(--soft)"><div class="wrap"><div class="section-head reveal"><span class="eyebrow">Siapkan saat meminta penawaran</span><h2>Informasi yang kami butuhkan</h2></div>
<ul class="checks reveal" style="max-width:720px"><li>Jenis produk dan jumlah cetak</li><li>Ukuran, bahan, dan finishing yang diinginkan</li><li>Tenggat waktu dan lokasi pengiriman</li><li>Dokumen perusahaan yang diminta pada proses pengadaan Anda</li></ul></div></section>''' + cta_band(out, 'Ajukan penawaran pengadaan', 'Tim kami siap membantu menyusun penawarannya.', 'Halo Sey\'s Printing, saya ingin info pengadaan cetak untuk instansi/perusahaan.')
    page(out, 'Pengadaan & Tender Cetak | Sey\'s Printing', 'Informasi pengadaan cetak untuk perusahaan dan instansi dari Sey\'s Printing, termasuk profil direktori Ayo Tender.', body, active='',
         ld=[bc_ld(out, [('pengadaan-tender/', 'Pengadaan & Tender')])])

    # Galeri
    out = 'galeri/index.html'
    imgs = [('img1-1502346034', 'Mesin cetak banner (mockup)'), ('img3-1502346050', 'Brosur lipat tiga (mockup)'), ('img2-1502346049', 'Kartu nama (contoh)'),
            ('img5-1502346195', 'Leaflet (mockup)'), ('img4-1502346088', 'X-banner (mockup)'), ('img6-1502346207', 'Megazine (mockup)'),
            ('img10-1503995359', 'Buku yasin (contoh)'), ('img7-1503994774', 'Paper bag custom'), ('img17-1503996528', 'Undangan custom'),
            ('img18-1503996530', 'Undangan custom (contoh)'), ('img19-1503997357', 'Papan nama acrylic (contoh)')]
    gal = ''.join(f'<figure class="reveal"><img src="assets/img/{n}.webp" alt="{esc(a)}" loading="lazy" width="400" height="300"><figcaption>{esc(a)}</figcaption></figure>' for n, a in imgs)
    body = pagehero(out, 'Galeri Contoh Produk', 'Contoh produk dan mockup. Bukan foto klien.', [('', 'Galeri')]) + f'''
<section><div class="wrap"><div class="notice" style="margin-top:0">Foto di halaman ini adalah contoh produk dan mockup. Foto hasil produksi asli Sey's Printing akan diperbarui setelah tersedia.</div>
<div class="gallery-grid" style="margin-top:20px">{gal}</div></div></section>''' + cta_band(out, 'Punya contoh desain sendiri?', 'Kirim desain atau referensi Anda, kami bantu buatkan estimasi.', 'Halo Sey\'s Printing, saya ingin konsultasi desain cetak.')
    page(out, 'Galeri Contoh Produk | Sey\'s Printing', 'Galeri contoh produk cetak Sey\'s Printing: banner, brosur, kartu nama, paper bag, undangan, dan papan nama acrylic.', body, active='gallery',
         ld=[bc_ld(out, [('galeri/', 'Galeri')])])

    # Testimoni
    out = 'testimoni/index.html'
    body = pagehero(out, 'Testimoni Pelanggan', 'Pendapat pelanggan tentang layanan Sey\'s Printing.', [('', 'Testimoni')]) + f'''
<section><div class="wrap" style="max-width:820px"><div class="panel reveal"><h2 style="font-size:22px">Belum ada testimoni yang ditampilkan</h2>
<p class="muted">Kami hanya menampilkan testimoni yang benar-benar dari pelanggan. Jika Anda sudah pernah memesan, silakan bagikan pengalaman Anda.</p>
<form class="form" data-form-wa="testimoni" novalidate style="margin-top:16px">
<div class="form-grid"><div class="field"><label for="t-nama">Nama*</label><input id="t-nama" name="nama" autocomplete="name" required><span class="err">Isi nama.</span></div>
<div class="field"><label for="t-wa">WhatsApp*</label><input id="t-wa" name="wa" inputmode="tel" autocomplete="tel" required><span class="err">Isi nomor WhatsApp yang aktif.</span></div>
<div class="field full"><label for="t-isi">Testimoni*</label><textarea id="t-isi" name="catatan" required></textarea><span class="err">Tulis testimoni Anda.</span></div></div>
<input type="hidden" name="produk" value="Testimoni"><input type="hidden" name="jumlah" value="1">
<p class="hint" style="font-size:13px;color:var(--muted);margin:0">Pengiriman testimoni akan dikirim melalui WhatsApp. Penyimpanan otomatis di website memerlukan backend (lihat dokumentasi).</p>
<div class="btn-row"><button class="btn btn-primary" type="submit">Siapkan pesan WhatsApp</button><a class="btn btn-wa" data-send-wa hidden href="#">Kirim via WhatsApp</a></div>
<p class="muted" data-status role="status" style="font-size:14px;margin:0"></p></form></div></div></section>'''
    page(out, 'Testimoni | Sey\'s Printing', 'Testimoni pelanggan Sey\'s Printing. Kirim pengalaman Anda setelah memesan cetak.', body, active='', calc=True,
         ld=[bc_ld(out, [('testimoni/', 'Testimoni')])])

    # FAQ
    out = 'faq/index.html'
    items = faq_items()
    body = pagehero(out, 'Pertanyaan Umum', 'Jawaban singkat untuk pertanyaan yang sering diajukan.', [('', 'FAQ')]) + f'''
<section><div class="wrap"><div class="faq reveal">{''.join(f'<details{" open" if i==0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i,(q,a) in enumerate(items))}</div></div></section>''' + cta_band(out, 'Pertanyaan lain?', 'Tanyakan langsung melalui WhatsApp.', 'Halo Sey\'s Printing, saya punya pertanyaan.')
    ld = [bc_ld(out, [('faq/', 'FAQ')]), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": re.sub('<[^>]+>', '', q), "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in items]}]
    page(out, 'FAQ Percetakan | Sey\'s Printing', 'Pertanyaan umum seputar pemesanan cetak di Sey\'s Printing: harga, cara memesan, desain, dan jam operasional.', body, active='', ld=ld)

    # Lokasi
    out = 'lokasi/index.html'
    body = pagehero(out, 'Lokasi & Kontak', 'Alamat, jam operasional, dan cara menghubungi kami.', [('', 'Lokasi')]) + f'''
<section><div class="wrap split"><div class="split-text reveal"><span class="eyebrow">Alamat</span><h2>CV. SEY'S PRINTING</h2>
<p>{esc(SITE['address'])}</p>
<table class="spec-table"><tbody><tr><th>Jam operasional</th><td>{esc(SITE['hours'])}</td></tr><tr><th>Telepon</th><td><a href="{tel_link(SITE['phone'])}">{esc(SITE['phone'])}</a></td></tr>
<tr><th>WhatsApp</th><td><a href="https://wa.me/{WA}">0812-3137-922</a><br><a href="https://wa.me/{WA2}">0851-0022-2074</a></td></tr><tr><th>Email</th><td><a href="mailto:{esc(SITE['email'])}">{esc(SITE['email'])}</a></td></tr></tbody></table>
<div class="btn-row" style="margin-top:20px"><a class="btn btn-primary" href="{esc(SITE['maps_url'])}" target="_blank" rel="noopener">Buka Google Maps</a><a class="btn btn-ghost" href="{esc(SITE['maps_url'])}" target="_blank" rel="noopener">Petunjuk arah</a><a class="btn btn-wa" data-wa-text="Halo Sey's Printing, saya ingin bertanya lokasi dan jadwal." href="https://wa.me/{WA}">{ICON_WA}Hubungi WhatsApp</a></div>
<p class="muted" style="font-size:13.5px;margin-top:16px">Peta resmi dibuka melalui tautan Google Maps. Gunakan tautan tersebut untuk arah terbaru.</p></div>
<div class="split-media reveal" style="aspect-ratio:auto;display:grid;place-items:center;padding:32px;background:var(--soft)"><div style="text-align:center"><p class="muted" style="margin-bottom:16px">Buka lokasi di Google Maps untuk peta dan petunjuk arah.</p><a class="btn btn-primary" href="{esc(SITE['maps_url'])}" target="_blank" rel="noopener">Buka di Google Maps</a></div></div></div></section>'''
    page(out, 'Lokasi Sey\'s Printing Sidoarjo | Alamat & Jam Buka', 'Alamat, jam operasional, dan kontak Sey\'s Printing di Perumahan Griya Bhayangkara Permai, Sidoarjo.', body, active='',
         ld=[bc_ld(out, [('lokasi/', 'Lokasi')])])

    # Kontak
    out = 'kontak/index.html'
    body = pagehero(out, 'Hubungi Kami', 'Konsultasi kebutuhan cetak melalui WhatsApp, telepon, atau formulir.', [('', 'Kontak')]) + f'''
<section><div class="wrap calc"><div class="reveal"><span class="eyebrow">Kontak langsung</span><h2>Telepon &amp; WhatsApp</h2>
<ul class="checks"><li>WhatsApp 1: <a href="https://wa.me/{WA}">0812-3137-922</a></li><li>WhatsApp 2: <a href="https://wa.me/{WA2}">0851-0022-2074</a></li>
<li>Telepon: <a href="{tel_link(SITE['phone'])}">{esc(SITE['phone'])}</a> · Fax {esc(SITE['fax'])}</li><li>Email: <a href="mailto:{esc(SITE['email'])}">{esc(SITE['email'])}</a></li>
<li>{esc(SITE['hours'])}</li></ul>
<div class="btn-row" style="margin-top:20px"><a class="btn btn-wa" data-wa-text="Halo Sey's Printing, saya ingin konsultasi." href="https://wa.me/{WA}">{ICON_WA}Chat WhatsApp</a><a class="btn btn-ghost" href="lokasi/">Lihat lokasi</a></div></div>
<div class="panel reveal"><h2 style="font-size:22px">Kirim pesan</h2>
<form class="form" data-form-wa="kontak" novalidate>
<div class="form-grid"><div class="field"><label for="k-nama">Nama*</label><input id="k-nama" name="nama" autocomplete="name" required><span class="err">Isi nama.</span></div>
<div class="field"><label for="k-wa">WhatsApp*</label><input id="k-wa" name="wa" inputmode="tel" autocomplete="tel" required><span class="err">Isi nomor WhatsApp yang aktif.</span></div>
<div class="field full"><label for="k-pesan">Pesan</label><textarea id="k-pesan" name="catatan"></textarea></div></div>
<input type="hidden" name="produk" value="Pertanyaan umum"><input type="hidden" name="jumlah" value="1">
<div class="btn-row"><button class="btn btn-primary" type="submit">Siapkan pesan WhatsApp</button><a class="btn btn-wa" data-send-wa hidden href="#">Kirim via WhatsApp</a></div>
<p class="muted" data-status role="status" style="font-size:14px;margin:0"></p></form></div></div></section>'''
    page(out, 'Kontak Sey\'s Printing | WhatsApp & Telepon', 'Hubungi Sey\'s Printing via WhatsApp, telepon (031) 8832748, atau email untuk konsultasi percetakan di Sidoarjo.', body, active='contact', calc=True,
         ld=[bc_ld(out, [('kontak/', 'Kontak')])])

    # Peta situs
    out = 'peta-situs/index.html'
    lk = lambda h, t: f'<li><a href="{h}">{t}</a></li>'
    body = pagehero(out, 'Peta Situs', 'Daftar halaman di website Sey\'s Printing.', [('', 'Peta Situs')]) + f'''
<section><div class="wrap"><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(230px,1fr))">
<div class="panel"><h3>Utama</h3><ul class="checks">{lk('','Beranda')}{lk('tentang-kami/','Tentang Kami')}{lk('layanan/','Layanan')}{lk('solusi-perusahaan/','Solusi Perusahaan')}{lk('kemasan-branding/','Kemasan &amp; Branding')}</ul></div>
<div class="panel"><h3>Produk</h3><ul class="checks">{lk('produk/','Semua Produk')}''' + ''.join(lk(f'produk/{p["slug"]}/', p['name']) for p in PRODUCTS) + f'''</ul></div>
<div class="panel"><h3>Tools</h3><ul class="checks">''' + ''.join(lk(f'tools/{p}/', l) for p, l in TOOLS) + f'''{lk('tools/','Semua Tools')}</ul></div>
<div class="panel"><h3>Informasi</h3><ul class="checks">{lk('cara-pemesanan/','Cara Pemesanan')}{lk('pengadaan-tender/','Pengadaan &amp; Tender')}{lk('faq/','FAQ')}{lk('testimoni/','Testimoni')}{lk('galeri/','Galeri')}{lk('artikel/','Artikel')}{lk('lokasi/','Lokasi')}{lk('kontak/','Kontak')}</ul></div>
</div></div></section>'''
    page(out, 'Peta Situs | Sey\'s Printing', 'Peta situs Sey\'s Printing: daftar seluruh halaman utama, produk, tools, dan informasi.', body, active='')

    # Artikel index
    out = 'artikel/index.html'
    arts = ''.join(f'''<article class="card reveal"><a href="artikel/{s}/" class="card-img" tabindex="-1" aria-hidden="true"><img src="assets/img/{im}.webp" alt="" loading="lazy" width="600" height="300"></a>
<div class="card-body"><h3><a href="artikel/{s}/" style="color:inherit">{t}</a></h3><a class="more" href="artikel/{s}/">Baca artikel →</a></div></article>''' for s, t, im in ARTICLES)
    body = pagehero(out, 'Artikel & Panduan Percetakan', 'Tips memilih jasa cetak, metode offset dan digital, dan finishing.', [('', 'Artikel')]) + f'<section><div class="wrap"><div class="grid">{arts}</div></div></section>'
    page(out, 'Artikel Percetakan | Sey\'s Printing', 'Artikel panduan percetakan dari Sey\'s Printing: memilih jasa cetak, offset vs digital printing, dan jenis finishing.', body, active='blog',
         ld=[bc_ld(out, [('artikel/', 'Artikel')])])
    build_articles()

def build_articles():
    for slug, title, im in ARTICLES:
        src = open(os.path.join(ARCHIVE, 'news', slug + '.html'), encoding='utf-8', errors='ignore').read()
        m = re.search(r'"articleBody": "(.*?)"\s*\n\s*\}', src, re.S)
        if not m: raise SystemExit('articleBody tidak ditemukan: ' + slug)
        text = m.group(1).replace('\\"', '"').replace('\\n', '\n').replace('\\/', '/')
        text = html.unescape(text)
        paras = [p.strip() for p in re.split(r'\n\s*\n|\n', text) if len(p.strip()) > 30]
        out = f'artikel/{slug}/index.html'
        date = re.search(r'\d{1,2} (Januari|Februari|Maret|April|Mei|Juni|Juli|Agustus|September|Oktober|November|Desember) \d{4}', src)
        dtxt = date.group(0) if date else ''
        body_p = ''.join(f'<p>{esc(p)}</p>' for p in paras)
        body = f'''<article><section class="page-hero"><div class="wrap" style="max-width:820px">{crumbs(out, [('artikel/', 'Artikel'), ('', 'Detail')])}
<span class="eyebrow">Artikel{(' · ' + dtxt) if dtxt else ''}</span><h1 style="font-size:clamp(26px,3.6vw,40px)">{esc(title)}</h1></div></section>
<section><div class="wrap" style="max-width:820px"><img src="../../assets/img/{im}.webp" alt="" width="1300" height="650" style="border-radius:18px;margin-bottom:28px;aspect-ratio:2/1;object-fit:cover" loading="eager">
<div class="article-body" style="font-size:17px;line-height:1.75">{body_p}</div>
<div class="panel" style="margin-top:40px"><h3>Butuh bantuan memilih cetak?</h3><p class="muted">Ceritakan kebutuhan Anda, kami bantu tentukan produk dan spesifikasinya.</p>
<a class="btn btn-wa" data-wa-text="Halo Sey's Printing, saya ingin konsultasi setelah membaca artikel." href="https://wa.me/{WA}">{ICON_WA}Konsultasi WhatsApp</a></div></div></section></article>'''
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": title, "image": SITE['url'] + f'assets/img/{im}.webp',
               "author": {"@type": "Organization", "name": SITE['name']}, "publisher": {"@type": "Organization", "name": SITE['name']},
               "mainEntityOfPage": canonical(out), "inLanguage": "id-ID"}, bc_ld(out, [('artikel/', 'Artikel'), (f'artikel/{slug}/', title)])]
        page(out, title + ' | Sey\'s Printing', (paras[0][:150] if paras else title), body, active='blog', ld=ld, img=f'assets/img/{im}.webp')

# ---------- Katalog & detail produk ----------
def build_products():
    out = 'produk/index.html'
    chips = ''.join(f'<button type="button" class="chip" data-filter="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k, v in [('all', 'Semua')] + CATS)
    cards = ''.join(product_card(out, p, i) for i, p in enumerate(PRODUCTS))
    body = pagehero(out, 'Katalog Produk', 'Produk cetak lengkap dari Sey\'s Printing. Pilih kategori, cari, atau urutkan sesuai kebutuhan.', [('', 'Produk')]) + f'''
<section data-catalog><div class="wrap">
<div class="toolbar"><div class="filters" role="group" aria-label="Filter kategori">{chips}</div>
<div class="controls"><label class="search"><span class="sr-only" style="position:absolute;left:-9999px">Cari produk</span><input type="search" placeholder="Cari produk…" data-search aria-label="Cari produk"></label>
<select class="select" data-sort aria-label="Urutkan produk"><option value="default">Urutan default</option><option value="az">Nama A ⇒ Z</option><option value="za">Nama Z ⇒ A</option></select>
<div class="view-toggle" role="group" aria-label="Tampilan"><button type="button" data-view="grid" aria-pressed="true">Grid</button><button type="button" data-view="list" aria-pressed="false">List</button></div></div></div>
<p class="count" data-count aria-live="polite"></p>
<div class="grid product-list" style="margin-top:16px">{cards}</div>
<div class="empty-state">Produk tidak ditemukan. Coba kata lain atau <a href="kontak/">hubungi kami</a>.</div>
<p class="muted" style="font-size:13.5px;margin-top:24px">Harga belum ditampilkan di katalog. Harga bergantung pada spesifikasi. Gunakan <a href="tools/">Tools</a> atau hubungi kami untuk estimasi.</p>
</div></section>''' + cta_band(out, 'Tidak menemukan produk yang dicari?', 'Kirim kebutuhan Anda. Kami bantu carikan produk dan spesifikasinya.', 'Halo Sey\'s Printing, saya ingin menanyakan produk cetak.')
    page(out, 'Katalog Produk Cetak | Sey\'s Printing Sidoarjo', 'Katalog produk Sey\'s Printing: banner, brosur, kartu nama, leaflet, x-banner, megazine, buku yasin, paper bag, undangan, dan papan nama acrylic.', body, active='products', calc=False,
         ld=[bc_ld(out, [('produk/', 'Produk')])])

    for p in PRODUCTS:
        out = f'produk/{p["slug"]}/index.html'
        pre = depth_prefix(out)
        imgs = []
        if p.get('img'): imgs.append((p['img'], f'{p["name"]} — contoh produk'))
        if p.get('img2'): imgs.append((p['img2'], f'{p["name"]} — contoh desain lain'))
        if imgs:
            main = f'<img class="main-img" src="{pre}assets/img/{imgs[0][0]}.webp" alt="{esc(imgs[0][1])}" width="800" height="600" loading="eager">'
            thumbs = ''.join(f'<button type="button" aria-pressed="{"true" if i==0 else "false"}" data-src="{pre}assets/img/{n}.webp" data-alt="{esc(a)}" aria-label="Lihat {esc(a)}"><img src="{pre}assets/img/{n}.webp" alt="" loading="lazy"></button>' for i, (n, a) in enumerate(imgs)) if len(imgs) > 1 else ''
            gal = f'<div class="gallery" data-gallery>{main}' + (f'<div class="thumbs">{thumbs}</div>' if thumbs else '') + '</div>'
        else:
            gal = '<div class="gallery" style="display:grid;place-items:center;min-height:320px;padding:24px;text-align:center"><p class="muted">Foto produk untuk <strong>' + esc(p['name']) + '</strong> akan ditambahkan. Hubungi kami untuk melihat contoh.</p></div>'
        jenis = JENIS.get(p['slug'])
        calc_btn = f'<a class="btn btn-ghost" href="{pre}tools/kalkulator-produk/?jenis={jenis}">Hitung estimasi</a>' if jenis else ''
        msg = f'Halo Sey\'s Printing, saya ingin menanyakan produk {p["name"]}. Mohon informasi spesifikasi dan estimasi harga.'
        related = [q for q in PRODUCTS if q['category'] == p['category'] and q['slug'] != p['slug']][:3]
        rel = ''.join(product_card(out, q, i) for i, q in enumerate(related))
        body = f'''{pagehero(out, p['name'], p['desc_source'], [('produk/', 'Produk'), ('', p['name'])])}
<section><div class="wrap detail">
<div>{gal}</div>
<div class="detail-info"><span class="tag">{esc(CATNAME.get(p['category'],''))}</span>
<h1 style="font-size:clamp(26px,3.4vw,40px);margin-top:12px">{esc(p['name'])}</h1>
<p class="lead">Produk {esc(p['name'])} dari Sey's Printing. Hubungi kami untuk konsultasi spesifikasi dan estimasi harga.</p>
<div class="price-box"><span class="muted" style="font-size:14px">Harga</span><strong>Hubungi kami untuk estimasi harga</strong><span class="muted" style="font-size:13.5px">Harga bergantung ukuran, bahan, jumlah, dan finishing.</span></div>
<table class="spec-table"><tbody>
<tr><th>Kategori</th><td>{esc(CATNAME.get(p['category'],''))}</td></tr>
<tr><th>Ketersediaan</th><td>Tersedia</td></tr>
<tr><th>Spesifikasi</th><td>Konsultasikan sesuai kebutuhan</td></tr></tbody></table>
<div class="btn-row"><a class="btn btn-wa" data-wa-text="{wa_text_attr(msg)}" href="https://wa.me/{WA}">{ICON_WA}Tanya via WhatsApp</a>{calc_btn}</div>
<div class="btn-row" style="margin-top:12px"><a class="btn btn-ghost" href="{pre}tools/permintaan-penawaran/">Permintaan penawaran</a></div>
<p class="muted" style="font-size:13.5px;margin-top:16px">Tombol WhatsApp membuka pesan yang bisa Anda ubah sebelum dikirim.</p></div>
</div></section>
{('<section style="background:var(--soft)"><div class="wrap"><div class="section-head"><span class="eyebrow">Produk serupa</span><h2>Lihat juga</h2></div><div class="grid">' + rel + '</div></div></section>') if rel else ''}'''
        ld = [bc_ld(out, [('produk/', 'Produk'), (f'produk/{p["slug"]}/', p['name'])])]
        page(out, f'{p["name"]} | Sey\'s Printing Sidoarjo', f'{p["name"]} dari Sey\'s Printing. Konsultasi spesifikasi dan estimasi harga via WhatsApp.', body, active='products', ld=ld,
             img=(f'assets/img/{p["img"]}.webp' if p.get('img') else None))

# ---------- Tools ----------
def build_tools():
    out = 'tools/index.html'
    cards = ''.join(f'<a class="tool" href="tools/{p}/" style="text-decoration:none;color:inherit"><span class="tool-ico" aria-hidden="true">{i+1}</span><h3>{l}</h3><span class="more">Buka →</span></a>' for i, (p, l) in enumerate(TOOLS))
    body = pagehero(out, 'Tools & Kalkulator', 'Estimasi awal untuk membantu Anda sebelum memesan. Harga final ditentukan setelah konfirmasi spesifikasi.', [('', 'Tools')]) + f'''
<section><div class="wrap"><div class="tool-grid">{cards}</div>
<div class="notice" style="margin-top:28px">Tarif pada kalkulator ditampilkan hanya setelah harga resmi Sey's Printing dikonfigurasi. Sebelum itu, kalkulator menampilkan "Hubungi kami".</div></div></section>'''
    page(out, 'Tools & Kalkulator Cetak | Sey\'s Printing', 'Tools Sey\'s Printing: kalkulator nota NCR, kalkulator produk cetak, preview desain, dan permintaan penawaran B2B.', body, active='tools', ld=[bc_ld(out, [('tools/', 'Tools')])])

    # Nota NCR
    out = 'tools/kalkulator-nota-ncr/index.html'
    body = pagehero(out, 'Kalkulator Nota NCR', 'Pilih rangkap, finishing, ukuran, dan jumlah rim. Hasil berupa estimasi dan pesan WhatsApp siap kirim.', [('tools/', 'Tools'), ('', 'Nota NCR')]) + f'''
<section><div class="wrap"><form class="calc" data-nota-calc novalidate>
<div class="panel">
<fieldset style="border:0;padding:0;margin:0 0 22px"><legend style="font-weight:800;margin-bottom:10px">1. Jumlah rangkap</legend>
<div class="seg">{''.join(f'<input type="radio" id="r{n}" name="rangkap" value="{n}"{" checked" if n=="2" else ""}><label for="r{n}">{n} rangkap</label>' for n in ['1','2','3','4'])}</div></fieldset>
<fieldset style="border:0;padding:0;margin:0 0 22px"><legend style="font-weight:800;margin-bottom:10px">2. Finishing</legend>
<div class="seg">{''.join(f'<input type="radio" id="f-{k}" name="finishing" value="{k}"{" checked" if k=="biasa" else ""}><label for="f-{k}">{v}</label>' for k, v in [('biasa','Nota biasa'),('nomerator','Nomerator'),('perforasi','Perforasi'),('nom_perforasi','Nomerator &amp; perforasi')])}</div></fieldset>
<fieldset style="border:0;padding:0;margin:0 0 22px"><legend style="font-weight:800;margin-bottom:10px">3. Ukuran</legend>
<div class="field"><label for="uk">Ukuran nota</label><select id="uk" name="ukuran" class="select" style="width:100%">{''.join(f'<option value="{k}"{" selected" if k=="full-f4" else ""}>{v["label"]} ({v["ukuran"]}) · {v["buku_per_rim"]} buku/rim</option>' for k, v in UKURAN_NOTA.items())}</select></div></fieldset>
<fieldset style="border:0;padding:0;margin:0 0 22px"><legend style="font-weight:800;margin-bottom:10px">4. Jumlah rim &amp; tambahan</legend>
<div class="btn-row" style="align-items:center"><div class="stepper"><button type="button" data-step="-1" aria-label="Kurangi rim">−</button><input type="number" name="rim" min="1" value="1" inputmode="numeric" aria-label="Jumlah rim"><button type="button" data-step="1" aria-label="Tambah rim">+</button></div></div>
<div style="display:grid;gap:8px;margin-top:14px"><label class="check"><input type="checkbox" name="plat"> Plat baru</label><label class="check"><input type="checkbox" name="warna"> Tambahan warna</label></div></fieldset>
</div>
<aside class="summary" aria-live="polite"><span class="eyebrow" style="color:var(--gold)">Ringkasan</span><h3>Estimasi pesanan</h3>
<dl><dt>Rangkap</dt><dd data-out="rangkap">-</dd><dt>Finishing</dt><dd data-out="finishing">-</dd><dt>Ukuran</dt><dd data-out="ukuran">-</dd><dt>Jumlah</dt><dd data-out="rim">-</dd><dt>Perkiraan buku</dt><dd data-out="buku">-</dd></dl>
<div class="total" data-out="total">Hubungi kami</div><p class="hint" data-out="info">Estimasi harga akan tampil setelah tarif resmi diisi.</p><p class="hint" data-out="diskon"></p>
<a class="btn btn-wa btn-block" data-wa-btn href="https://wa.me/{WA}" style="margin-top:16px">{ICON_WA}Kirim ringkasan via WhatsApp</a>
<p class="note-hub">Pesan WhatsApp dibuka hanya setelah Anda menekan tombol. Anda bisa mengubahnya sebelum dikirim.</p></aside>
</form></div></section>'''
    page(out, 'Kalkulator Nota NCR | Sey\'s Printing', 'Kalkulator nota NCR Sey\'s Printing: pilih rangkap, finishing, ukuran, dan jumlah rim untuk estimasi awal dan pesan WhatsApp.', body, active='tools', calc=True, ld=[bc_ld(out, [('tools/', 'Tools'), ('tools/kalkulator-nota-ncr/', 'Kalkulator Nota NCR')])])

    # Kalkulator produk
    out = 'tools/kalkulator-produk/index.html'
    body = pagehero(out, 'Kalkulator Produk Cetak', 'Pilih jenis produk. Hanya kolom yang relevan yang ditampilkan.', [('tools/', 'Tools'), ('', 'Kalkulator Produk')]) + f'''
<section><div class="wrap"><form class="calc" data-custom-calc novalidate>
<div class="panel">
<div class="field"><label for="jenis">Jenis produk</label><select id="jenis" name="jenis" class="select" style="width:100%"></select></div>
<div data-dim="pl" style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:18px">
<div class="field"><label for="p">Panjang (cm)</label><input id="p" name="panjang" type="number" min="0" step="0.1" inputmode="decimal"></div>
<div class="field"><label for="l">Lebar (cm)</label><input id="l" name="lebar" type="number" min="0" step="0.1" inputmode="decimal"></div></div>
<div data-dim="preset" class="field" style="margin-top:18px" hidden><label for="uk2">Ukuran</label><input id="uk2" name="ukuran" placeholder="Pilih ukuran" autocomplete="off"></div>
<div class="form-grid" style="margin-top:18px">
<div class="field"><label for="jml">Jumlah cetak (pcs)</label><input id="jml" name="jumlah" type="number" min="1" value="100" inputmode="numeric"></div>
<div class="field"><label for="sisi">Sisi cetak</label><select id="sisi" name="sisi" class="select" style="width:100%"><option>1 sisi</option><option selected>2 sisi</option></select></div>
<div class="field"><label for="warna">Warna cetak</label><select id="warna" name="warna" class="select" style="width:100%"><option>Full color</option><option>Satu warna</option><option>Hitam putih</option></select></div>
<div class="field"><label for="bahan">Bahan</label><input id="bahan" name="bahan" placeholder="Tanyakan ketersediaan"></div>
<div class="field"><label for="gr">Gramasi</label><input id="gr" name="gramasi" placeholder="Contoh: sesuai konsultasi"></div></div>
<fieldset style="border:0;padding:0;margin:18px 0 0"><legend style="font-weight:800;margin-bottom:10px">Finishing</legend>
<div style="display:grid;gap:8px"><label class="check"><input type="checkbox" name="finishing" value="laminasi"> Laminasi</label><label class="check"><input type="checkbox" name="finishing" value="lipat"> Lipat</label><label class="check"><input type="checkbox" name="finishing" value="jilid"> Jilid</label></div></fieldset>
</div>
<aside class="summary" aria-live="polite"><span class="eyebrow" style="color:var(--gold)">Ringkasan</span><h3>Estimasi awal</h3>
<dl><dt>Jumlah</dt><dd data-out="jumlah">-</dd><dt>Perkiraan luas</dt><dd data-out="luas">-</dd></dl>
<div class="total" data-out="total">Hubungi kami</div><p class="hint" data-out="info">Isi ukuran untuk menghitung luas.</p>
<a class="btn btn-wa btn-block" data-wa-btn href="https://wa.me/{WA}" style="margin-top:16px">{ICON_WA}Kirim ringkasan via WhatsApp</a>
<p class="note-hub">Hasil ini bukan harga final. Tim kami akan mengonfirmasi spesifikasi sebelum produksi.</p></aside>
</form></div></section>'''
    page(out, 'Kalkulator Produk Cetak | Sey\'s Printing', 'Kalkulator estimasi produk cetak Sey\'s Printing: banner, kartu nama, brosur, paper bag, undangan, dan lainnya.', body, active='tools', calc=True, ld=[bc_ld(out, [('tools/', 'Tools'), ('tools/kalkulator-produk/', 'Kalkulator Produk')])])

    # Preview desain
    out = 'tools/preview-desain/index.html'
    body = pagehero(out, 'Preview Desain', 'Lihat contoh tata letak kartu nama, banner, atau undangan dengan teks dan warna Anda. Ini pratinjau, bukan file cetak final.', [('tools/', 'Tools'), ('', 'Preview Desain')]) + f'''
<section><div class="wrap"><div class="calc" data-preview>
<div class="panel preview-wrap"><div class="preview-stage"><canvas width="600" height="600" aria-label="Pratinjau desain" role="img"></canvas></div>
<div class="btn-row"><button class="btn btn-ghost" type="button" data-download>Unduh gambar pratinjau (PNG)</button></div>
<p class="muted" style="font-size:13.5px;margin:0">Pratinjau tidak diunggah ke server. Gambar hanya dibuat di perangkat Anda.</p></div>
<div class="panel"><div class="field"><label for="sz">Ukuran</label><select id="sz" name="size" class="select" style="width:100%"></select></div>
<div class="field" style="margin-top:14px"><span style="font-weight:700;font-size:14px">Warna dasar</span><div class="swatches" style="margin-top:8px"></div></div>
<div class="field" style="margin-top:14px"><label for="t1">Teks utama</label><input id="t1" name="t1" value="SEY'S PRINTING" maxlength="40"></div>
<div class="field" style="margin-top:14px"><label for="t2">Teks kedua</label><input id="t2" name="t2" value="Percetakan Sidoarjo" maxlength="50"></div>
<div class="field" style="margin-top:14px"><label for="t3">Teks ketiga (kontak)</label><input id="t3" name="t3" value="0812-3137-922" maxlength="50"></div>
<div class="field" style="margin-top:14px"><label for="fl">Gambar latar (opsional, PNG/JPG/WebP)</label><input id="fl" name="file" type="file" accept="image/png,image/jpeg,image/webp"></div>
<div class="btn-row" style="margin-top:20px"><a class="btn btn-wa" data-wa-btn href="https://wa.me/{WA}">{ICON_WA}Kirim spesifikasi via WhatsApp</a></div>
<p class="note-hub" style="background:var(--soft);color:var(--muted)">Untuk produksi, kirim file desain final (PDF/PNG/CDR) yang sudah sesuai ukuran dan area bleed.</p></div>
</div></div></section>'''
    page(out, 'Preview Desain Cetak | Sey\'s Printing', 'Preview desain cetak online dari Sey\'s Printing: atur teks, warna, dan gambar, lalu unduh pratinjau atau kirim spesifikasi.', body, active='tools', calc=True, ld=[bc_ld(out, [('tools/', 'Tools'), ('tools/preview-desain/', 'Preview Desain')])])

    # Permintaan penawaran B2B
    out = 'tools/permintaan-penawaran/index.html'
    prod_opts = ''.join(f'<option>{v}</option>' for v in PRODUK_FORM)
    body = pagehero(out, 'Permintaan Penawaran B2B', 'Isi kebutuhan cetak perusahaan Anda. Ringkasan akan disusun menjadi pesan WhatsApp yang rapi.', [('tools/', 'Tools'), ('', 'Permintaan Penawaran')]) + f'''
<section><div class="wrap" style="max-width:860px"><div class="panel"><form class="form" data-form-wa="penawaran" novalidate>
<div class="form-grid">
<div class="field"><label for="pn">Nama*</label><input id="pn" name="nama" autocomplete="name" required><span class="err">Isi nama.</span></div>
<div class="field"><label for="pp">Nama perusahaan</label><input id="pp" name="perusahaan" autocomplete="organization"></div>
<div class="field"><label for="pw">Nomor WhatsApp*</label><input id="pw" name="wa" inputmode="tel" autocomplete="tel" required placeholder="08xxxxxxxxxx"><span class="err">Isi nomor WhatsApp yang aktif.</span></div>
<div class="field"><label for="pr">Jenis produk*</label><select id="pr" name="produk" class="select" style="width:100%" required><option value="">Pilih produk</option>{prod_opts}<option>Lainnya</option></select><span class="err">Pilih jenis produk.</span></div>
<div class="field"><label for="pj">Jumlah*</label><input id="pj" name="jumlah" type="number" min="1" inputmode="numeric" required><span class="err">Isi jumlah.</span></div>
<div class="field"><label for="pu">Ukuran</label><input id="pu" name="ukuran" placeholder="Contoh: A5 atau 60 x 160 cm"></div>
<div class="field"><label for="pb">Bahan</label><input id="pb" name="bahan"></div>
<div class="field"><label for="pf">Finishing</label><input id="pf" name="finishing"></div>
<div class="field"><label for="pd">Deadline</label><input id="pd" name="deadline" type="date"></div>
<div class="field full"><label for="pc">Catatan tambahan</label><textarea id="pc" name="catatan"></textarea></div></div>
<p class="muted" style="font-size:13.5px;margin:0">Harga akan dikirim setelah tim kami memeriksa spesifikasi. Anda akan menerima estimasi melalui WhatsApp.</p>
<div class="btn-row"><button class="btn btn-primary" type="submit">Siapkan ringkasan</button><a class="btn btn-wa" data-send-wa hidden href="#">{ICON_WA}Kirim via WhatsApp</a></div>
<p class="muted" data-status role="status" style="font-size:14px;margin:0"></p></form></div></div></section>'''
    page(out, 'Permintaan Penawaran Cetak B2B | Sey\'s Printing', 'Formulir permintaan penawaran cetak untuk perusahaan, instansi, dan UMKM. Ringkasan dikirim via WhatsApp.', body, active='tools', calc=True, ld=[bc_ld(out, [('tools/', 'Tools'), ('tools/permintaan-penawaran/', 'Permintaan Penawaran')])])

# ---------- Redirect halaman lama, sitemap, robots, 404 ----------
OLD_MAP = {
    'index.html': '', 'banner.html': 'produk/banner/', 'brochure.html': 'produk/brosur/', 'kartu-nama.html': 'produk/kartu-nama/',
    'leaflet.html': 'produk/leaflet/', 'x-banner.html': 'produk/x-banner/', 'megazine.html': 'produk/megazine/',
    'buku-yasin.html': 'produk/buku-yasin/', 'paper-bag-custom.html': 'produk/paper-bag-custom/', 'label-pakan-ternak.html': 'produk/label-pakan-ternak/',
    'papan-nama-acrylic.html': 'produk/papan-nama-acrylic/', 'undangan-pernikahan.html': 'produk/undangan-pernikahan/',
    'produk-unggulan.html': 'produk/?kategori=produk-unggulan', 'produk-pabrik.html': 'produk/?kategori=produk-pabrik',
    'undangan-custom.html': 'produk/?kategori=undangan-custom', 'acrylic.html': 'produk/?kategori=acrylic',
    'contactus.php.html': 'kontak/', 'testimonial.php.html': 'testimoni/', 'sendtestimonial.php.html': 'testimoni/',
    'sitemap.php.html': 'peta-situs/', 'konfirmasipembayaran.html': 'kontak/', 'shoppingcart.php.html': 'kontak/',
    'content/Tentang-Kami.html': 'tentang-kami/', 'content/Cara-Beli.html': 'cara-pemesanan/',
    'news/index.html': 'artikel/',
}
for slug, _, _ in ARTICLES: OLD_MAP[f'news/{slug}.html'] = f'artikel/{slug}/'
def build_redirects():
    for old, new in OLD_MAP.items():
        if old == 'index.html': continue
        dest = '../' * old.count('/') + new
        target = SITE['url'].rstrip('/') + '/' + new
        doc = f'''<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Dialihkan | Sey's Printing</title>
<meta name="robots" content="noindex,follow"><link rel="canonical" href="{esc(target)}">
<meta http-equiv="refresh" content="0; url={esc(dest)}"><script>location.replace({json.dumps(dest)});</script></head>
<body><p>Halaman ini pindah. <a href="{esc(dest)}">Klik di sini</a> jika tidak dialihkan otomatis.</p></body></html>'''
        p = os.path.join(ROOT, old)
        os.makedirs(os.path.dirname(p), exist_ok=True) if os.path.dirname(p) else None
        open(p, 'w', encoding='utf-8').write(doc)

def build_seo_files():
    base = SITE['url'].rstrip('/') + '/'
    urls = [base] + [base + o[:-len('index.html')] if o.endswith('index.html') else base + o for o, _, _ in PAGES]
    urls = sorted(set(urls))
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{esc(u)}</loc></url>\n' for u in urls) + '</urlset>\n'
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)
    open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n')
    d = f"""<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Halaman tidak ditemukan | Sey's Printing</title>
<meta name="robots" content="noindex"><link rel="stylesheet" href="css/style.css"></head><body>
<main class="wrap" style="min-height:70vh;display:grid;place-items:center;text-align:center;padding:48px 16px"><div>
<span class="eyebrow">404</span><h1>Halaman tidak ditemukan</h1><p class="lead">Halaman yang Anda cari tidak tersedia atau sudah dipindahkan.</p>
<div class="btn-row" style="justify-content:center;margin-top:20px"><a class="btn btn-primary" href="./">Kembali ke beranda</a><a class="btn btn-ghost" href="produk/">Lihat produk</a></div></div></main></body></html>"""
    open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(d)

def main():
    build_home(); build_static(); build_products(); build_tools()
    build_redirects(); build_seo_files()
    print('halaman dibuat:', len(PAGES))

if __name__ == '__main__':
    main()
