/* analytika: vlastné udalosti pre PostHog (bez osobných údajov) */
function track(name, props) { try { if (window.posthog && window.posthog.capture) window.posthog.capture(name, props || {}); } catch (e) {} }

/* OFF. Lab — správanie webu. Bez knižníc. */
(function () {
  'use strict';

  function store(key, val) {
    try {
      if (val === undefined) return window.localStorage.getItem(key);
      window.localStorage.setItem(key, val);
    } catch (e) { return null; }
  }

  /* oznam hore */
  var ann = document.querySelector('[data-announce]');
  if (ann) {
    if (store('offlab-oznam') === 'zavrete') ann.hidden = true;
    var close = ann.querySelector('[data-announce-close]');
    if (close) close.addEventListener('click', function () {
      ann.hidden = true;
      store('offlab-oznam', 'zavrete');
    });
  }

  /* mega menu */
  var panel = document.querySelector('[data-mega-panel]');
  var triggers = document.querySelectorAll('[data-mega]');
  var hoverTimer;
  function setLine(line) {
    document.querySelectorAll('[data-mega-line]').forEach(function (a) {
      a.classList.toggle('is-on', a.getAttribute('data-mega-line') === line);
    });
  }
  function openMega(btn) {
    if (!panel) return;
    triggers.forEach(function (t) { t.setAttribute('aria-expanded', t === btn ? 'true' : 'false'); });
    setLine(btn.getAttribute('data-mega'));
    panel.hidden = false;
  }
  function closeMega() {
    if (!panel) return;
    panel.hidden = true;
    triggers.forEach(function (t) { t.setAttribute('aria-expanded', 'false'); });
  }
  var hoverOpenedAt = 0;
  triggers.forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      var open = btn.getAttribute('aria-expanded') === 'true';
      /* ak sa menu práve otvorilo prejdením myšou, klik ho nezatvorí */
      if (open && Date.now() - hoverOpenedAt > 600) { closeMega(); return; }
      openMega(btn);
      /* klávesnica: presuň fokus do menu na zodpovedajúci rad */
      if (e && e.detail === 0) {
        var first = panel.querySelector('[data-mega-line="' + btn.getAttribute('data-mega') + '"]');
        if (first) first.focus();
      }
    });
    (btn.closest('.nav-dd') || btn).addEventListener('mouseenter', function () {
      if (window.matchMedia('(hover: hover)').matches) {
        clearTimeout(hoverTimer);
        if (btn.getAttribute('aria-expanded') !== 'true') hoverOpenedAt = Date.now();
        openMega(btn);
      }
    });
  });
  var hdr = document.querySelector('[data-header]');
  if (hdr) {
    hdr.addEventListener('mouseleave', function () {
      if (window.matchMedia('(hover: hover)').matches) hoverTimer = setTimeout(closeMega, 180);
    });
    hdr.addEventListener('mouseenter', function () { clearTimeout(hoverTimer); });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      var openBtn = document.querySelector('[data-mega][aria-expanded="true"]');
      closeMega(); closeMobile();
      if (openBtn) openBtn.focus();
    }
  });
  document.addEventListener('click', function (e) {
    if (panel && !panel.hidden && hdr && !hdr.contains(e.target)) closeMega();
  });

  /* mobilné menu */
  var mobile = document.querySelector('[data-mobile]');
  var burger = document.querySelector('[data-burger]');
  function closeMobile() {
    if (!mobile || mobile.hidden) return;
    mobile.hidden = true;
    document.body.style.overflow = '';
    if (burger) { burger.setAttribute('aria-expanded', 'false'); burger.focus(); }
  }
  if (burger && mobile) {
    burger.addEventListener('click', function () {
      mobile.hidden = false;
      document.body.style.overflow = 'hidden';
      burger.setAttribute('aria-expanded', 'true');
      var c = mobile.querySelector('[data-mobile-close]');
      if (c) c.focus();
    });
    mobile.querySelector('[data-mobile-close]').addEventListener('click', closeMobile);
    mobile.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', closeMobile); });
    mobile.addEventListener('keydown', function (e) {
      if (e.key !== 'Tab') return;
      var f = mobile.querySelectorAll('a[href], button');
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
  }

  /* jemné objavovanie sekcií */
  var rev = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    rev.forEach(function (el) { io.observe(el); });
  } else {
    rev.forEach(function (el) { el.classList.add('in'); });
  }

  /* filter produktov */
  var filter = document.querySelector('[data-filter]');
  if (filter) {
    var cards = document.querySelectorAll('[data-line]');
    var count = document.querySelector('[data-count]');
    function apply(line) {
      var n = 0;
      cards.forEach(function (c) {
        var show = line === 'all' || c.getAttribute('data-line') === line;
        c.hidden = !show;
        if (show) n++;
      });
      filter.querySelectorAll('button').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-value') === line ? 'true' : 'false');
      });
      if (count) count.textContent = n + (n === 1 ? ' produkt' : (n > 1 && n < 5 ? ' produkty' : ' produktov'));
    }
    filter.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () {
        var v = b.getAttribute('data-value');
        apply(v);
        if (history.replaceState) history.replaceState(null, '', v === 'all' ? location.pathname : '?rad=' + v);
      });
    });
    var q = new URLSearchParams(location.search).get('rad');
    if (q && filter.querySelector('[data-value="' + q + '"]')) apply(q);
  }

  /* výber modelu frostbox. */
  var models = window.OFFLAB_MODELS;
  var modelBtns = document.querySelectorAll('[data-model]');
  if (models && modelBtns.length) {
    var orderLink = document.querySelector('[data-order-link]');
    var color = 'biela';
    function setText(sel, val) {
      document.querySelectorAll(sel).forEach(function (el) { el.innerHTML = val; });
    }
    function show(id) {
      var m = models.filter(function (x) { return x.id === id; })[0] || models[0];
      modelBtns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-model') === m.id ? 'true' : 'false'); });
      setText('[data-m-name]', m.nameHtml);
      setText('[data-m-price]', m.price);
      setText('[data-m-price-note]', m.price_note);
      setText('[data-m-material]', m.material);
      setText('[data-m-dims]', m.dims);
      setText('[data-m-volume]', m.volume);
      setText('[data-m-power]', m.power);
      setText('[data-m-desc]', m.desc);
      setText('[data-m-color_text]', m.color_text);
      if (m.temp_text) setText('[data-m-temp_text]', m.temp_text);
      if (m.cool_val) setText('[data-m-cool_val]', m.cool_val);
      if (m.cool_lbl) setText('[data-m-cool_lbl]', m.cool_lbl);
      var fb = document.querySelector('[data-frostbox-buy]');
      if (fb) fb.setAttribute('data-sku', m.id);
      var cf = document.querySelector('[data-color-field]');
      if (cf) cf.hidden = !m.colors;
      var artBox = document.querySelector('[data-m-art]');
      if (artBox && m.artSvg) { artBox.innerHTML = m.artSvg; var pm = artBox.closest('.pdp-main'); if (pm) pm.classList.toggle('has-photo', !!m.photo); }
      var gal = document.querySelector('[data-m-gallery]');
      if (gal && m.galleryHtml != null) gal.innerHTML = m.galleryHtml;
      if (orderLink) orderLink.href = 'objednavka.html?produkt=frostbox&model=' + encodeURIComponent(m.name) + (m.colors ? '&farba=' + color : '');
      if (history.replaceState) history.replaceState(null, '', m.id === 'frostbox' ? location.pathname : '?model=' + m.id);
    }
    modelBtns.forEach(function (b) {
      b.addEventListener('click', function () { show(b.getAttribute('data-model')); });
    });
    document.querySelectorAll('[data-color]').forEach(function (b) {
      b.addEventListener('click', function () {
        color = b.getAttribute('data-color');
        document.querySelectorAll('[data-color]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        setText('[data-color-name]', b.textContent.trim());
        if (orderLink && /farba=/.test(orderLink.href)) orderLink.href = orderLink.href.replace(/farba=[^&]*/, 'farba=' + color);
      });
    });
    var start = new URLSearchParams(location.search).get('model');
    show(start || 'frostbox');
  }

  /* zväčšenie fotky z galérie */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-lightbox]');
    if (!a) return;
    e.preventDefault();
    var box = document.createElement('div');
    box.className = 'lightbox';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', 'Fotka');
    box.innerHTML = '<img src="' + a.getAttribute('href') + '" alt=""><button type="button" aria-label="Zavrieť">×</button>';
    function close() { box.remove(); document.removeEventListener('keydown', esc); }
    function esc(k) { if (k.key === 'Escape') close(); }
    box.addEventListener('click', close);
    document.addEventListener('keydown', esc);
    document.body.appendChild(box);
    box.querySelector('button').focus();
  });

  /* registrácia s 5 % zľavou (úvod) */
  var su = document.querySelector('[data-signup]');
  if (su) su.addEventListener('submit', function (e) {
    e.preventDefault();
    var er = su.querySelector('[data-signup-err]'), ok = su.querySelector('[data-signup-ok]'), b = su.querySelector('button[type=submit]');
    er.hidden = true;
    var email = su.email.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { er.textContent = 'Vyplň platný e-mail.'; er.hidden = false; return; }
    if (!su.consent.checked) { er.textContent = 'Zľava je za odber noviniek, zaškrtni súhlas.'; er.hidden = false; return; }
    b.disabled = true; b.textContent = 'Posielam…';
    fetch('/api/ucet/odkaz', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ email: email, consent: true, web: su.web.value }) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.error || 'Nepodarilo sa odoslať.'); }); })
      .then(function () { track('offlab_signup_requested', { consent: true, from: 'home' }); b.hidden = true; ok.textContent = 'Hotovo. Na ' + email + ' sme poslali odkaz, klikni naň do 30 minút a zľava je tvoja.'; ok.hidden = false; })
      .catch(function (x) { er.textContent = x.message; er.hidden = false; b.disabled = false; b.textContent = 'Chcem 5 % zľavu'; });
  });

  /* objednávka: predvyplnenie a odoslanie */
  var form = document.querySelector('[data-order-form]');
  if (form) {
    form.addEventListener('submit', function () { track('offlab_inquiry_sent', { product: new URLSearchParams(location.search).get('produkt') || null }); });
    var p = new URLSearchParams(location.search);
    var prod = p.get('produkt');
    if (prod) {
      var box = form.querySelector('input[name="zaujem"][value="' + prod + '"]');
      if (box) box.checked = true;
    }
    var note = form.querySelector('textarea[name="poznamka"]');
    var extra = [];
    if (p.get('model')) extra.push('Model: ' + p.get('model'));
    if (p.get('farba')) extra.push('Farba: ' + p.get('farba'));
    if (note && extra.length && !note.value) note.value = extra.join(', ') + '\n';
    var names = {'ruby-bed': 'ruby. bed', 'frostbox': 'frostbox.', 'ruby': 'ruby. panel', 'ruby-glow': 'ruby. glow', 'tempo-pro': 'tempo. pro', 'tempo-air': 'tempo. air', 'tempo-beat': 'tempo. beat', 'tempo-beat-mini': 'tempo. beat mini'};
    var hp = form.querySelector('[data-prefill-product]');
    if (hp && prod && prod !== 'firma') {
      var label = (names[prod] || prod) + (p.get('model') ? ' · ' + p.get('model') : '') + (p.get('farba') ? ' · ' + p.get('farba') : '');
      hp.value = label;
      var sh = form.querySelector('[data-prefill-show]'); if (sh) { sh.textContent = 'Dopyt na: ' + label; sh.hidden = false; }
    }
    var typSel = form.querySelector('[data-prefill-typ]');
    if (typSel && p.get('typ')) typSel.value = p.get('typ');
    window.__setTyp = function (v) { if (typSel && !typSel.value) typSel.value = v; };

    var err = form.querySelector('[data-form-error]');
    form.addEventListener('submit', function (e) {
      var email = form.querySelector('input[name="email"]');
      var phone = form.querySelector('input[name="telefon"]');
      var consent = form.querySelector('input[name="suhlas"]');
      var msg = '';
      if (!email.value && !phone.value) msg = 'Napíš nám e-mail alebo telefón, nech sa ti vieme ozvať.';
      else if (email.value && !email.checkValidity()) msg = 'Skontroluj, prosím, e-mail.';
      else if (form.querySelector('select[name="typ"]') && !form.querySelector('select[name="typ"]').value) msg = 'Vyber typ prevádzky, nech vieme, čo navrhnúť.';
      else if (consent && !consent.checked) msg = 'Potvrď, prosím, súhlas so spracovaním údajov.';
      if (msg) {
        e.preventDefault();
        if (err) { err.textContent = msg; err.hidden = false; }
        return;
      }
      /* Netlify Forms: odoslanie bez opustenia stránky, inak bežné odoslanie */
      if (window.fetch && location.protocol !== 'file:') {
        e.preventDefault();
        var fd = new FormData(form), file = form.querySelector('input[type="file"]');
        var hasFile = file && file.files && file.files.length;
        var btn = form.querySelector('button[type="submit"]');
        var btnText = btn ? btn.textContent : '';
        if (btn) { btn.disabled = true; btn.textContent = 'Odosielam…'; }
        fetch('/', hasFile ? { method: 'POST', body: fd } : { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(fd).toString() })
          .then(function (r) {
            if (!r.ok) throw new Error(r.status);
            window.location.href = form.getAttribute('action') || 'dakujeme.html';
          })
          .catch(function () {
            if (btn) { btn.disabled = false; btn.textContent = btnText; }
            if (err) { err.textContent = 'Nepodarilo sa odoslať. Skús to znova alebo zavolaj na ' + (form.getAttribute('data-phone') || 'náš telefón') + '.'; err.hidden = false; }
          });
      }
    });
  }
})();

