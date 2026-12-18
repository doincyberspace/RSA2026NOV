'use strict';
/* Listing engine for the r/rorochan_1999 static archive index.
   Fully offline: data is inlined as window.POSTS in index.html (file:// safe,
   no fetch). Search / sort / flair / media / date filters all stack.
   Two view modes: paged (25 rows per page) or infinite scroll ("waterfall").
   Re-renders on language change ('langchange' dispatched by i18n.js). */

var POSTS = window.POSTS || [];
var state = { q: '', sort: 'new', flairs: {}, mediaOnly: false,
              y: '', mo: '', d: '', page: 1, flowN: 0 };
var view = 'paged';               /* 'paged' | 'flow', persisted */
var FLAIRS = [];
var PER = 25;
var visibleCache = [];
var io = null;

function initFlairs() {
  var seen = {};
  POSTS.forEach(function (p) {
    if (p.fl && !seen[p.fl]) { seen[p.fl] = 1; FLAIRS.push(p.fl); }
  });
  FLAIRS.sort();
}

function esc(s) {
  return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function tr(key) {
  var lang = (document.documentElement.getAttribute('lang') || 'en');
  if (typeof I18N === 'undefined') { return key; }
  var dict = I18N[lang] || I18N['en'];
  return dict[key] !== undefined ? dict[key] : key;
}

function fmt(key, vars) {
  var out = tr(key);
  Object.keys(vars || {}).forEach(function (k) {
    out = out.split('{' + k + '}').join(vars[k]);
  });
  return out;
}

/* ---- date filters: year / month / day, cascaded from the data ---- */
function dateParts(p) { return [p.d.slice(0, 4), p.d.slice(5, 7), p.d.slice(8, 10)]; }

function setOptions(sel, values, keepAny) {
  if (!sel) { return; }
  var cur = sel.value;
  var any = keepAny
    ? '<option value="" data-i18n="date_any">' + tr('date_any') + '</option>'
    : '';
  sel.innerHTML = any + values.map(function (v) {
    return '<option value="' + v + '">' + v + '</option>';
  }).join('');
  sel.value = (values.indexOf(cur) >= 0) ? cur : '';
}

function initDateFilters() {
  var ySel = document.getElementById('f-year');
  var mSel = document.getElementById('f-month');
  var dSel = document.getElementById('f-day');
  if (!ySel || !mSel || !dSel) { return; }
  var years = {};
  POSTS.forEach(function (p) { years[dateParts(p)[0]] = 1; });
  setOptions(ySel, Object.keys(years).sort(), true);
  function fillMonths() {
    if (!state.y) { setOptions(mSel, [], true); mSel.value = ''; state.mo = ''; fillDays(); return; }
    var ms = {};
    POSTS.forEach(function (p) {
      var t = dateParts(p);
      if (t[0] === state.y) { ms[t[1]] = 1; }
    });
    setOptions(mSel, Object.keys(ms).sort(), true);
    fillDays();
  }
  function fillDays() {
    if (!state.y || !state.mo) { setOptions(dSel, [], true); dSel.value = ''; state.d = ''; return; }
    var ds = {};
    POSTS.forEach(function (p) {
      var t = dateParts(p);
      if (t[0] === state.y && t[1] === state.mo) { ds[t[2]] = 1; }
    });
    setOptions(dSel, Object.keys(ds).sort(), true);
  }
  ySel.addEventListener('change', function () {
    state.y = ySel.value; state.mo = ''; state.d = '';
    resetPaging(); fillMonths(); render();
  });
  mSel.addEventListener('change', function () {
    state.mo = mSel.value; state.d = '';
    resetPaging(); fillDays(); render();
  });
  dSel.addEventListener('change', function () {
    state.d = dSel.value; resetPaging(); render();
  });
  state._resetDates = function () {
    state.y = state.mo = state.d = '';
    fillMonths();
    ySel.value = ''; mSel.value = ''; dSel.value = '';
  };
}

/* ---- filtering + sorting ---- */
function computeVisible() {
  var q = state.q.trim().toLowerCase();
  var activeFlairs = Object.keys(state.flairs).filter(function (f) {
    return state.flairs[f];
  });
  var out = POSTS.filter(function (p) {
    if (state.mediaOnly && !p.media) { return false; }
    if (activeFlairs.length && activeFlairs.indexOf(p.fl) === -1) { return false; }
    if (state.y || state.mo || state.d) {
      var t = dateParts(p);
      if (state.y && t[0] !== state.y) { return false; }
      if (state.mo && t[1] !== state.mo) { return false; }
      if (state.d && t[2] !== state.d) { return false; }
    }
    if (q) {
      var hay = (p.ti + ' ' + p.au + ' ' + (p.self || '')).toLowerCase();
      if (hay.indexOf(q) === -1) { return false; }
    }
    return true;
  });
  var s = state.sort;
  out.sort(function (a, b) {
    if (s === 'old') { return a.u - b.u; }
    if (s === 'top') { return b.sc - a.sc || b.u - a.u; }
    if (s === 'bottom') { return a.sc - b.sc || b.u - a.u; }
    return b.u - a.u;            /* 'new' */
  });
  return out;
}

function scoreClass(sc) {
  return sc > 0 ? 'score-pos' : (sc < 0 ? 'score-neg' : 'score-zero');
}

function authorMarkup(name) {
  var v = String(name == null ? '' : name);
  var disp = esc(v);
  if (v === '[deleted]' || v === '[removed]' || v === '') {
    return '<b class="author">' + disp + '</b>';
  }
  return '<a class="author" href="https://www.reddit.com/user/' + disp +
    '/" target="_blank" rel="nofollow">' + disp + '</a>';
}

function rowHtml(p) {
  var sc = '<td class="score-col"><div class="score">' +
    '<div class="arrow-up">&#9650;</div>' +
    '<div class="' + scoreClass(p.sc) + '">' + p.sc + '</div>' +
    '<div class="arrow-down">&#9660;</div></div></td>';
  var selftag = p.sf ? '<span class="selftag" data-i18n="self_label">[self]</span>' : '';
  var nsfw = p.nf ? ' <span class="nsfw">NSFW</span>' : '';
  var flair = p.fl ? ' <span class="flair">' + esc(p.fl) + '</span>' : '';
  var domain = (!p.sf && p.dm) ? ' <span class="domain">(' + esc(p.dm) + ')</span>' : '';
  var del = p.dl ? ' <span class="tag tag-deleted" data-i18n="deleted_tag">removed</span>' : '';
  var titleCls = p.dl ? 'title deleted-title' : 'title';
  var meta = '<span class="meta" data-i18n-tpl="submitted_by" data-author="' + esc(p.au) + '">' +
    '<time data-abs="' + p.d + '">' + p.d + '</time>' + authorMarkup(p.au) + '</span>';
  var cc = '<a class="comments" href="' + p.lk + '" data-i18n-fmt="comments_count" data-n="' + p.cc + '">' +
    p.cc + ' comments</a>';
  var thumb;
  if (p.th) {
    thumb = '<td class="thumb"><a href="' + p.lk + '"><img src="' + esc(p.th) +
      '" alt="" loading="lazy"></a></td>';
  } else {
    thumb = '<td class="thumb"><a href="' + p.lk + '" class="thumb-ph">&#9633;</a></td>';
  }
  return '<tr class="listing-row">' + sc +
    '<td class="main-col"><div class="thing">' +
    '<div class="titleline">' + selftag +
    '<a class="' + titleCls + '" href="' + p.lk + '">' + esc(p.ti) + '</a>' +
    domain + nsfw + flair + del + '</div>' +
    '<div class="subline">' + meta + cc + '</div>' +
    '</div></td>' + thumb + '</tr>';
}

function i18nRows(scope) {
  /* apply the current language to freshly rendered rows (titles stay, but
     meta templates / counts / small labels are i18n-driven) */
  if (typeof I18N === 'undefined') { return; }
  var lang = document.documentElement.getAttribute('lang') || 'en';
  Array.prototype.forEach.call(scope.querySelectorAll('time[data-abs]'), function (t) {
    t.textContent = t.getAttribute('data-abs');
  });
  Array.prototype.forEach.call(scope.querySelectorAll('[data-i18n-fmt]'), function (el) {
    var k = el.getAttribute('data-i18n-fmt');
    var n = el.getAttribute('data-n');
    var key = (n === '1' && I18N[lang][k + '_1'] !== undefined) ? k + '_1' : k;
    if (I18N[lang][key] !== undefined) { el.textContent = I18N[lang][key].split('{n}').join(n); }
  });
  Array.prototype.forEach.call(scope.querySelectorAll('[data-i18n-tpl]'), function (el) {
    var k = el.getAttribute('data-i18n-tpl');
    if (!I18N[lang][k]) { return; }
    var time = el.querySelector('time');
    var html = I18N[lang][k];
    Array.prototype.forEach.call(el.attributes, function (attr) {
      if (attr.name.indexOf('data-') === 0 && attr.name !== 'data-i18n-tpl') {
        var key = attr.name.slice(5);
        var val = attr.value;
        if (key === 'author') {
        val = authorMarkup(val);
      }
        html = html.split('{' + key + '}').join(val);
      }
    });
    html = html.split('{date}').join(time ? time.outerHTML : '');
    el.innerHTML = html;
  });
  Array.prototype.forEach.call(scope.querySelectorAll('[data-i18n]'), function (el) {
    var k = el.getAttribute('data-i18n');
    if (I18N[lang][k] !== undefined) { el.textContent = I18N[lang][k]; }
  });
}

/* ---- page bar ---- */
function pageNumbers(cur, last) {
  /* compact window: first, last, cur +/-2, with ellipses */
  var out = [];
  function add(n) { if (out.indexOf(n) === -1) { out.push(n); } }
  add(1); add(last);
  for (var n = cur - 2; n <= cur + 2; n++) {
    if (n > 1 && n < last) { add(n); }
  }
  out.sort(function (a, b) { return a - b; });
  var html = [];
  for (var i = 0; i < out.length; i++) {
    if (i > 0 && out[i] - out[i - 1] > 1) { html.push('<span class="pg-ellipsis">&#8230;</span>'); }
    var n = out[i];
    html.push('<button type="button" class="pg' + (n === cur ? ' pg-cur' : '') +
      '" data-page="' + n + '">' + n + '</button>');
  }
  return html.join('');
}

function renderPagebar(cur, last, total) {
  var bars = [];
  var top = document.getElementById('pagebar');
  var bottom = document.getElementById('pagebar-bottom');
  if (top) { bars.push(top); }
  if (bottom) { bars.push(bottom); }
  if (!bars.length) { return; }
  var hidden = (view !== 'paged' || last <= 1);
  bars.forEach(function (bar) {
    if (hidden) {
      bar.innerHTML = '';
      bar.style.display = 'none';
      return;
    }
    bar.style.display = 'block';
    var prev = '<button type="button" class="pg-nav" data-page="' + (cur - 1) +
      '"' + (cur <= 1 ? ' disabled' : '') + '>' + tr('page_prev') + '</button>';
    var next = '<button type="button" class="pg-nav" data-page="' + (cur + 1) +
      '"' + (cur >= last ? ' disabled' : '') + '>' + tr('page_next') + '</button>';
    bar.innerHTML = prev + pageNumbers(cur, last) + next +
      '<span class="pg-info">' + fmt('page_of', { n: cur, m: last }) + '</span>';
  });
}

/* ---- rendering ---- */
function resetPaging() {
  state.page = 1;
  state.flowN = 0;
}

function tbodyEl() { return document.getElementById('listing-body'); }

function emptyRowHtml() {
  return '<tr><td colspan="3" class="empty-result">' + tr('empty_result') + '</td></tr>';
}

function renderFlairList() {
  var list = document.getElementById('flair-list');
  if (!list) { return; }
  list.innerHTML = FLAIRS.map(function (f) {
    var n = POSTS.filter(function (p) { return p.fl === f; }).length;
    return '<label class="flair-opt"><input type="checkbox" value="' + esc(f) + '"' +
      (state.flairs[f] ? ' checked' : '') + '> ' + esc(f) + ' <span class="flair-n">(' +
      n + ')</span></label>';
  }).join('');
  Array.prototype.forEach.call(list.querySelectorAll('input'), function (inp) {
    inp.addEventListener('change', function () {
      state.flairs[inp.value] = inp.checked;
      resetPaging();
      render();
    });
  });
}

function renderResultCount(n) {
  var rc = document.getElementById('result-count');
  if (rc) { rc.textContent = fmt('results_count', { n: n, m: POSTS.length }); }
}

function applyViewButtons() {
  var bp = document.getElementById('view-paged');
  var bf = document.getElementById('view-flow');
  if (bp) { bp.classList.toggle('view-btn-cur', view === 'paged'); }
  if (bf) { bf.classList.toggle('view-btn-cur', view === 'flow'); }
}

function render() {
  visibleCache = computeVisible();
  var tbody = tbodyEl();
  if (!tbody) { return; }
  renderFlairList();
  renderResultCount(visibleCache.length);
  applyViewButtons();
  var sentinel = document.getElementById('flow-sentinel');
  if (view === 'paged') {
    var last = Math.max(1, Math.ceil(visibleCache.length / PER));
    if (state.page > last) { state.page = last; }
    var start = (state.page - 1) * PER;
    var slice = visibleCache.slice(start, start + PER);
    tbody.innerHTML = slice.length ? slice.map(rowHtml).join('') : emptyRowHtml();
    renderPagebar(state.page, last, visibleCache.length);
    i18nRows(tbody);
    if (sentinel) { sentinel.style.display = 'none'; }
  } else {
    /* flow mode: render the first flowN rows (min PER), grow via sentinel */
    if (state.flowN <= 0) { state.flowN = PER; }
    var n = Math.min(state.flowN, visibleCache.length);
    tbody.innerHTML = n ? visibleCache.slice(0, n).map(rowHtml).join('') : emptyRowHtml();
    renderPagebar(1, 1, 0);    /* hidden in flow mode */
    i18nRows(tbody);
    if (sentinel) {
      sentinel.style.display = (n < visibleCache.length) ? 'block' : 'none';
    }
  }
}

function flowAppend() {
  /* append the next batch without re-rendering what is already shown */
  var tbody = tbodyEl();
  if (!tbody || view !== 'flow') { return; }
  var len = visibleCache.length;
  var from = state.flowN;
  if (from >= len) { return; }
  var to = Math.min(from + PER, len);
  var frag = document.createElement('tbody');
  for (var i = from; i < to; i++) {
    frag.insertAdjacentHTML('beforeend', rowHtml(visibleCache[i]));
  }
  /* move rows into the real tbody */
  while (frag.firstChild) { tbody.appendChild(frag.firstChild); }
  i18nRows(tbody);
  state.flowN = to;
  var sentinel = document.getElementById('flow-sentinel');
  if (sentinel) { sentinel.style.display = (to < len) ? 'block' : 'none'; }
}

function initSentinel() {
  var sentinel = document.getElementById('flow-sentinel');
  if (!sentinel || typeof IntersectionObserver === 'undefined') { return; }
  io = new IntersectionObserver(function (entries) {
    for (var i = 0; i < entries.length; i++) {
      if (entries[i].isIntersecting) { flowAppend(); }
    }
  }, { rootMargin: '600px 0px' });
  io.observe(sentinel);
}

function initViewToggle() {
  var bp = document.getElementById('view-paged');
  var bf = document.getElementById('view-flow');
  if (bp) {
    bp.addEventListener('click', function () {
      if (view === 'paged') { return; }
      view = 'paged';
      persistView();
      resetPaging();
      render();
      window.scrollTo(0, 0);
    });
  }
  if (bf) {
    bf.addEventListener('click', function () {
      if (view === 'flow') { return; }
      view = 'flow';
      persistView();
      resetPaging();
      render();
    });
  }
  var saved = null;
  try { saved = localStorage.getItem('archive_view'); } catch (e) {}
  if (saved === 'flow' || saved === 'paged') { view = saved; }
}

function persistView() {
  try { localStorage.setItem('archive_view', view); } catch (e) {}
}

function initControls() {
  var q = document.getElementById('q');
  var sort = document.getElementById('sort');
  var media = document.getElementById('media-only');
  var clear = document.getElementById('clear-filters');
  if (q) {
    q.addEventListener('input', function () { state.q = q.value; resetPaging(); render(); });
  }
  if (sort) {
    sort.addEventListener('change', function () {
      state.sort = sort.value === 'old' ? 'old' :
        sort.value === 'top' ? 'top' :
        sort.value === 'bottom' ? 'bottom' : 'new';
      resetPaging();
      render();
    });
  }
  if (media) {
    media.addEventListener('change', function () { state.mediaOnly = media.checked; resetPaging(); render(); });
  }
  if (clear) {
    clear.addEventListener('click', function () {
      var resetDates = state._resetDates;
      state = { q: '', sort: 'new', flairs: {}, mediaOnly: false,
                y: '', mo: '', d: '', page: 1, flowN: 0 };
      if (q) { q.value = ''; }
      if (sort) { sort.value = 'new'; }
      if (media) { media.checked = false; }
      if (resetDates) { resetDates(); }
      render();
    });
  }
  var pagebars = [document.getElementById('pagebar'),
                  document.getElementById('pagebar-bottom')].filter(Boolean);
  pagebars.forEach(function (pagebar) {
    pagebar.addEventListener('click', function (ev) {
      var btn = ev.target.closest ? ev.target.closest('.pg, .pg-nav') : null;
      if (!btn || btn.disabled) { return; }
      var n = parseInt(btn.getAttribute('data-page'), 10);
      if (!isNaN(n)) {
        state.page = n;
        render();
        window.scrollTo(0, 0);
      }
    });
  });
}

document.addEventListener('DOMContentLoaded', function () {
  initFlairs();
  initControls();
  initDateFilters();
  initViewToggle();
  initSentinel();
  render();
  document.addEventListener('langchange', function () {
    /* re-render so the page bar / rows switch languages; keep position */
    render();
    if (view === 'flow' && state.flowN > PER) {
      /* re-append visible batch already in DOM; flowN preserved via render */
    }
  });
});
