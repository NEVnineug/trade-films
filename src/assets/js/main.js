/* Trade Films — site interactions (vanilla JS, no dependencies) */
(function () {
  'use strict';
  document.documentElement.classList.add('js');

  var ROOT = document.documentElement.getAttribute('data-root') || '';
  var CFG = window.TF_CONFIG || {};
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var LS = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var ICON_CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"/></svg>';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function money(v, cur) {
    if (v == null || isNaN(v)) return '';
    var n = Math.round(v * 100) / 100;
    var s = n.toLocaleString('uk-UA', { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 }).replace(/ /g, ' ');
    return cur === 'UAH' ? s + ' грн' : '$' + s;
  }

  /* ---------- UTM capture ---------- */
  try {
    var qs = new URLSearchParams(location.search), utm = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid'].forEach(function (k) { if (qs.get(k)) utm[k] = qs.get(k); });
    if (Object.keys(utm).length) sessionStorage.setItem('tf_utm', JSON.stringify(utm));
  } catch (e) {}

  /* ---------- Toast ---------- */
  var toastEl, toastT;
  function toast(html, action) {
    if (!toastEl) { toastEl = document.createElement('div'); toastEl.className = 'toast'; toastEl.setAttribute('role', 'status'); document.body.appendChild(toastEl); }
    toastEl.innerHTML = ICON_CHECK + '<span>' + html + '</span>' + (action ? '<button type="button">' + action.label + '</button>' : '');
    if (action) toastEl.querySelector('button').onclick = function () { toastEl.classList.remove('is-visible'); action.fn(); };
    requestAnimationFrame(function () { toastEl.classList.add('is-visible'); });
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('is-visible'); }, 4200);
  }

  /* ---------- Header ---------- */
  var header = $('.header');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
  }
  // working hours indicator (Kyiv time): Mon-Fri 9-18, Sat 10-14
  $$('[data-hours]').forEach(function (el) {
    try {
      var p = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Kyiv', weekday: 'short', hour: 'numeric', minute: 'numeric', hour12: false }).formatToParts(new Date());
      var wd = p.find(function (x) { return x.type === 'weekday'; }).value, h = +p.find(function (x) { return x.type === 'hour'; }).value, m = +p.find(function (x) { return x.type === 'minute'; }).value;
      var t = h + m / 60, open = false;
      if (['Mon', 'Tue', 'Wed', 'Thu', 'Fri'].indexOf(wd) > -1) open = t >= 9 && t < 18;
      else if (wd === 'Sat') open = t >= 10 && t < 14;
      el.classList.toggle('is-closed', !open);
      var lbl = el.querySelector('[data-hours-label]');
      if (lbl) lbl.textContent = open ? 'Зараз працюємо' : 'Зараз зачинено — залиште заявку';
    } catch (e) {}
  });

  // mega menu
  $$('.nav__item[data-mega]').forEach(function (item) {
    var btn = item.querySelector('.nav__link'), t;
    var open = function () { clearTimeout(t); $$('.nav__item.is-open').forEach(function (o) { if (o !== item) o.classList.remove('is-open'); }); item.classList.add('is-open'); btn.setAttribute('aria-expanded', 'true'); };
    var close = function () { item.classList.remove('is-open'); btn.setAttribute('aria-expanded', 'false'); };
    item.addEventListener('mouseenter', open);
    item.addEventListener('mouseleave', function () { t = setTimeout(close, 160); });
    btn.addEventListener('click', function (e) { e.preventDefault(); item.classList.contains('is-open') ? close() : open(); });
    item.addEventListener('keydown', function (e) { if (e.key === 'Escape') { close(); btn.focus(); } });
    document.addEventListener('click', function (e) { if (!item.contains(e.target)) close(); });
  });

  /* ---------- Drawers & modals ---------- */
  var lastFocus;
  function openLayer(el) {
    var tt = document.querySelector(".toast.is-visible"); if (tt) tt.classList.remove("is-visible");
    if (!el) return;
    lastFocus = document.activeElement;
    el.classList.add('is-open'); el.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
    var f = el.querySelector('[autofocus], input:not([type=hidden]):not(.hp input), button, a[href]');
    setTimeout(function () { if (f) f.focus({ preventScroll: true }); }, 60);
  }
  function closeLayer(el) {
    if (!el) return;
    el.classList.remove('is-open'); el.setAttribute('aria-hidden', 'true');
    if (!$('.drawer.is-open, .modal.is-open, .search-panel.is-open')) document.body.style.overflow = '';
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }
  document.addEventListener('click', function (e) {
    var o = e.target.closest('[data-open]');
    if (o) {
      e.preventDefault();
      var target = document.getElementById(o.getAttribute('data-open'));
      if (o.hasAttribute('data-topic') && target) {
        var sel = target.querySelector('[name="topic"]'); if (sel) sel.value = o.getAttribute('data-topic');
        var h = target.querySelector('[data-modal-title]'); if (h && o.getAttribute('data-title')) h.textContent = o.getAttribute('data-title');
        var pr = target.querySelector('[name="product"]'); if (pr) pr.value = o.getAttribute('data-product') || '';
      }
      $$('.drawer.is-open, .modal.is-open').forEach(function (x) { if (x !== target) x.classList.remove('is-open'); });
      openLayer(target);
      if (target && target.id === 'cart') renderCart();
      return;
    }
    var c = e.target.closest('[data-close]');
    if (c) { e.preventDefault(); closeLayer(c.closest('.drawer, .modal, .search-panel')); }
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { var l = $('.modal.is-open') || $('.drawer.is-open') || $('.search-panel.is-open') || $('.lightbox.is-open'); if (l) { l.classList.contains('lightbox') ? closeLightbox() : closeLayer(l); } }
    if (e.key === '/' && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); openSearch(); }
  });

  /* ---------- Phone mask & validation ---------- */
  function formatPhone(v) {
    var d = v.replace(/\D/g, '');
    if (!d) return '';
    if (d.indexOf('380') === 0) d = d.slice(3); else if (d.indexOf('80') === 0) d = d.slice(2); else if (d[0] === '0') d = d.slice(1);
    if (v.trim()[0] === '+' && v.replace(/\D/g, '').indexOf('380') !== 0) return v; // foreign numbers left as-is
    d = d.slice(0, 9);
    var o = '+380';
    if (d.length) o += ' (' + d.slice(0, 2);
    if (d.length >= 2) o += ')';
    if (d.length > 2) o += ' ' + d.slice(2, 5);
    if (d.length > 5) o += '-' + d.slice(5, 7);
    if (d.length > 7) o += '-' + d.slice(7, 9);
    return o;
  }
  document.addEventListener('input', function (e) {
    if (e.target.matches('input[type=tel]')) {
      var v = e.target.value;
      if (/^\+(?!3)/.test(v)) return;
      e.target.value = formatPhone(v);
    }
    var f = e.target.closest('.field.is-invalid'); if (f) f.classList.remove('is-invalid');
  });
  function validPhone(v) { var d = v.replace(/\D/g, ''); return (d.indexOf('380') === 0 && d.length === 12) || (v.trim()[0] === '+' && d.length >= 10 && d.length <= 15); }
  function validate(form) {
    var ok = true;
    $$('[required]', form).forEach(function (inp) {
      var field = inp.closest('.field') || inp.parentNode, bad = false;
      if (inp.type === 'tel') bad = !validPhone(inp.value);
      else if (inp.type === 'email') bad = inp.value && !/^\S+@\S+\.\S+$/.test(inp.value);
      else if (inp.type === 'checkbox') bad = !inp.checked;
      else bad = !inp.value.trim();
      if (bad) { field.classList.add('is-invalid'); if (ok) inp.focus(); ok = false; }
    });
    return ok;
  }

  /* ---------- Lead submission ---------- */
  function leadText(p) {
    var lines = ['Заявка з сайту Trade Films: ' + (p.type || ''), 'Ім\'я: ' + (p.name || '—'), 'Телефон: ' + (p.phone || '—')];
    if (p.email) lines.push('Email: ' + p.email);
    Object.keys(p.extra || {}).forEach(function (k) { if (p.extra[k]) lines.push(k + ': ' + p.extra[k]); });
    if (p.items && p.items.length) { lines.push('Товари:'); p.items.forEach(function (i) { lines.push('— ' + i.name + ' × ' + i.qty + ' ' + i.unitLabel + (i.sum ? ' = ' + i.sum : '')); }); if (p.total) lines.push('Разом: ' + p.total); }
    if (p.message) lines.push('Коментар: ' + p.message);
    lines.push('Сторінка: ' + p.page);
    return lines.join('\n');
  }
  function sendLead(payload) {
    payload.page = location.href;
    payload.ts = new Date().toISOString();
    try { payload.utm = JSON.parse(sessionStorage.getItem('tf_utm') || 'null'); } catch (e) {}
    var url = CFG.leadEndpoint ? (/^https?:/.test(CFG.leadEndpoint) ? CFG.leadEndpoint : ROOT + CFG.leadEndpoint) : '';
    if (window.dataLayer) window.dataLayer.push({ event: 'generate_lead', lead_type: payload.type });
    if (!url) return Promise.reject(new Error('no endpoint'));
    var ctrl = 'AbortController' in window ? new AbortController() : null;
    var to = setTimeout(function () { if (ctrl) ctrl.abort(); }, 12000);
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload), signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { clearTimeout(to); if (!r.ok) throw new Error('HTTP ' + r.status); return r.json().catch(function () { return {}; }); })
      .then(function (j) { if (j && j.ok === false) throw new Error(j.error || 'fail'); return j; });
  }
  function fallbackBlock(text) {
    var d = document.createElement('div'); d.className = 'form-fallback'; d.setAttribute('role', 'alert');
    d.innerHTML = '<b>Не вдалося відправити заявку автоматично.</b> Будь ласка, напишіть або зателефонуйте нам — дані заявки вже скопійовані.' +
      '<div class="msgs"><a class="msg-btn msg-btn--tg" href="' + CFG.telegram + '" target="_blank" rel="noopener">' + svgUse('i-telegram') + 'Telegram</a>' +
      '<a class="msg-btn msg-btn--viber" href="' + CFG.viber + '">' + svgUse('i-viber') + 'Viber</a>' +
      '<a class="msg-btn msg-btn--phone" href="tel:' + CFG.phone + '">' + svgUse('i-phone') + CFG.phoneLabel + '</a></div>';
    try { var cp = navigator.clipboard && navigator.clipboard.writeText(text); if (cp && cp.catch) cp.catch(function () {}); } catch (e) {}
    return d;
  }
  function svgUse(id) { return '<svg aria-hidden="true"><use href="#' + id + '"/></svg>'; }
  function successHTML(title, text) {
    return '<div class="form-success"><div class="form-success__icon">' + ICON_CHECK + '</div><h3>' + title + '</h3><p class="muted">' + text + '</p></div>';
  }

  function collect(form) {
    var fd = new FormData(form), p = { type: form.getAttribute('data-lead') || 'Заявка', extra: {} };
    fd.forEach(function (v, k) {
      if (k === 'website') return;
      v = String(v).trim(); if (!v) return;
      if (k === 'name' || k === 'phone' || k === 'email' || k === 'message') p[k] = v;
      else { var lbl = form.querySelector('[name="' + k + '"]'); var key = (lbl && lbl.getAttribute('data-label')) || k; p.extra[key] = p.extra[key] ? p.extra[key] + ', ' + v : v; }
    });
    return p;
  }

  document.addEventListener('submit', function (e) {
    var form = e.target.closest('form[data-lead]');
    if (!form) return;
    e.preventDefault();
    if (form.querySelector('.hp input') && form.querySelector('.hp input').value) return; // bot
    if (!validate(form)) return;
    var payload = collect(form);
    if (form.hasAttribute('data-cart')) { var c = cartPayload(); payload.items = c.items; payload.total = c.total; }
    var btn = form.querySelector('[type=submit]'); if (btn) btn.classList.add('is-loading');
    var old = form.querySelector('.form-fallback'); if (old) old.remove();
    sendLead(payload).then(function () {
      var box = form.closest('[data-form-box]') || form;
      var t = form.getAttribute('data-success-title') || 'Дякуємо! Заявку отримано';
      var s = form.getAttribute('data-success-text') || 'Менеджер зв\'яжеться з вами найближчим часом. У робочий час відповідаємо протягом години.';
      box.innerHTML = successHTML(t, s);
      if (form.hasAttribute('data-cart')) { saveCart([]); }
    }).catch(function () {
      if (btn) btn.classList.remove('is-loading');
      form.appendChild(fallbackBlock(leadText(payload)));
    });
  });

  /* ---------- Cart (order request) ---------- */
  var cart = LS.get('tf_cart', []);
  function saveCart(c) { cart = c; LS.set('tf_cart', c); updateCount(); renderCart(); }
  function updateCount() {
    var n = cart.length;
    $$('[data-cart-count]').forEach(function (el) {
      el.textContent = n; el.classList.toggle('is-visible', n > 0);
      el.classList.remove('bump'); void el.offsetWidth; if (n) el.classList.add('bump');
    });
  }
  function unitLabel(u) { return u === 'm' ? 'м.п.' : u === 'roll' ? 'рул.' : 'шт.'; }
  function addToCart(item, qty) {
    qty = Math.max(1, +qty || 1);
    var key = item.slug + '|' + item.unit;
    var ex = cart.find(function (i) { return i.slug + '|' + i.unit === key; });
    if (ex) ex.qty += qty; else cart.push(Object.assign({}, item, { qty: qty }));
    saveCart(cart);
    toast('Додано до кошика', { label: 'Оформити', fn: function () { openLayer($('#cart')); renderCart(); } });
  }
  function cartPayload() {
    var total = 0, cur = 'USD', items = cart.map(function (i) {
      var sum = i.price ? i.price * i.qty : null; if (sum) { total += sum; cur = i.cur || cur; }
      return { name: i.name, url: i.url, qty: i.qty, unitLabel: unitLabel(i.unit), price: i.price ? money(i.price, i.cur) : 'за запитом', sum: sum ? money(sum, i.cur) : '' };
    });
    return { items: items, total: total ? money(total, cur) : '' };
  }
  function renderCart() {
    var body = $('#cart-items'), foot = $('#cart-foot'); if (!body) return;
    if (!cart.length) {
      body.innerHTML = '<div class="cart-empty">' + svgUse('i-cart').replace('<svg', '<svg width="64" height="64"') + '<p><b>Кошик порожній</b></p><p>Додайте товари з каталогу або залиште заявку — підберемо плівку під ваше завдання.</p><a class="btn btn--teal btn--sm" href="' + ROOT + 'katalog/">Перейти до каталогу</a></div>';
      if (foot) foot.hidden = true; return;
    }
    if (foot) foot.hidden = false;
    var total = 0, cur = 'USD', ask = false;
    body.innerHTML = cart.map(function (i, idx) {
      var sum = i.price ? i.price * i.qty : 0; if (sum) { total += sum; cur = i.cur || cur; } else ask = true;
      return '<div class="cart-item"><img src="' + esc(i.thumb) + '" alt="" width="72" height="72" loading="lazy"><div><a class="cart-item__name" href="' + esc(i.url) + '">' + esc(i.name) + '</a>' +
        '<div class="cart-item__row"><div class="qty qty--sm"><button type="button" data-q="-1" data-i="' + idx + '" aria-label="Менше">−</button><input type="number" min="1" value="' + i.qty + '" data-qi="' + idx + '" aria-label="Кількість"><button type="button" data-q="1" data-i="' + idx + '" aria-label="Більше">+</button></div>' +
        '<span class="cart-item__unit">' + unitLabel(i.unit) + (i.price ? ' × ' + money(i.price, i.cur) : '') + '</span>' +
        '<span class="cart-item__price">' + (sum ? money(sum, i.cur) : 'за запитом') + '</span></div>' +
        '<button type="button" class="cart-item__rm" data-rm="' + idx + '">Видалити</button></div></div>';
    }).join('');
    var t = $('#cart-total'); if (t) t.textContent = total ? money(total, cur) + (ask ? ' +' : '') : 'за запитом';
  }
  document.addEventListener('click', function (e) {
    var q = e.target.closest('[data-q]');
    if (q && q.closest('#cart')) { var i = +q.getAttribute('data-i'); cart[i].qty = Math.max(1, cart[i].qty + (+q.getAttribute('data-q'))); saveCart(cart); return; }
    var rm = e.target.closest('[data-rm]');
    if (rm) { cart.splice(+rm.getAttribute('data-rm'), 1); saveCart(cart); return; }
    var add = e.target.closest('[data-add]');
    if (add) {
      e.preventDefault();
      try { var item = JSON.parse(add.getAttribute('data-add')), pc = add.closest('.pcard'); if (pc) { var a = $('.pcard__title a', pc), im = $('img', pc); item.name = item.name || (a && a.textContent.trim()); item.slug = item.slug || (a && a.pathname.replace(/\/$/, '').split('/').pop()); item.url = item.url || (a && a.pathname); item.thumb = item.thumb || (im && im.src); } addToCart(item, 1); add.classList.add('is-added'); add.innerHTML = ICON_CHECK; setTimeout(function () { add.classList.remove('is-added'); add.innerHTML = svgUse('i-cart-plus'); }, 1800); } catch (err) {}
    }
    var step = e.target.closest('[data-cart-step]');
    if (step) { var s = step.getAttribute('data-cart-step'); $('#cart-step-1').hidden = s !== '1'; $('#cart-step-2').hidden = s !== '2'; $$('.cart-steps span').forEach(function (x, k) { x.classList.toggle('is-active', String(k + 1) === s); }); }
  });
  document.addEventListener('change', function (e) {
    if (e.target.matches('[data-qi]')) { var i = +e.target.getAttribute('data-qi'); cart[i].qty = Math.max(1, +e.target.value || 1); saveCart(cart); }
  });
  updateCount();

  /* ---------- Product buy box ---------- */
  var bb = $('[data-buybox]');
  if (bb) {
    var P = JSON.parse(bb.getAttribute('data-buybox'));
    var unit = P.units[0].u, qtyIn = $('[data-qty]', bb), totalEl = $('[data-total]', bb), noteEl = $('[data-unit-note]', bb);
    var curUnit = function () { return P.units.find(function (x) { return x.u === unit; }); };
    var recalc = function () {
      var u = curUnit(), q = Math.max(1, +qtyIn.value || 1);
      if (totalEl) totalEl.textContent = u.price ? money(u.price * q, P.cur) : 'за запитом';
      if (noteEl) noteEl.textContent = u.u === 'roll' && P.rollLen ? 'Рулон — ' + P.rollLen + ' м.п.' : (u.u === 'm' ? 'Відріз на метраж, від 1 м.п.' : '');
    };
    $$('[data-unit]', bb).forEach(function (b) {
      b.addEventListener('click', function () { unit = b.getAttribute('data-unit'); $$('[data-unit]', bb).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); recalc(); });
    });
    $$('[data-step]', bb).forEach(function (b) { b.addEventListener('click', function () { qtyIn.value = Math.max(1, (+qtyIn.value || 1) + (+b.getAttribute('data-step'))); recalc(); }); });
    qtyIn.addEventListener('input', recalc);
    var buy = function () { var u = curUnit(); addToCart({ slug: P.slug, name: P.name, thumb: P.thumb, url: location.pathname, unit: u.u, price: u.price, cur: P.cur }, qtyIn.value); };
    $$('[data-buy]').forEach(function (b) { b.addEventListener('click', buy); });
    recalc();
    var buybar = $('.buybar');
    if (buybar && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (en) { buybar.classList.toggle('is-visible', !en[0].isIntersecting && en[0].boundingClientRect.top < 0); }).observe($('.buybox__row', bb));
    }
  }

  /* ---------- Product gallery ---------- */
  var gal = $('[data-gallery]');
  if (gal) {
    var main = $('.gallery__main img', gal), thumbs = $$('.gallery__thumbs button', gal), count = $('.gallery__count', gal), gi = 0;
    var show = function (i) {
      if (!thumbs.length) return;
      gi = (i + thumbs.length) % thumbs.length;
      main.style.opacity = .3;
      var src = thumbs[gi].getAttribute('data-src');
      var im = new Image(); im.onload = im.onerror = function () { main.src = src; main.style.opacity = 1; }; im.src = src;
      thumbs.forEach(function (t, k) { t.classList.toggle('is-active', k === gi); });
      if (count) count.textContent = (gi + 1) + ' / ' + thumbs.length;
    };
    thumbs.forEach(function (t, k) { t.addEventListener('click', function () { show(k); }); });
    var pv = $('.prev', gal), nx = $('.next', gal);
    if (pv) pv.addEventListener('click', function () { show(gi - 1); });
    if (nx) nx.addEventListener('click', function () { show(gi + 1); });
    var sx = null;
    $('.gallery__main', gal).addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    $('.gallery__main', gal).addEventListener('touchend', function (e) { if (sx == null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40) show(gi + (dx < 0 ? 1 : -1)); sx = null; });
  }

  /* ---------- Product tabs highlight ---------- */
  var tabLinks = $$('.ptabs__nav a');
  if (tabLinks.length && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) tabLinks.forEach(function (a) { a.classList.toggle('is-active', a.getAttribute('href') === '#' + x.target.id); }); }); }, { rootMargin: '-40% 0px -55% 0px' });
    tabLinks.forEach(function (a) { var t = $(a.getAttribute('href')); if (t) io.observe(t); });
  }

  /* ---------- Horizontal scrollers ---------- */
  $$('[data-scroller]').forEach(function (s) {
    var track = $('.scroller__track', s), prev = $('[data-prev]', s.parentNode.parentNode) || $('[data-prev]', s), next = $('[data-next]', s.parentNode.parentNode) || $('[data-next]', s);
    var id = s.getAttribute('data-scroller');
    if (id) { prev = $('[data-prev="' + id + '"]'); next = $('[data-next="' + id + '"]'); }
    var upd = function () { if (!prev) return; prev.disabled = track.scrollLeft < 4; next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4; };
    var by = function (d) { var c = track.children[0]; var w = c ? c.getBoundingClientRect().width + 20 : 300; track.scrollBy({ left: d * w, behavior: 'smooth' }); };
    if (prev) prev.addEventListener('click', function () { by(-1); });
    if (next) next.addEventListener('click', function () { by(1); });
    track.addEventListener('scroll', upd, { passive: true }); window.addEventListener('resize', upd); upd();
  });

  /* ---------- Tabs (offices) ---------- */
  $$('[data-tabs]').forEach(function (wrap) {
    var tabs = $$('[role=tab]', wrap), items = $$('[data-group]', document.getElementById(wrap.getAttribute('data-tabs')));
    tabs.forEach(function (t) {
      t.addEventListener('click', function () {
        tabs.forEach(function (x) { x.setAttribute('aria-selected', String(x === t)); });
        var g = t.getAttribute('data-filter');
        items.forEach(function (it) { it.hidden = g !== 'all' && it.getAttribute('data-group') !== g; });
      });
    });
  });

  /* ---------- Reveal ---------- */
  if ('IntersectionObserver' in window) {
    var rio = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('is-in'); rio.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    $$('.reveal').forEach(function (el) { rio.observe(el); });
  } else $$('.reveal').forEach(function (el) { el.classList.add('is-in'); });

  /* ---------- Lightbox ---------- */
  var lb, lbItems = [], lbi = 0;
  function openLightbox(items, i) {
    if (!lb) {
      lb = document.createElement('div'); lb.className = 'lightbox'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Перегляд фото');
      lb.innerHTML = '<img alt=""><button class="round-btn lb-close" aria-label="Закрити">' + svgUse('i-close') + '</button><button class="round-btn lb-prev" aria-label="Попереднє">' + svgUse('i-left') + '</button><button class="round-btn lb-next" aria-label="Наступне">' + svgUse('i-right') + '</button>';
      document.body.appendChild(lb);
      lb.querySelector('.lb-close').onclick = closeLightbox;
      lb.querySelector('.lb-prev').onclick = function () { lbShow(lbi - 1); };
      lb.querySelector('.lb-next').onclick = function () { lbShow(lbi + 1); };
      lb.addEventListener('click', function (e) { if (e.target === lb) closeLightbox(); });
      document.addEventListener('keydown', function (e) { if (!lb.classList.contains('is-open')) return; if (e.key === 'ArrowLeft') lbShow(lbi - 1); if (e.key === 'ArrowRight') lbShow(lbi + 1); });
    }
    lbItems = items; lbShow(i); lb.classList.add('is-open'); document.body.style.overflow = 'hidden'; lb.querySelector('.lb-close').focus();
  }
  function lbShow(i) { lbi = (i + lbItems.length) % lbItems.length; lb.querySelector('img').src = lbItems[lbi]; }
  function closeLightbox() { if (lb) { lb.classList.remove('is-open'); document.body.style.overflow = ''; } }
  $$('[data-lightbox]').forEach(function (g) {
    var links = $$('a', g), srcs = links.map(function (a) { return a.getAttribute('href'); });
    links.forEach(function (a, k) { a.addEventListener('click', function (e) { e.preventDefault(); openLightbox(srcs, k); }); });
  });

  /* ---------- Search ---------- */
  var sp = $('#search'), sIndex = null, sInput = sp && $('input', sp), sRes = sp && $('.search-box__results', sp), sHint = sRes ? sRes.innerHTML : '', sActive = -1;
  function norm(s) { return String(s).toLowerCase().replace(/['’ʼ`]/g, '').replace(/ё/g, 'е').replace(/[^a-zа-яіїєґ0-9.%]+/gi, ' ').trim(); }
  function loadIndex() {
    if (sIndex) return Promise.resolve(sIndex);
    return fetch(ROOT + 'assets/search.json').then(function (r) { return r.json(); }).then(function (j) { sIndex = j.map(function (x) { x.n = norm(x.t + ' ' + x.b + ' ' + x.c); return x; }); return sIndex; });
  }
  function openSearch() { if (!sp) return; openLayer(sp); loadIndex(); }
  $$('[data-search-open]').forEach(function (b) { b.addEventListener('click', function (e) { e.preventDefault(); openSearch(); }); });
  if (sp) {
    sp.addEventListener('click', function (e) { if (e.target === sp) closeLayer(sp); });
    var runSearch = function () {
      var q = norm(sInput.value);
      if (q.length < 2) { sRes.innerHTML = sHint; return; }
      loadIndex().then(function (idx) {
        var toks = q.split(' ');
        var res = idx.filter(function (x) { return toks.every(function (t) { return x.n.indexOf(t) > -1; }); }).slice(0, 40);
        sActive = -1;
        if (!res.length) { sRes.innerHTML = '<div class="search-box__hint">Нічого не знайдено за запитом «' + esc(sInput.value) + '». <a href="#" data-open="lead-modal" data-topic="Підбір плівки">Запитайте менеджера</a> — підберемо аналог.</div>'; return; }
        var re = new RegExp('(' + toks.map(function (t) { return t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|') + ')', 'gi');
        sRes.innerHTML = res.map(function (x) {
          return '<a class="sr-item" href="' + ROOT + x.u + '"><img src="' + esc(x.i) + '" alt="" width="56" height="56" loading="lazy"><span><span class="sr-item__name">' + esc(x.t).replace(re, '<mark>$1</mark>') + '</span><span class="sr-item__cat">' + esc(x.c) + '</span></span><span class="sr-item__price">' + esc(x.p) + '</span></a>';
        }).join('') + '<div class="search-box__hint">Показано ' + res.length + ' результатів</div>';
      });
    };
    var st; sInput.addEventListener('input', function () { clearTimeout(st); st = setTimeout(runSearch, 120); });
    sInput.addEventListener('keydown', function (e) {
      var items = $$('.sr-item', sRes); if (!items.length) return;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sActive = (sActive + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length; items.forEach(function (x, k) { x.classList.toggle('is-active', k === sActive); }); items[sActive].scrollIntoView({ block: 'nearest' }); }
      if (e.key === 'Enter' && sActive > -1) { e.preventDefault(); location.href = items[sActive].href; }
    });
  }

  /* ---------- Catalog filters ---------- */
  var cat = $('[data-catalog]');
  if (cat) {
    var grid = $('.pgrid', cat), cards = $$('.pcard[data-f]', grid), ctaCard = $('.pcard--cta', grid);
    var PAGE = 24, shown = PAGE, state = {}, q = '', sort = 'default';
    cards.forEach(function (c, i) {
      c._i = i; c._f = {}; c._p = +c.getAttribute('data-price') || 0; c._n = c.getAttribute('data-name') || ($('.pcard__title', c) || c).textContent.trim(); c._s = norm(c._n);
      c.getAttribute('data-f').split('|').forEach(function (kv) { var p = kv.split('='); if (p[1]) (c._f[p[0]] = c._f[p[0]] || []).push(p[1]); });
    });
    var groups = $$('.fgroup[data-key]', cat);
    var params = new URLSearchParams(location.search);
    groups.forEach(function (g) {
      var k = g.getAttribute('data-key'), pv = params.getAll(g.getAttribute('data-param') || k);
      $$('input', g).forEach(function (inp) { if (pv.indexOf(inp.value) > -1) { inp.checked = true; } });
    });
    if (params.get('q')) { q = norm(params.get('q')); var qi = $('[data-cat-search]', cat); if (qi) qi.value = params.get('q'); }
    var match = function (c, skipKey) {
      for (var k in state) { if (k === skipKey || !state[k].length) continue; var vals = c._f[k] || []; if (!state[k].some(function (v) { return vals.indexOf(v) > -1; })) return false; }
      if (q && q.split(' ').some(function (t) { return c._s.indexOf(t) === -1; })) return false;
      return true;
    };
    var readState = function () { state = {}; groups.forEach(function (g) { var k = g.getAttribute('data-key'); state[k] = $$('input:checked', g).map(function (i) { return i.value; }); }); };
    var apply = function (keepShown) {
      readState();
      if (!keepShown) shown = PAGE;
      var list = cards.filter(function (c) { return match(c); });
      if (sort === 'price-asc') list.sort(function (a, b) { return (a._p || 1e9) - (b._p || 1e9); });
      else if (sort === 'price-desc') list.sort(function (a, b) { return b._p - a._p; });
      else if (sort === 'name') list.sort(function (a, b) { return a._n.localeCompare(b._n, 'uk'); });
      else list.sort(function (a, b) { return a._i - b._i; });
      cards.forEach(function (c) { c.hidden = true; });
      list.forEach(function (c, k) { grid.appendChild(c); c.hidden = k >= shown; });
      if (ctaCard) { var ref = list[Math.min(7, list.length - 1)]; if (ref && list.length > 8) grid.insertBefore(ctaCard, ref.nextSibling); else grid.appendChild(ctaCard); }
      // facet counts
      groups.forEach(function (g) {
        var k = g.getAttribute('data-key');
        $$('.fopt', g).forEach(function (lab) {
          var v = $('input', lab).value, n = 0;
          cards.forEach(function (c) { if ((c._f[k] || []).indexOf(v) > -1 && match(c, k)) n++; });
          $('small', lab).textContent = n; lab.classList.toggle('is-empty', n === 0 && !$('input', lab).checked);
        });
      });
      var cnt = $('[data-count]', cat); if (cnt) cnt.textContent = list.length;
      var cntb = $('[data-count-btn]'); if (cntb) cntb.textContent = list.length;
      var empty = $('[data-empty]', cat); if (empty) empty.hidden = list.length > 0;
      var more = $('[data-more]', cat);
      if (more) { more.hidden = list.length <= shown; var bar = $('.load-more__bar i', cat); if (bar) bar.style.width = Math.min(100, shown / list.length * 100) + '%'; var lm = $('[data-more-label]', cat); if (lm) lm.textContent = 'Показано ' + Math.min(shown, list.length) + ' з ' + list.length; }
      // active chips
      var act = $('[data-active]', cat);
      if (act) {
        var html = '';
        groups.forEach(function (g) { var k = g.getAttribute('data-key'); (state[k] || []).forEach(function (v) { html += '<button type="button" class="chip is-active" data-unset="' + esc(k) + '" data-v="' + esc(v) + '">' + esc(v) + ' ' + '<svg class="x" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M6 6l12 12M18 6 6 18"/></svg></button>'; }); });
        if (html) html += '<button type="button" class="chip" data-reset>Скинути все</button>';
        act.innerHTML = html;
      }
      // url
      try {
        var u = new URL(location.href);
        groups.forEach(function (g) { var p = g.getAttribute('data-param'); if (p) { u.searchParams.delete(p); (state[g.getAttribute('data-key')] || []).forEach(function (v) { u.searchParams.append(p, v); }); } });
        if (q) u.searchParams.set('q', $('[data-cat-search]', cat).value); else u.searchParams.delete('q');
        history.replaceState(null, '', u.pathname + (u.search ? u.search : '') + u.hash);
      } catch (e) {}
    };
    cat.addEventListener('change', function (e) { if (e.target.closest('.fgroup')) apply(); if (e.target.matches('[data-sort]')) { sort = e.target.value; apply(); } });
    var cs = $('[data-cat-search]', cat), ct;
    if (cs) cs.addEventListener('input', function () { clearTimeout(ct); ct = setTimeout(function () { q = norm(cs.value); apply(); }, 150); });
    cat.addEventListener('click', function (e) {
      var un = e.target.closest('[data-unset]');
      if (un) { var g = $('.fgroup[data-key="' + un.getAttribute('data-unset') + '"]', cat); $$('input', g).forEach(function (i) { if (i.value === un.getAttribute('data-v')) i.checked = false; }); apply(); }
      if (e.target.closest('[data-reset]')) { $$('.fgroup input', cat).forEach(function (i) { i.checked = false; }); if (cs) cs.value = ''; q = ''; apply(); }
      if (e.target.closest('[data-more]')) { shown += PAGE; apply(true); }
      var fm = e.target.closest('.fgroup__more'); if (fm) { var g2 = fm.closest('.fgroup'); $$('.fopt[hidden]', g2).forEach(function (x) { x.hidden = false; }); fm.remove(); }
    });
    // mobile filters
    var fl = $('.filters', cat), fb = $('.filters-backdrop');
    var openF = function () { fl.classList.add('is-open'); fb.classList.add('is-open'); document.body.style.overflow = 'hidden'; };
    var closeF = function () { fl.classList.remove('is-open'); fb.classList.remove('is-open'); document.body.style.overflow = ''; };
    $$('[data-filters-open]').forEach(function (b) { b.addEventListener('click', openF); });
    $$('[data-filters-close]').forEach(function (b) { b.addEventListener('click', closeF); });
    if (fb) fb.addEventListener('click', closeF);
    apply(true);
    if (params.toString()) { shown = PAGE; apply(); }
  }

  /* ---------- Patterns picker ---------- */
  $$('[data-patterns]').forEach(function (w) {
    var brand = $('[name=car_brand]', w), model = $('[name=car_model]', w), year = $('[name=car_year]', w), carEl = $('.pw__car', w), nameEl = $('.pw__car-name', w), steps = $$('.pw__steps i', w);
    var data = null;
    var fill = function (sel, opts, ph) { sel.innerHTML = '<option value="">' + ph + '</option>' + opts.map(function (o) { return '<option>' + esc(o) + '</option>'; }).join(''); };
    var upd = function () {
      var n = [brand.value, model.value, year.value].filter(Boolean);
      nameEl.textContent = n.length ? n.join(' · ').replace(/_/g, ' ') : 'Оберіть авто';
      carEl.classList.toggle('is-picked', !!model.value);
      steps.forEach(function (s, k) { s.classList.toggle('is-done', k < n.length); });
    };
    fetch(ROOT + 'assets/patterns.json').then(function (r) { return r.json(); }).then(function (j) {
      data = j; fill(brand, Object.keys(j).sort(function (a, b) { return a.localeCompare(b); }), 'Марка авто'); brand.disabled = false;
      var y = new Date().getFullYear() + 1, ys = []; for (var i = y; i >= 1995; i--) ys.push(String(i)); fill(year, ys, 'Рік випуску');
    }).catch(function () { brand.outerHTML = '<input class="input" name="car_brand" data-label="Марка авто" placeholder="Марка авто">'; });
    brand.addEventListener('change', function () { if (!data) return; var m = data[brand.value] || []; fill(model, m, 'Модель'); model.disabled = !m.length; year.disabled = true; year.value = ''; upd(); });
    model.addEventListener('change', function () { year.disabled = !model.value; upd(); });
    year.addEventListener('change', upd);
    upd();
  });

  /* ---------- Quiz ---------- */
  $$('[data-quiz]').forEach(function (form) {
    var steps = $$('.quiz__step', form), bar = $('.quiz__progress i', form), i = 0;
    var go = function (n) {
      i = Math.max(0, Math.min(steps.length - 1, n));
      steps.forEach(function (s, k) { s.classList.toggle('is-active', k === i); });
      if (bar) bar.style.width = ((i + 1) / steps.length * 100) + '%';
    };
    form.addEventListener('change', function (e) { if (e.target.type === 'radio' && i < steps.length - 1) setTimeout(function () { go(i + 1); }, 220); });
    form.addEventListener('click', function (e) {
      if (e.target.closest('[data-quiz-next]')) { e.preventDefault(); if (!$('input:checked', steps[i]) && $('input[type=radio]', steps[i])) { toast('Оберіть варіант відповіді'); return; } go(i + 1); }
      if (e.target.closest('[data-quiz-prev]')) { e.preventDefault(); go(i - 1); }
    });
    go(0);
  });

  /* ---------- Copy-to-clipboard ---------- */
  document.addEventListener('click', function (e) {
    var c = e.target.closest('[data-copy]'); if (!c) return;
    e.preventDefault(); var val = c.getAttribute('data-copy'); try { navigator.clipboard.writeText(val).then(function () { toast('Скопійовано: ' + esc(val)); }, function () {}); } catch (err) {}
  });
})();