/* ===================== OFF. Lab e-shop: košík a pokladňa ===================== */
(function () {
  var SHOP = window.OFFLAB_SHOP;
  if (!SHOP) return;
  var KEY = 'offlab_cart_v1';
  var mem = [];
  function load() {
    try { var v = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return mem; }
  }
  function save(c) {
    mem = c;
    try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) { /* súkromný režim: drž v pamäti */ }
    renderCount();
  }
  function clean(c) {
    return c.filter(function (it) { return SHOP.products[it.id] && it.qty > 0; });
  }
  function cart() { return clean(load()); }
  function sameOpts(a, b) { return JSON.stringify(a || {}) === JSON.stringify(b || {}); }
  function add(id, opts, qty) {
    var c = cart(); var found = null;
    c.forEach(function (it) { if (it.id === id && sameOpts(it.opts, opts)) found = it; });
    if (found) found.qty = Math.min(10, found.qty + (qty || 1)); else c.push({ id: id, opts: opts || {}, qty: qty || 1 });
    save(c);
  }
  function eur(cents) {
    var whole = cents % 100 === 0;
    return (cents / 100).toLocaleString('sk-SK', { minimumFractionDigits: whole ? 0 : 2, maximumFractionDigits: 2 }) + ' €';
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (ch) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]; }); }
  function optText(o) { return Object.keys(o || {}).map(function (k) { return k + ': ' + o[k]; }).join(', '); }
  function count() { return cart().reduce(function (s, it) { return s + it.qty; }, 0); }
  function subtotal(c) { return c.reduce(function (s, it) { return s + SHOP.products[it.id].price * it.qty; }, 0); }
  function needsInstall(c) { return c.some(function (it) { return SHOP.products[it.id].delivery === 'install'; }); }

  function renderCount() {
    var n = count();
    document.querySelectorAll('[data-cart-count]').forEach(function (el) { el.textContent = n; });
    document.querySelectorAll('[data-cart-link]').forEach(function (el) { el.setAttribute('aria-label', 'Košík, položiek: ' + n); });
  }
  renderCount();

  /* --- tlačidlá Do košíka --- */
  document.querySelectorAll('[data-buy]').forEach(function (box) {
    var btn = box.querySelector('[data-add]');
    var msg = box.querySelector('[data-buy-msg]');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var skuSel = box.querySelector('[data-sku]');
      var id = skuSel ? skuSel.value : box.getAttribute('data-sku');
      var p = SHOP.products[id];
      if (!p) return;
      var opts = {};
      Object.keys(p.options || {}).forEach(function (name) {
        var sel = box.querySelector('[data-opt="' + name + '"]');
        var v = sel ? sel.value : null;
        if (!v && name === 'farba') {
          var pressed = document.querySelector('[data-color][aria-pressed="true"]');
          v = pressed ? pressed.textContent.trim() : p.options[name][0];
        }
        opts[name] = v || p.options[name][0];
      });
      add(id, opts, 1);
      track('offlab_add_to_cart', { sku: id, product: p.name, price_eur: p.price / 100 });
      if (msg) msg.innerHTML = 'Pridané do košíka: ' + esc(p.name) + (optText(opts) ? ' (' + esc(optText(opts)) + ')' : '') + '. <a href="kosik.html">Zobraziť košík</a>';
    });
  });

  /* --- stránka košíka --- */
  var cartPage = document.querySelector('[data-cart-page]');
  function renderCart() {
    if (!cartPage) return;
    var c = cart();
    var list = cartPage.querySelector('[data-cart-list]');
    cartPage.querySelector('[data-cart-empty]').hidden = c.length > 0;
    cartPage.querySelector('[data-cart-sum]').hidden = c.length === 0;
    list.innerHTML = c.map(function (it, i) {
      var p = SHOP.products[it.id];
      return '<li class="cart-row"><div class="cart-name"><a href="' + esc(p.url) + '">' + esc(p.name) + '</a>' +
        (optText(it.opts) ? '<small>' + esc(optText(it.opts)) + '</small>' : '') +
        '<small>' + (p.delivery === 'install' ? 'Dovoz a inštalácia v cene' : (needsInstall(c) ? 'Privezieme spolu s ostatným tovarom' : 'Packeta alebo osobný odber')) + '</small></div>' +
        '<div class="qty" role="group" aria-label="Počet kusov ' + esc(p.name) + '">' +
        '<button type="button" data-q="-1" data-i="' + i + '" aria-label="Menej">−</button><span aria-live="polite">' + it.qty + '</span>' +
        '<button type="button" data-q="1" data-i="' + i + '" aria-label="Viac">+</button></div>' +
        '<b class="cart-price">' + eur(p.price * it.qty) + '</b>' +
        '<button type="button" class="cart-remove" data-rm="' + i + '">Odstrániť<span class="sr-only"> ' + esc(p.name) + '</span></button></li>';
    }).join('');
    cartPage.querySelector('[data-cart-subtotal]').textContent = eur(subtotal(c));
    cartPage.querySelector('[data-cart-ship-note]').textContent = needsInstall(c)
      ? 'Dovoz a inštalácia sú v cene. Môžeš si zvoliť aj osobný odber v Banskej Bystrici.'
      : 'Dopravu vyberieš v pokladni: Packeta od ' + eur(SHOP.shipping['packeta-point'].price) + ' alebo osobný odber zadarmo.';
  }
  if (cartPage) {
    cartPage.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      var c = cart();
      if (b.hasAttribute('data-q')) {
        var i = +b.getAttribute('data-i');
        c[i].qty = Math.max(1, Math.min(10, c[i].qty + (+b.getAttribute('data-q'))));
      } else if (b.hasAttribute('data-rm')) {
        c.splice(+b.getAttribute('data-rm'), 1);
      } else return;
      save(c); renderCart();
    });
    renderCart();
  }

  /* --- pokladňa --- */
  var co = document.querySelector('[data-checkout]');
  if (co) {
    var form = co.querySelector('[data-checkout-form]');
    var shipBox = co.querySelector('[data-ship-options]');
    var pk = co.querySelector('[data-packeta]');
    var pkName = co.querySelector('[data-packeta-name]');
    var errEl = co.querySelector('[data-co-error]');
    var packetaPoint = null;
    var c0 = cart();
    if (!c0.length) { location.replace('kosik.html'); return; }
    if (/zrusene=1/.test(location.search)) { var cm = document.querySelector('[data-cancel-msg]'); if (cm) cm.hidden = false; }

    /* klientska zóna v pokladni: predvyplnenie a uvítacia zľava */
    var acctBox = co.querySelector('[data-acct-box]');
    var acct = null;
    if (acctBox) fetch('/api/ucet/ja?lite=1', { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      acctBox.hidden = false;
      if (!j) { acctBox.innerHTML = '<span><b>Nový zákazník? 5 % na prvú objednávku.</b> <a href="ucet.html?registracia=1">Zaregistruj sa</a> alebo sa <a href="ucet.html?prihlasenie=1">prihlás</a>, košík ti ostane.</span>'; return; }
      acct = j;
      var map = { name: 'name', phone: 'phone', street: 'street', city: 'city', zip: 'zip', company: 'company', ico: 'ico', dic: 'dic', icdph: 'icdph' };
      Object.keys(map).forEach(function (k) { var el = form.querySelector('[name="' + k + '"]'); if (el && !el.value && j.profile[k]) el.value = j.profile[k]; });
      var em = form.querySelector('[name="email"]'); if (em && !em.value) em.value = j.email;
      if (j.profile.company) { var tg = form.querySelector('[data-company-toggle]'); if (tg && !tg.checked) tg.click(); }
      acctBox.innerHTML = j.welcome
        ? '<label class="consent" style="color:#fff"><input type="checkbox" data-welcome checked><span><b>Uvítacia zľava ' + j.welcomePct + ' % na túto objednávku.</b> Odpočíta sa na platobnej stránke. Nedá sa spojiť s darčekovým poukazom, ak ho chceš uplatniť, zľavu odškrtni.</span></label>'
        : '<span>Prihlásený ako <b>' + esc(j.email) + '</b>. Objednávku nájdeš vo <a href="ucet.html">svojom účte</a>.</span>';
    }).catch(function () {});

    var opts = needsInstall(c0) ? ['install', 'pickup'] : ['packeta-point', 'packeta-home', 'pickup'];
    if (!SHOP.packeta_api_key) opts = opts.filter(function (o) { return o !== 'packeta-point'; });
    shipBox.innerHTML = opts.map(function (k, i) {
      var s = SHOP.shipping[k];
      var note = k === 'pickup' && SHOP.pickup_address ? SHOP.pickup_address + '. ' + s.note : s.note;
      return '<label class="radio-card"><input type="radio" name="shipping" value="' + k + '"' + (i === 0 ? ' checked' : '') + '><span><b>' + esc(s.name) +
        ' <em>' + (s.price ? eur(s.price) : (k === 'install' ? 'v cene' : 'zadarmo')) + '</em></b><small>' + esc(note) + '</small></span></label>';
    }).join('');

    function shipKey() { var r = form.querySelector('input[name="shipping"]:checked'); return r ? r.value : null; }
    function summary() {
      var c = cart(); var sk = shipKey();
      var ship = sk ? SHOP.shipping[sk].price : 0;
      co.querySelector('[data-co-items]').innerHTML = c.map(function (it) {
        var p = SHOP.products[it.id];
        return '<li><span>' + it.qty + '× ' + esc(p.name) + (optText(it.opts) ? ' <small>' + esc(optText(it.opts)) + '</small>' : '') + '</span><b>' + eur(p.price * it.qty) + '</b></li>';
      }).join('');
      var total = subtotal(c) + ship;
      co.querySelector('[data-co-ship]').textContent = sk ? (ship ? eur(ship) : (sk === 'install' ? 'v cene' : 'zadarmo')) : '—';
      co.querySelector('[data-co-total]').textContent = eur(total);
      var vat = Math.round(total - total / (1 + SHOP.vat_rate / 100));
      co.querySelector('[data-co-vat]').textContent = eur(vat);
      pk.hidden = sk !== 'packeta-point';
      return total;
    }
    form.addEventListener('change', function (e) {
      if (e.target.name === 'shipping') summary();
      if (e.target.hasAttribute('data-company-toggle')) co.querySelector('[data-company]').hidden = !e.target.checked;
    });
    summary();

    var pkBtn = co.querySelector('[data-packeta-btn]');
    if (pkBtn) pkBtn.addEventListener('click', function () {
      if (!window.Packeta || !SHOP.packeta_api_key) { pkName.textContent = 'Výber výdajných miest sa nenačítal. Skús obnoviť stránku.'; return; }
      window.Packeta.Widget.pick(SHOP.packeta_api_key, function (point) {
        if (!point) return;
        packetaPoint = { id: String(point.id), name: [point.name, point.street, point.city].filter(Boolean).join(', ') };
        pkName.textContent = 'Vybrané: ' + packetaPoint.name;
      }, { country: 'sk', language: 'sk' });
    });

    function fail(text, field) {
      errEl.textContent = text; errEl.hidden = false;
      if (field) { field.setAttribute('aria-invalid', 'true'); field.focus(); } else errEl.focus && errEl.scrollIntoView({ block: 'center' });
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      errEl.hidden = true;
      form.querySelectorAll('[aria-invalid]').forEach(function (f) { f.removeAttribute('aria-invalid'); });
      var need = ['name', 'email', 'phone', 'street', 'city', 'zip'];
      for (var i = 0; i < need.length; i++) {
        var f = form.elements[need[i]];
        if (!f.value.trim() || (need[i] === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.value.trim()))) {
          var lab = f.closest('label').querySelector('.label').textContent.trim();
          return fail('Vyplň pole: ' + lab + '.', f);
        }
      }
      var sk = shipKey();
      if (!sk) return fail('Vyber spôsob doručenia.');
      if (sk === 'packeta-point' && !packetaPoint) return fail('Vyber výdajné miesto Packeta.', pkBtn);
      if (!form.elements.terms.checked) return fail('Na dokončenie objednávky potrebujeme súhlas s obchodnými podmienkami.', form.elements.terms);

      var c = cart();
      var v = function (n) { return (form.elements[n] && form.elements[n].value || '').trim(); };
      var company = co.querySelector('[data-company-toggle]').checked;
      var payload = {
        items: c.map(function (it) { return { id: it.id, qty: it.qty, opts: it.opts }; }),
        shipping: sk,
        packeta: packetaPoint,
        method: (form.querySelector('input[name="method"]:checked') || {}).value || 'card',
        welcome: !!(acct && acct.welcome && (co.querySelector('[data-welcome]') || {}).checked),
        customer: {
          name: v('name'), email: v('email'), phone: v('phone'), street: v('street'), city: v('city'), zip: v('zip'),
          company: company ? v('company') : '', ico: company ? v('ico') : '', dic: company ? v('dic') : '', icdph: company ? v('icdph') : '',
          note: v('note')
        }
      };
      var btn = form.querySelector('[data-co-submit]');
      btn.disabled = true; btn.textContent = 'Pripravujem platbu…';
      track('offlab_checkout_started', { items: c.length, value_eur: (subtotal(c) + SHOP.shipping[sk].price) / 100, shipping: sk, method: payload.method });
      fetch('/api/checkout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
        .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
        .then(function (res) {
          if (!res.ok || !res.d.url) throw new Error(res.d && res.d.error || 'Platbu sa nepodarilo pripraviť.');
          var rec = new URLSearchParams({
            'form-name': 'eshop-objednavka', objednavka: res.d.order, meno: payload.customer.name, email: payload.customer.email,
            telefon: payload.customer.phone, adresa: [payload.customer.street, payload.customer.zip, payload.customer.city].join(', '),
            firma: [payload.customer.company, payload.customer.ico, payload.customer.dic, payload.customer.icdph].filter(Boolean).join(' · '),
            polozky: c.map(function (it) { return it.qty + '× ' + SHOP.products[it.id].name + (optText(it.opts) ? ' (' + optText(it.opts) + ')' : ''); }).join('; '),
            doprava: SHOP.shipping[sk].name + (packetaPoint ? ': ' + packetaPoint.name + ' [' + packetaPoint.id + ']' : ''),
            platba: payload.method === 'transfer' ? 'prevod cez Stripe' : 'karta / Apple Pay / Google Pay',
            spolu: eur(subtotal(c) + SHOP.shipping[sk].price), poznamka: payload.customer.note
          });
          try { sessionStorage.setItem('offlab_last_order', res.d.order); } catch (e2) {}
          var go = function () { location.href = res.d.url; };
          var t = setTimeout(go, 2500);
          fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: rec.toString() })
            .catch(function () {}).then(function () { clearTimeout(t); go(); });
        })
        .catch(function (err2) {
          btn.disabled = false; btn.textContent = 'Objednať s povinnosťou platby';
          fail(err2.message + ' Ak to nepôjde, zavolaj na ' + SHOP.seller.phone + '.');
        });
    });
  }

  /* --- ďakovná stránka --- */
  var done = document.querySelector('[data-order-done]');
  if (done) {
    var o = new URLSearchParams(location.search).get('o');
    if (o && /^OL-[0-9A-Z-]+$/.test(o)) done.querySelector('[data-order-no]').textContent = o;
    track('offlab_order_completed', { order: o || null });
    save([]);
    var sid = new URLSearchParams(location.search).get('session_id');
    if (sid && /^cs_(test|live)_[A-Za-z0-9]+$/.test(sid)) {
      var tries = 0;
      (function ping() { fetch('/api/objednavka?session_id=' + encodeURIComponent(sid)).then(function (r) { if (!r.ok && ++tries < 3) setTimeout(ping, 3000); }).catch(function () { if (++tries < 3) setTimeout(ping, 3000); }); })();
    }
  }
})();

