/* Sey's Printing — interaksi umum: menu, hero slider, katalog, reveal, tautan WhatsApp */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var WA = (document.body && document.body.getAttribute('data-wa')) || '';

  /* Menu mobile */
  var toggle = document.querySelector('.menu-toggle');
  var panel = document.getElementById('mobile-panel');
  function setMenu(open) {
    if (!toggle || !panel) return;
    toggle.setAttribute('aria-expanded', String(open));
    panel.classList.toggle('open', open);
    document.body.style.overflow = open ? 'hidden' : '';
  }
  if (toggle && panel) {
    toggle.addEventListener('click', function () { setMenu(toggle.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { setMenu(false); toggle.focus(); } });
    panel.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
  }

  /* Dropdown desktop: buka dengan klik untuk perangkat sentuh */
  document.querySelectorAll('.dropdown > button').forEach(function (b) {
    b.addEventListener('click', function () {
      var d = b.parentElement, open = d.classList.toggle('open');
      b.setAttribute('aria-expanded', String(open));
    });
  });
  document.addEventListener('click', function (e) {
    document.querySelectorAll('.dropdown.open').forEach(function (d) {
      if (!d.contains(e.target)) { d.classList.remove('open'); d.querySelector('button').setAttribute('aria-expanded', 'false'); }
    });
  });

  /* Hero slider: 3 slide, autoplay, pause, panah, indikator, swipe, keyboard */
  var hero = document.querySelector('[data-slider]');
  if (hero) {
    var slides = Array.prototype.slice.call(hero.querySelectorAll('.slide'));
    var dotsWrap = hero.querySelector('.dots');
    var prev = hero.querySelector('[data-prev]'), next = hero.querySelector('[data-next]');
    var pauseBtn = hero.querySelector('[data-pause]');
    var i = 0, timer = null, userPaused = false, hovering = false, DELAY = 5000;
    slides.forEach(function (s, idx) {
      var d = document.createElement('button');
      d.type = 'button'; d.className = 'dot';
      d.setAttribute('aria-label', 'Tampilkan slide ' + (idx + 1));
      d.addEventListener('click', function () { go(idx); restart(); });
      dotsWrap.appendChild(d);
    });
    function show(n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) {
        var on = k === i;
        s.classList.toggle('active', on);
        s.setAttribute('aria-hidden', String(!on));
        var img = s.querySelector('img'); if (img) img.loading = on || k === 0 ? 'eager' : 'lazy';
      });
      Array.prototype.forEach.call(dotsWrap.children, function (d, k) { d.setAttribute('aria-current', String(k === i)); });
    }
    function go(n) { show(n); }
    function playing() { return !(userPaused || hovering || reduce || document.hidden); }
    function tick() { if (playing()) go(i + 1); }
    function start() { stop(); if (!reduce) timer = setInterval(tick, DELAY); }
    function stop() { if (timer) clearInterval(timer); timer = null; }
    function restart() { if (!userPaused) start(); }
    prev && prev.addEventListener('click', function () { go(i - 1); restart(); });
    next && next.addEventListener('click', function () { go(i + 1); restart(); });
    if (pauseBtn) pauseBtn.addEventListener('click', function () {
      userPaused = !userPaused;
      pauseBtn.setAttribute('aria-pressed', String(userPaused));
      pauseBtn.setAttribute('aria-label', userPaused ? 'Lanjutkan slide otomatis' : 'Jeda slide otomatis');
      pauseBtn.textContent = userPaused ? '▶' : '❚❚';
      userPaused ? stop() : start();
    });
    hero.addEventListener('mouseenter', function () { hovering = true; });
    hero.addEventListener('mouseleave', function () { hovering = false; });
    hero.addEventListener('focusin', function () { hovering = true; });
    hero.addEventListener('focusout', function () { hovering = false; });
    hero.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { go(i + 1); restart(); }
      if (e.key === 'ArrowLeft') { go(i - 1); restart(); }
    });
    var sx = null, sy = null;
    hero.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
    hero.addEventListener('touchend', function (e) {
      if (sx === null) return;
      var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) { go(dx < 0 ? i + 1 : i - 1); restart(); }
      sx = sy = null;
    }, { passive: true });
    show(0);
    if (!reduce) start();
    if (reduce && pauseBtn) { pauseBtn.setAttribute('aria-pressed', 'true'); pauseBtn.textContent = '▶'; }
  }

  /* Reveal saat scroll (dimatikan untuk prefers-reduced-motion) */
  var rv = document.querySelectorAll('.reveal');
  if (rv.length && 'IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    rv.forEach(function (el) { io.observe(el); });
  } else { rv.forEach(function (el) { el.classList.add('in'); }); }

  /* Katalog: filter kategori, cari, urutkan, tampilan list/grid */
  var catalog = document.querySelector('[data-catalog]');
  if (catalog) {
    var list = catalog.querySelector('.product-list');
    var cards = Array.prototype.slice.call(list.querySelectorAll('.card'));
    var chips = Array.prototype.slice.call(catalog.querySelectorAll('[data-filter]'));
    var q = catalog.querySelector('[data-search]');
    var sort = catalog.querySelector('[data-sort]');
    var count = catalog.querySelector('[data-count]');
    var empty = catalog.querySelector('.empty-state');
    var state = { cat: 'all', q: '' };
    var params = new URLSearchParams(location.search);
    if (params.get('kategori')) state.cat = params.get('kategori');
    function apply() {
      var term = state.q.trim().toLowerCase(), shown = 0;
      cards.sort(function (a, b) {
        var m = sort ? sort.value : 'default';
        if (m === 'az') return a.dataset.name.localeCompare(b.dataset.name, 'id');
        if (m === 'za') return b.dataset.name.localeCompare(a.dataset.name, 'id');
        return Number(a.dataset.order) - Number(b.dataset.order);
      });
      cards.forEach(function (c) {
        var okCat = state.cat === 'all' || c.dataset.cat === state.cat;
        var okQ = !term || c.dataset.name.toLowerCase().indexOf(term) > -1 || (c.dataset.keywords || '').indexOf(term) > -1;
        var show = okCat && okQ;
        c.hidden = !show; if (show) shown++;
        list.appendChild(c);
      });
      if (count) count.textContent = shown + ' produk ditampilkan';
      if (empty) empty.classList.toggle('show', shown === 0);
      chips.forEach(function (ch) { ch.setAttribute('aria-pressed', String(ch.dataset.filter === state.cat)); });
    }
    chips.forEach(function (ch) { ch.addEventListener('click', function () { state.cat = ch.dataset.filter; apply(); }); });
    if (q) q.addEventListener('input', function () { state.q = q.value; apply(); });
    if (sort) sort.addEventListener('change', apply);
    catalog.querySelectorAll('[data-view]').forEach(function (b) {
      b.addEventListener('click', function () {
        list.classList.toggle('list', b.dataset.view === 'list');
        catalog.querySelectorAll('[data-view]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      });
    });
    apply();
  }

  /* Galeri detail produk: ganti foto dengan thumbnail */
  document.querySelectorAll('[data-gallery]').forEach(function (g) {
    var main = g.querySelector('.main-img');
    g.querySelectorAll('.thumbs button').forEach(function (t) {
      t.addEventListener('click', function () {
        main.src = t.dataset.src; main.alt = t.dataset.alt || main.alt;
        g.querySelectorAll('.thumbs button').forEach(function (x) { x.setAttribute('aria-pressed', String(x === t)); });
      });
    });
  });

  /* Tautan WhatsApp generik: data-wa-text dipakai sebagai pesan */
  document.querySelectorAll('[data-wa-text]').forEach(function (a) {
    var num = a.getAttribute('data-wa-num') || WA;
    a.href = 'https://wa.me/' + num + '?text=' + encodeURIComponent(a.getAttribute('data-wa-text'));
    a.target = '_blank'; a.rel = 'noopener';
  });
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();

(function(){var h=document.querySelector('.site-header');if(!h)return;function s(){h.classList.toggle('scrolled',scrollY>40)}addEventListener('scroll',s,{passive:true});s()})();

(function(){
var src=document.querySelector('img[src*="logo-seys"]');if(!src)return;var base=src.getAttribute('src').split('logo-seys')[0];
document.querySelectorAll('.split').forEach(function(s){
 var t=s.querySelector('.split-text');if(!t)return;
 var h=(t.querySelector('h2')||{}).textContent||'',m=s.querySelector('.split-media');
 var g=/perusahaan|distributor|pabrik/i.test(h)?['img3-1502346050','img2-1502346049','img1-1502346034']:/kemasan|paper bag/i.test(h)?['img7-1503994774','img2-1502346049','img3-1502346050']:null;
 if(g&&m&&location.pathname.replace(/index\.html$/,'').match(/seysprinting\/$|^\/$/)){
  s.classList.add('swiper-m');var w=document.createElement('div');w.className='swipe';w.tabIndex=0;w.setAttribute('aria-label','Contoh produk, geser ke samping');
  g.forEach(function(n){var i=new Image();i.src=base+n+'.webp';i.alt='Contoh produk cetak';i.loading='lazy';w.appendChild(i)});m.innerHTML='';m.appendChild(w);return}
 var body=[].filter.call(t.children,function(c){return /^(P|UL|OL|TABLE)$/.test(c.tagName)&&!c.classList.contains('eyebrow')});
 if(!body.length||s.children.length<2)return;
 var b=document.createElement('div');b.className='split-scroll';b.tabIndex=0;t.insertBefore(b,body[0]);body.forEach(function(c){b.appendChild(c)});s.classList.add('m50');
});
})();
