'use strict';
/* Comment-tree pagination for the r/rorochan_1999 static archive post pages.
   Top-level comment threads are shown 25 per page, or revealed progressively
   in infinite-scroll mode. Fully offline (no fetch); persists the view mode
   in localStorage like the language setting. Pages with <= 25 top-level
   threads are left untouched (the toolbar stays hidden). */

var CPER = 25;
var cmode = 'paged';          /* 'paged' | 'flow' */
var cpage = 1;
var cflowN = 0;
var ctops = [];
var cio = null;

function ctr(key) {
  var lang = (document.documentElement.getAttribute('lang') || 'en');
  if (typeof I18N === 'undefined') { return key; }
  var dict = I18N[lang] || I18N['en'];
  return dict[key] !== undefined ? dict[key] : key;
}

function cfmt(key, vars) {
  var out = ctr(key);
  Object.keys(vars || {}).forEach(function (k) {
    out = out.split('{' + k + '}').join(vars[k]);
  });
  return out;
}

function applyCView() {
  var total = ctops.length;
  var last = Math.max(1, Math.ceil(total / CPER));
  var toolbar = document.getElementById('comments-toolbar');
  if (toolbar) {
    document.getElementById('cview-paged').classList.toggle('view-btn-cur', cmode === 'paged');
    document.getElementById('cview-flow').classList.toggle('view-btn-cur', cmode === 'flow');
  }
  var sentinel = document.getElementById('comments-sentinel');
  var bars = [document.getElementById('cpagebar-top'),
              document.getElementById('cpagebar')].filter(Boolean);
  if (cmode === 'paged') {
    if (cpage > last) { cpage = last; }
    var start = (cpage - 1) * CPER;
    ctops.forEach(function (el, i) {
      el.style.display = (i >= start && i < start + CPER) ? '' : 'none';
    });
    bars.forEach(function (bar) {
      bar.style.display = (last > 1) ? 'block' : 'none';
      bar.innerHTML = commentPagebarHtml(cpage, last);
    });
    if (sentinel) { sentinel.style.display = 'none'; }
  } else {
    if (cflowN <= 0) { cflowN = CPER; }
    var n = Math.min(cflowN, total);
    ctops.forEach(function (el, i) {
      el.style.display = (i < n) ? '' : 'none';
    });
    bars.forEach(function (bar) { bar.innerHTML = ''; bar.style.display = 'none'; });
    if (sentinel) { sentinel.style.display = (n < total) ? 'block' : 'none'; }
  }
}

function commentPagebarHtml(cur, last) {
  var out = [];
  function add(n) { if (out.indexOf(n) === -1) { out.push(n); } }
  add(1); add(last);
  for (var n = cur - 2; n <= cur + 2; n++) {
    if (n > 1 && n < last) { add(n); }
  }
  out.sort(function (a, b) { return a - b; });
  var html = [];
  var prev = '<button type="button" class="pg-nav" data-cpage="' + (cur - 1) +
    '"' + (cur <= 1 ? ' disabled' : '') + '>' + ctr('page_prev') + '</button>';
  var next = '<button type="button" class="pg-nav" data-cpage="' + (cur + 1) +
    '"' + (cur >= last ? ' disabled' : '') + '>' + ctr('page_next') + '</button>';
  for (var i = 0; i < out.length; i++) {
    if (i > 0 && out[i] - out[i - 1] > 1) { html.push('<span class="pg-ellipsis">&#8230;</span>'); }
    var n2 = out[i];
    html.push('<button type="button" class="pg' + (n2 === cur ? ' pg-cur' : '') +
      '" data-cpage="' + n2 + '">' + n2 + '</button>');
  }
  return prev + html.join('') + next +
    '<span class="pg-info">' + cfmt('page_of', { n: cur, m: last }) + '</span>';
}

function cflowAppend() {
  var total = ctops.length;
  if (cflowN >= total) { return; }
  var to = Math.min(cflowN + CPER, total);
  for (var i = cflowN; i < to; i++) { ctops[i].style.display = ''; }
  cflowN = to;
  var sentinel = document.getElementById('comments-sentinel');
  if (sentinel) { sentinel.style.display = (to < total) ? 'block' : 'none'; }
}

function initCommentView() {
  var tree = document.getElementById('comments-tree');
  if (!tree) { return; }
  ctops = Array.prototype.filter.call(tree.children, function (el) {
    return el.classList && el.classList.contains('comment');
  });
  if (ctops.length <= CPER) { return; }   /* nothing to paginate */
  var toolbar = document.getElementById('comments-toolbar');
  if (toolbar) { toolbar.style.display = 'flex'; }
  var saved = null;
  try { saved = localStorage.getItem('archive_comments_view'); } catch (e) {}
  if (saved === 'flow' || saved === 'paged') { cmode = saved; }
  var bp = document.getElementById('cview-paged');
  var bf = document.getElementById('cview-flow');
  if (bp) {
    bp.addEventListener('click', function () {
      if (cmode === 'paged') { return; }
      cmode = 'paged';
      try { localStorage.setItem('archive_comments_view', cmode); } catch (e) {}
      applyCView();
      window.scrollTo(0, 0);
    });
  }
  if (bf) {
    bf.addEventListener('click', function () {
      if (cmode === 'flow') { return; }
      cmode = 'flow';
      try { localStorage.setItem('archive_comments_view', cmode); } catch (e) {}
      cflowN = CPER;
      applyCView();
    });
  }
  var bars = [document.getElementById('cpagebar-top'),
              document.getElementById('cpagebar')].filter(Boolean);
  bars.forEach(function (bar) {
    bar.addEventListener('click', function (ev) {
      var btn = ev.target.closest ? ev.target.closest('.pg, .pg-nav') : null;
      if (!btn || btn.disabled) { return; }
      var n = parseInt(btn.getAttribute('data-cpage'), 10);
      if (!isNaN(n)) {
        cpage = n;
        applyCView();
        window.scrollTo(0, 0);
      }
    });
  });
  var sentinel = document.getElementById('comments-sentinel');
  if (sentinel && typeof IntersectionObserver !== 'undefined') {
    cio = new IntersectionObserver(function (entries) {
      for (var i = 0; i < entries.length; i++) {
        if (entries[i].isIntersecting) { cflowAppend(); }
      }
    }, { rootMargin: '600px 0px' });
    cio.observe(sentinel);
  }
  applyCView();
}

document.addEventListener('DOMContentLoaded', function () {
  initCommentView();
  document.addEventListener('langchange', function () {
    if (ctops.length > CPER) { applyCView(); }
  });
});