/* ===================== online odstúpenie od zmluvy (§ 20a) ===================== */
(function () {
  var box = document.querySelector('[data-withdraw]');
  if (!box) return;
  var form = box.querySelector('[data-wd-form]');
  var confirmBox = box.querySelector('[data-wd-confirm]');
  var done = box.querySelector('[data-wd-done]');
  var err = box.querySelector('[data-wd-error]');
  var sendErr = box.querySelector('[data-wd-send-error]');
  var data = null;
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function list(el, rows) { el.innerHTML = rows.map(function (r) { return '<li><span>' + esc(r[0]) + '</span><b>' + esc(r[1]) + '</b></li>'; }).join(''); }
  form.addEventListener('submit', function (e) {
    e.preventDefault(); err.hidden = true;
    var v = function (n) { return (form.elements[n].value || '').trim(); };
    data = { name: v('name'), order: v('order'), email: v('email'), items: v('items'), iban: v('iban') };
    var miss = !data.name ? 'name' : !data.order ? 'order' : !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email) ? 'email' : null;
    if (miss) { err.textContent = 'Vyplň meno, číslo objednávky a platný e-mail.'; err.hidden = false; form.elements[miss].focus(); return; }
    list(box.querySelector('[data-wd-sum]'), [['Meno a priezvisko', data.name], ['Číslo objednávky', data.order], ['E-mail', data.email], ['Tovar', data.items || 'celá objednávka']].concat(data.iban ? [['IBAN', data.iban]] : []));
    form.hidden = true; confirmBox.hidden = false; box.querySelector('[data-wd-send]').focus();
  });
  box.querySelector('[data-wd-back]').addEventListener('click', function () { confirmBox.hidden = true; form.hidden = false; });
  box.querySelector('[data-wd-send]').addEventListener('click', function () {
    var btn = this; btn.disabled = true; btn.textContent = 'Odosielam…'; sendErr.hidden = true;
    fetch('/api/odstupenie', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
      .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (res) {
        if (!res.ok) throw new Error(res.d && res.d.error || 'Odoslanie zlyhalo.');
        var rec = new URLSearchParams({ 'form-name': 'odstupenie', potvrdenie: res.d.ref, cas: res.d.when, meno: data.name, objednavka: data.order, email: data.email, iban: data.iban, tovar: data.items || 'celá objednávka' });
        fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: rec.toString() }).catch(function () {});
        list(box.querySelector('[data-wd-result]'), res.d.rows);
        box.querySelector('[data-wd-mail]').textContent = res.d.mailed
          ? 'Potvrdenie sme ti práve poslali na ' + data.email + '.'
          : 'Toto potvrdenie si ulož (napríklad snímkou obrazovky). Kópiu ti pošleme aj e-mailom na ' + data.email + '.';
        confirmBox.hidden = true; done.hidden = false; done.focus();
      })
      .catch(function (e2) {
        btn.disabled = false; btn.textContent = 'Potvrdiť odstúpenie od zmluvy';
        sendErr.textContent = e2.message + ' Skús to znova alebo napíš na daniel@offlab.sk.'; sendErr.hidden = false;
      });
  });
})();

/* hero rotator */
(function(){
  var r=document.querySelector('[data-hero-rotator]'); if(!r) return;
  var slides=r.querySelectorAll('.hero-slide'), dots=r.querySelectorAll('.hero-dots button'), i=0, t=null;
  function show(n){
    i=(n+slides.length)%slides.length;
    slides.forEach(function(s,k){var on=k===i;s.classList.toggle('is-on',on);s.setAttribute('aria-hidden',on?'false':'true');s.tabIndex=on?0:-1;});
    dots.forEach(function(d,k){var on=k===i;d.classList.toggle('is-on',on);d.setAttribute('aria-selected',on?'true':'false');});
  }
  function start(){ stop(); if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches) return; t=setInterval(function(){show(i+1);},5000); }
  function stop(){ if(t){clearInterval(t);t=null;} }
  dots.forEach(function(d,k){d.addEventListener('click',function(){show(k);start();});});
  r.addEventListener('mouseenter',stop); r.addEventListener('mouseleave',start);
  r.addEventListener('focusin',stop); r.addEventListener('focusout',start);
  document.addEventListener('visibilitychange',function(){document.hidden?stop():start();});
  /* listovanie: potiahnutie prstom (aj myšou), šípky a klávesnica */
  var x0=null,y0=null,swiped=false;
  r.addEventListener('pointerdown',function(e){ if(e.pointerType==='mouse'&&e.button!==0) return; x0=e.clientX;y0=e.clientY;swiped=false; });
  r.addEventListener('pointerup',function(e){
    if(x0===null) return; var dx=e.clientX-x0, dy=e.clientY-y0; x0=null;
    if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)*1.2){ swiped=true; show(dx<0?i+1:i-1); start(); }
  });
  r.addEventListener('pointercancel',function(){ x0=null; });
  r.addEventListener('click',function(e){ if(swiped){ e.preventDefault(); e.stopPropagation(); swiped=false; } },true);
  r.addEventListener('dragstart',function(e){ e.preventDefault(); });
  r.querySelectorAll('[data-hero-prev],[data-hero-next]').forEach(function(b){
    b.addEventListener('click',function(e){ e.preventDefault(); show(b.hasAttribute('data-hero-next')?i+1:i-1); start(); });
  });
  r.addEventListener('keydown',function(e){ if(e.key==='ArrowRight'){show(i+1);start();} else if(e.key==='ArrowLeft'){show(i-1);start();} });
  start();
})();

/* darčekové poukazy */
(function(){
  var MIN=20, MAX=5000;
  function fmt(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,' '); }
  function setCard(o){ document.querySelectorAll('[data-vc]').forEach(function(c){ setOne(c,o); }); }
  function setOne(c,o){
    if(o.amount!=null) c.querySelector('[data-vc-amount]').textContent=o.amount===''?'—':fmt(o.amount);
    if(o.recipient!=null){ var f=c.querySelector('[data-vc-for]'); c.querySelector('[data-vc-recipient]').textContent=o.recipient; f.hidden=!o.recipient; }
    if(o.message!=null){ var m=c.querySelector('[data-vc-msg]'); m.textContent=o.message?'„'+o.message+'“':''; m.hidden=!o.message; }
    if(o.code){ var k=c.querySelector('[data-vc-code]'); k.textContent=o.code; k.classList.add('is-code'); }
    if(o.until) c.querySelector('[data-vc-until]').textContent='Platí do '+o.until;
  }

  // nákup
  var f=document.querySelector('[data-voucher-form]');
  if(f){
    var chips=f.querySelectorAll('.amt'), customWrap=f.querySelector('[data-custom]'), customIn=f.querySelector('[name=custom]');
    var payAmt=f.querySelector('[data-pay-amount]'), err=f.querySelector('[data-voucher-error]'), btn=f.querySelector('[data-voucher-submit]');
    var sel=100;
    function amount(){ if(sel!=='custom') return sel; var n=parseInt(customIn.value,10); return isNaN(n)?'':n; }
    function refresh(){ var a=amount(); payAmt.textContent=a===''?'—':fmt(a); setCard({amount:a}); }
    function pick(v){
      sel=v==='custom'?'custom':parseInt(v,10);
      chips.forEach(function(c){ c.setAttribute('aria-pressed', String(c.dataset.amount===String(v))); });
      customWrap.hidden=sel!=='custom';
      if(sel==='custom') customIn.focus();
      refresh();
    }
    chips.forEach(function(c){ c.addEventListener('click',function(){ pick(c.dataset.amount); }); });
    customIn.addEventListener('input',refresh);
    f.querySelectorAll('[data-vc-input]').forEach(function(i){ i.addEventListener('input',function(){ var o={}; o[i.dataset.vcInput]=i.value.trim(); setCard(o); }); });
    var q=new URLSearchParams(location.search);
    if(q.get('zrusene')) f.querySelector('[data-voucher-cancel]').hidden=false;
    var h=parseInt(q.get('h'),10);
    if(h){ var preset=[].some.call(chips,function(c){return c.dataset.amount===String(h);}); if(preset) pick(String(h)); else { pick('custom'); customIn.value=h; refresh(); } }
    function fail(m){ err.textContent=m; err.hidden=false; err.scrollIntoView({block:'center',behavior:'smooth'}); }
    f.addEventListener('submit',function(e){
      e.preventDefault(); err.hidden=true;
      var a=amount();
      if(!a||a<MIN||a>MAX) return fail('Zadaj hodnotu od '+MIN+' do '+fmt(MAX)+' € v celých eurách.');
      var d={amount:a,name:f.name.value.trim(),email:f.email.value.trim(),phone:f.phone.value.trim(),recipient:f.recipient.value.trim(),message:f.message.value.trim(),consent:f.consent.checked};
      if(!d.name) return fail('Vyplň meno.');
      if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email)) return fail('Vyplň platný e-mail.');
      if(!d.phone) return fail('Vyplň telefón.');
      if(!d.consent) return fail('Potvrď obchodné podmienky.');
      btn.disabled=true; var t=btn.innerHTML; btn.textContent='Presmerúvam na platbu…';
      track('offlab_voucher_checkout_started', { value_eur: a });
      fetch('/api/poukaz',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(d)})
        .then(function(r){ return r.json().then(function(j){ return {ok:r.ok,j:j}; }); })
        .then(function(res){
          if(!res.ok||!res.j.url) throw new Error(res.j.error||'Platbu sa nepodarilo pripraviť.');
          var body=new URLSearchParams({'form-name':'poukaz',objednavka:res.j.order,hodnota:String(a),meno:d.name,email:d.email,telefon:d.phone,pre:d.recipient,venovanie:d.message});
          return fetch('/',{method:'POST',headers:{'content-type':'application/x-www-form-urlencoded'},body:body.toString()}).catch(function(){}).then(function(){ location.href=res.j.url; });
        })
        .catch(function(x){ btn.disabled=false; btn.innerHTML=t; fail(x.message); });
    });
  }

  // po zaplatení
  var done=document.querySelector('[data-voucher-done]');
  if(done){
    var sid=new URLSearchParams(location.search).get('session_id'), st=done.querySelector('[data-vd-state]'), tries=0;
    function show(j){
      st.textContent='Poukaz na '+fmt(j.amount)+' € je pripravený. Platí do '+j.until+'.';
      done.querySelector('[data-vd-code]').textContent=j.code;
      done.querySelector('[data-vd-code-box]').hidden=false;
      done.querySelector('[data-vd-note]').hidden=false;
      var pr=done.querySelector('[data-vd-print]'); pr.href=j.printUrl; pr.hidden=false;
      setCard({amount:j.amount,recipient:j.recipient,message:j.message,code:j.code,until:j.until});
    }
    function poll(){
      if(!sid){ st.textContent='Chýba údaj o platbe. Ak si zaplatil, kód ti príde e-mailom.'; return; }
      fetch('/api/poukaz?session_id='+encodeURIComponent(sid)).then(function(r){return r.json();}).then(function(j){
        if(j.status==='paid') return show(j);
        if(j.status==='pending' && ++tries<10){ st.textContent='Čakáme na potvrdenie platby…'; return setTimeout(poll,2000); }
        st.textContent=j.error||'Platbu sa zatiaľ nepodarilo overiť. Kód ti príde e-mailom, prípadne nám zavolaj.';
      }).catch(function(){ st.textContent='Platbu sa nepodarilo overiť. Obnov stránku alebo nám zavolaj.'; });
    }
    var cp=done.querySelector('[data-vd-copy]');
    cp.addEventListener('click',function(){ var c=done.querySelector('[data-vd-code]').textContent; (navigator.clipboard?navigator.clipboard.writeText(c):Promise.reject()).then(function(){ cp.textContent='Skopírované'; }).catch(function(){}); });
    poll();
  }

  // tlač
  var pv=document.querySelector('[data-voucher-print]');
  if(pv){
    var p=new URLSearchParams(location.search), d=p.get('d'), until='';
    if(d&&/^\d{4}-\d{2}-\d{2}$/.test(d)){ var x=d.split('-'); until=parseInt(x[2],10)+'. '+parseInt(x[1],10)+'. '+x[0]; }
    var amt=parseInt(p.get('h'),10);
    setCard({amount:isNaN(amt)?'':amt,recipient:(p.get('pre')||'').slice(0,60),message:(p.get('v')||'').slice(0,200),code:(p.get('k')||'').replace(/[^A-Z0-9]/gi,'').slice(0,20)||null,until:until||null});
    pv.querySelector('[data-print]').addEventListener('click',function(){ window.print(); });
  }
})();

/* realizácie: filter */
(function(){
  var grid=document.querySelector('[data-ref-grid]'); if(!grid) return;
  var chips=document.querySelectorAll('[data-ref-filter]');
  chips.forEach(function(c){ c.addEventListener('click',function(){
    var f=c.getAttribute('data-ref-filter');
    chips.forEach(function(x){ x.setAttribute('aria-pressed', x===c?'true':'false'); });
    grid.querySelectorAll('.ref-card').forEach(function(card){ card.hidden = !(f==='all' || card.getAttribute('data-kat')===f); });
    document.querySelectorAll('[data-ref-kat]').forEach(function(el){ el.hidden = !(f==='all' || el.getAttribute('data-ref-kat')===f); });
  }); });
})();

/* ruby.: interaktívny graf vlnových dĺžok */
(function(){
  var root = document.querySelector('[data-wl]'); if(!root) return;
  var rows = [].slice.call(root.querySelectorAll('.wl-row'));
  var cards = [].slice.call(root.querySelectorAll('.wl-cards li'));
  var modes = [].slice.call(root.querySelectorAll('.md li[data-nms]'));
  var info = root.querySelector('.wl-info');
  var hint = info ? info.innerHTML : '';
  var chart = root.querySelector('.wl-chart');
  var pinned = null, mode = null;
  function esc(t){ return String(t).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function paint(active){
    var on = active && active.length;
    chart.classList.toggle('wl-focus', !!on);
    rows.forEach(function(r){ r.classList.toggle('is-on', !!on && active.indexOf(r.getAttribute('data-nm')) > -1); });
    cards.forEach(function(c){ c.classList.toggle('is-on', !!on && active.indexOf(c.getAttribute('data-nm')) > -1); });
  }
  function show(r){
    if(!info) return;
    if(!r){
      if(mode){ var m = modes.filter(function(x){ return x.getAttribute('data-mode') === mode; })[0];
        info.innerHTML = '<div class="wl-info-mode"><b>Režim ' + esc(mode) + '</b><span>' + m.getAttribute('data-nms').split(',').map(function(n){ return n + ' nm'; }).join(' · ') + '. Ťukni na riadok pre detail vlnovej dĺžky.</span></div>'; }
      else info.innerHTML = hint;
      return;
    }
    var c = getComputedStyle(r).getPropertyValue('--c');
    info.innerHTML = '<div class="wl-info-row" style="--c:' + c + '"><b class="wl-info-nm">' + r.getAttribute('data-nm') + ' nm</b>' +
      '<div><span>Kam preniká</span>' + esc(r.getAttribute('data-where')) + '</div>' +
      '<div><span>Na čo sa používa</span>' + esc(r.getAttribute('data-use')) + '</div>' +
      '<div class="wl-info-depth"><span>Hĺbka</span><i style="width:' + r.getAttribute('data-depth') + '%"></i></div></div>';
  }
  function modeNms(){ var m = modes.filter(function(x){ return x.getAttribute('data-mode') === mode; })[0]; return m ? m.getAttribute('data-nms').split(',') : null; }
  function refresh(hover){
    var r = hover || pinned;
    if(r){ paint([r.getAttribute('data-nm')]); show(r); }
    else { paint(modeNms()); show(null); }
  }
  rows.forEach(function(r){
    r.addEventListener('mouseenter', function(){ refresh(r); });
    r.addEventListener('mouseleave', function(){ refresh(null); });
    r.addEventListener('focus', function(){ refresh(r); });
    r.addEventListener('blur', function(){ refresh(null); });
    function pin(){ pinned = (pinned === r) ? null : r; rows.forEach(function(x){ x.setAttribute('aria-pressed', x === pinned ? 'true' : 'false'); }); refresh(null); }
    r.addEventListener('click', pin);
    r.addEventListener('keydown', function(e){ if(e.key === 'Enter' || e.key === ' '){ e.preventDefault(); pin(); } });
  });
  cards.forEach(function(c){
    var r = rows.filter(function(x){ return x.getAttribute('data-nm') === c.getAttribute('data-nm'); })[0];
    c.addEventListener('mouseenter', function(){ refresh(r); });
    c.addEventListener('mouseleave', function(){ refresh(null); });
  });
  modes.forEach(function(m){
    function pick(){
      var name = m.getAttribute('data-mode');
      mode = (mode === name) ? null : name; pinned = null;
      rows.forEach(function(x){ x.setAttribute('aria-pressed', 'false'); });
      modes.forEach(function(x){ var on = x.getAttribute('data-mode') === mode; x.setAttribute('aria-pressed', on ? 'true' : 'false'); x.classList.toggle('is-sel', on); });
      refresh(null);
      if(mode && chart.getBoundingClientRect().top > window.innerHeight * .6) chart.scrollIntoView({behavior: 'smooth', block: 'center'});
    }
    m.addEventListener('click', pick);
    m.addEventListener('keydown', function(e){ if(e.key === 'Enter' || e.key === ' '){ e.preventDefault(); pick(); } });
  });
  /* animácia pri zobrazení */
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce || !('IntersectionObserver' in window)) return;
  root.classList.add('wl-anim');
  rows.forEach(function(r, i){ r.querySelectorAll('.wl-svg path').forEach(function(p){ var L = 3000; p.style.strokeDasharray = L; p.style.strokeDashoffset = L; p.style.transitionDelay = (i * .08) + 's'; }); });
  var io = new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } }); }, {threshold: .25});
  [chart].concat([].slice.call(root.querySelectorAll('.md'))).forEach(function(el){ io.observe(el); });
})();

/* frostbox.: kalkulačka mesačných nákladov */
(function(){
  var c = document.querySelector('[data-cost]'); if(!c) return;
  var h = c.querySelector('[data-in-h]'), f = c.querySelector('[data-in-f]'), pr = c.querySelector('[data-in-p]');
  var PUMP_KWH = 0.12 * 24 * 30, FILTER = 15.9;
  function eur(v){ return Math.round(v).toLocaleString('sk-SK') + ' €'; }
  function num(v){ return String(v).replace('.', ','); }
  function calc(){
    var hours = parseFloat(h.value) || 0, filters = parseInt(f.value, 10) || 0;
    var price = parseFloat(String(pr.value).replace(',', '.')); if(!(price > 0)) price = 0.2;
    var pump = PUMP_KWH * price, cool = hours * 30 * 1 * price, filt = filters * FILTER;
    c.querySelector('[data-out-h]').textContent = num(hours) + ' h';
    c.querySelector('[data-out-f]').textContent = filters + '× mesačne';
    c.querySelector('[data-cost-h]').textContent = num(hours);
    c.querySelector('[data-cost-f]').textContent = filters;
    c.querySelector('[data-cost-pump]').textContent = eur(pump);
    c.querySelector('[data-cost-cool]').textContent = eur(cool);
    c.querySelector('[data-cost-filt]').textContent = eur(filt);
    c.querySelector('[data-cost-total]').textContent = eur(pump + cool + filt);
    c.querySelector('[data-cost-first]').textContent = 'Kým minieš 12 filtrov z balenia (' + (filters === 1 ? '12' : '6') + ' mesiacov), len ' + eur(pump + cool) + ' mesačne za elektrinu.';
  }
  [h, f, pr].forEach(function(el){ el.addEventListener('input', calc); });
  calc();
})();

/* ruby. bed: kalkulačka návratnosti */
(function(){
  var c = document.querySelector('[data-roi]'); if(!c) return;
  var BED = parseFloat(c.getAttribute('data-roi-price')) || 14990, PREP = 5;
  function q(s){ return c.querySelector('[data-roi-' + s + ']'); }
  var iLen = q('in-len'), iPrice = q('in-price'), iN = q('in-n'), iD = q('in-d');
  function fmt(v){ return Math.round(v).toLocaleString('sk-SK').replace(/\s/g, ' '); }
  function dec(v){ return (Math.round(v * 10) / 10).toLocaleString('sk-SK', {maximumFractionDigits: 1}); }
  function months(v){ var r = Math.round(v * 10) / 10; if(r % 1) return 'mesiaca'; if(r === 1) return 'mesiac'; return r < 5 ? 'mesiace' : 'mesiacov'; }
  function dur(min){ var h = Math.floor(min / 60), m = Math.round(min % 60); return (h ? h + ' h' : '') + (h && m ? ' ' : '') + (m || !h ? m + ' min' : ''); }
  function calc(){
    var len = +iLen.value, price = +iPrice.value, n = +iN.value, d = +iD.value;
    var day = price * n, month = day * d, need = Math.ceil(BED / price), days = need / n, mo = days / d;
    q('out-len').textContent = len + ' min'; q('out-price').textContent = price + ' €';
    q('out-n').textContent = n; q('out-d').textContent = d;
    q('day').textContent = fmt(day) + ' €'; q('month').textContent = fmt(month) + ' €';
    q('n').textContent = fmt(need); q('h').textContent = dur(len * n);
    q('months').textContent = dec(mo); q('unit').textContent = months(mo);
    var dd = Math.ceil(days);
    q('first').textContent = 'Po ' + fmt(need) + ' sedeniach, to je ' + fmt(dd) + (dd === 1 ? ' deň' : dd < 5 ? ' dni' : ' dní') + ' prevádzky.';
    var busy = n * (len + PREP), w = q('warn');
    if(busy > 14 * 60){ w.hidden = false; w.textContent = 'S 5 minútami na prípravu medzi klientmi by posteľ musela bežať ' + dur(busy) + ' denne. Skontroluj, či to zvládneš v otváracích hodinách.'; }
    else w.hidden = true;
  }
  [iLen, iPrice, iN, iD].forEach(function(el){ el.addEventListener('input', calc); });
  calc();
})();

/* spodná lišta s cenou a nákupom, keď hlavné tlačidlo zmizne nad obrazovkou */
(function(){
  var blocks = [].slice.call(document.querySelectorAll('[data-sticky]')); if(!blocks.length) return;
  var shop = (window.OFFLAB_SHOP || {}).products || {};
  function eur(c){ var s = (c / 100).toFixed(2).replace('.', ','); s = s.replace(/,00$/, ''); return s.replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' €'; }
  /* zmena variantu: cena a odkaz na ponuku */
  blocks.forEach(function(b){
    var price = b.querySelector('[data-sticky-price]');
    b.querySelectorAll('select[data-sku]').forEach(function(sel){
      sel.addEventListener('change', function(){ var p = shop[sel.value]; if(p && price) price.textContent = eur(p.price) + ' s DPH'; });
    });
    var offer = b.querySelector('[data-offer-link]');
    var color = b.querySelector('select[data-opt="farba"]');
    if(offer && color) color.addEventListener('change', function(){ offer.href = offer.href.replace(/farba=[^&#]*/, 'farba=' + encodeURIComponent(color.value)); });
  });
  var bar = document.createElement('div');
  bar.className = 'sbar'; bar.hidden = true; bar.setAttribute('role', 'region'); bar.setAttribute('aria-label', 'Rýchly nákup');
  bar.innerHTML = '<div class="sbar-t"><b data-sb-name></b><span data-sb-price></span></div><div class="sbar-a" data-sb-actions></div>';
  document.body.appendChild(bar);
  var footer = document.querySelector('.site-footer'), cur = null, ticking = false;
  function trigger(b){ return b.querySelector('[data-offer-link]') || b.querySelector('[data-add]'); }
  function name(b){
    var src = b.getAttribute('data-sticky-name-from'), n = src ? (document.querySelector(src) || {}).textContent : b.getAttribute('data-sticky');
    var extra = [];
    b.querySelectorAll('[data-buy] select').forEach(function(s){ var o = s.options[s.selectedIndex]; if(!o) return; var t = o.textContent.split(' · ')[0]; if(s.hasAttribute('data-sku') && n && t.indexOf(n.trim()) === 0){ n = t; } else extra.push(t); });
    var col = b.querySelector('[data-color][aria-pressed="true"]'); var cf = b.querySelector('[data-color-field]');
    if(col && !(cf && cf.hidden)) extra.push(col.textContent.trim());
    return (n || '').trim() + (extra.length ? ' · ' + extra.join(' · ') : '');
  }
  function actions(b){
    var a = b.getAttribute('data-sticky-action') || 'cart', box = bar.querySelector('[data-sb-actions]'); box.innerHTML = '';
    if(a === 'offer'){
      var l = document.createElement('a'); l.className = 'btn btn-white'; l.textContent = 'Vyžiadať ponuku'; l.href = b.querySelector('[data-offer-link]').href; box.appendChild(l); return;
    }
    if(a === 'cart-try'){
      var t = b.querySelector('a.btn-beige'); if(t){ var tl = document.createElement('a'); tl.className = 'btn btn-outline'; tl.textContent = 'Vyskúšať'; tl.href = t.href; tl.target = '_blank'; tl.rel = 'noopener'; box.appendChild(tl); }
    }
    var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'btn btn-white'; btn.textContent = 'Do košíka';
    btn.addEventListener('click', function(){
      var add = b.querySelector('[data-add]'); if(!add) return; add.click();
      setTimeout(function(){ var m = b.querySelector('[data-buy-msg]'); if(m && m.textContent){ var p = bar.querySelector('[data-sb-price]'); var old = p.textContent; p.textContent = m.textContent; setTimeout(function(){ p.textContent = old; }, 2600); } }, 250);
    });
    box.appendChild(btn);
  }
  function update(){
    ticking = false;
    var vh = window.innerHeight, pick = null;
    if(!(footer && footer.getBoundingClientRect().top < vh)){
      blocks.forEach(function(b){
        var t = trigger(b); if(!t) return;
        var tr = t.getBoundingClientRect(), br = b.getBoundingClientRect();
        if(tr.bottom < 0 && br.bottom > vh * 0.5) pick = b;
      });
    }
    if(document.activeElement && document.activeElement.closest && document.activeElement.closest('form, select, input, textarea')) pick = null;
    if(pick){
      if(pick !== cur){ cur = pick; actions(pick); }
      bar.querySelector('[data-sb-name]').textContent = name(pick);
      var pr = pick.querySelector('[data-sticky-price]'); bar.querySelector('[data-sb-price]').textContent = pr ? pr.textContent.replace(' s DPH', '') + ' s DPH' : '';
      if(bar.hidden){ bar.hidden = false; document.body.classList.add('has-sbar'); }
    } else if(!bar.hidden){ bar.hidden = true; document.body.classList.remove('has-sbar'); cur = null; }
  }
  window.addEventListener('scroll', function(){ if(!ticking){ ticking = true; requestAnimationFrame(update); } }, {passive: true});
  window.addEventListener('resize', update);
  document.addEventListener('click', function(e){ if(e.target.closest && e.target.closest('[data-model],[data-color]')) setTimeout(function(){ cur = null; update(); }, 50); });
  update();
})();

/* staré odkazy /tempo#air a pod. vedú na detail produktu */
(function(){
  if(!/\/tempo(\.html)?$/.test(location.pathname)) return;
  var map = {'#pro': 'tempo-pro', '#air': 'tempo-air', '#beat': 'tempo-beat', '#beat-mini': 'tempo-beat-mini'};
  var t = map[location.hash]; if(t) location.replace(t + location.search);
})();

/* krátky poradca na /co-je-pre-mna */
(function(){
  var box = document.querySelector('[data-adv]'), data = window.OFFLAB_ADV; if(!box || !data) return;
  var st = {}; box.querySelectorAll('[data-q]').forEach(function(q){ var on = q.querySelector('[aria-pressed="true"]'); st[q.getAttribute('data-q')] = on ? on.getAttribute('data-v') : null; });
  function eur(v){ return v.toLocaleString('sk-SK').replace(/\s/g, ' ') + ' €'; }
  function esc(t){ return String(t).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function render(){
    var b = +st.budget || 99999;
    var list = data.filter(function(p){ return p.sit.indexOf(st.sit) > -1 && p.space.indexOf(st.space) > -1 && p.price <= b; });
    list.sort(function(a, c){ return a.sit.indexOf(st.sit) - c.sit.indexOf(st.sit) || c.price - a.price; });
    /* rôzne rady, nech nie sú tri vane */
    var out = [], seen = {};
    list.forEach(function(p){ var line = p.name.split('.')[0]; if(out.length < 3 && !seen[line]){ seen[line] = 1; out.push(p); } });
    list.forEach(function(p){ if(out.length < 3 && out.indexOf(p) < 0) out.push(p); });
    var res = box.querySelector('[data-adv-res]');
    if(!out.length){
      res.innerHTML = '<div class="adv-none"><p>Na túto kombináciu nemáme jasný tip. Napíš nám, čo potrebuješ, a poradíme ti.</p><a class="btn btn-white" href="objednavka.html#dopyt">Chcem poradiť</a></div>';
      return;
    }
    res.innerHTML = out.map(function(p){
      return '<a class="adv-card" href="' + esc(p.href) + '"><img src="' + esc(p.img) + '" alt="" width="160" height="160" loading="lazy"><span class="adv-t"><b>' + esc(p.name) + '</b><span class="adv-p">' + eur(p.price) + ' s DPH</span><span class="adv-w">' + esc(p.why) + '</span></span></a>';
    }).join('') + (st.sit === 'firma' || st.space === 'firma' ? '<a class="adv-firm" href="pre-firmy.html">Celá zóna pre firmu na kľúč →</a>' : '');
  }
  box.addEventListener('click', function(e){
    var c = e.target.closest('[data-q] [data-v]'); if(!c) return;
    var q = c.closest('[data-q]');
    q.querySelectorAll('[data-v]').forEach(function(x){ x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
    st[q.getAttribute('data-q')] = c.getAttribute('data-v');
    render();
  });
  render();
})();

/* pre firmy: výber prevádzky filtruje realizácie */
(function(){
  var box = document.querySelector('[data-fpick]'); if(!box) return;
  box.addEventListener('click', function(e){
    var c = e.target.closest('[data-f]'); if(!c) return;
    box.querySelectorAll('[data-f]').forEach(function(x){ x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
    var f = c.getAttribute('data-f');
    box.querySelectorAll('[data-fkat]').forEach(function(r){ r.hidden = f !== 'all' && r.getAttribute('data-fkat') !== f; });
    if(c.getAttribute('data-typ') && window.__setTyp) window.__setTyp(c.getAttribute('data-typ'));
  });
})();
