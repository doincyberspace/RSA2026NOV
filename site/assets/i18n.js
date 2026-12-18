'use strict';
/* i18n for the r/rorochan_1999 static archive.
   No external requests; works from file://. Supports zh-CN / en / ja.
   Language order: localStorage('archive_lang') -> navigator.language -> en.
   Dates are absolute (YYYY-MM-DD) - no relative-time rendering. */
const I18N = {
  'zh-CN': {
    content_warning: '本存档含自杀题材相关内容，请酌情浏览。',
    submitted_by: '{author} 于 {date} 发布',
    comments_count: '{n} 条评论',
    comments_count_1: '1 条评论',
    comments_view_label: '评论显示',
    comment_score: '{n} 分',
    no_comments: '暂无评论',
    media_unavailable: '媒体不可用',
    video_archived: '视频文件已归档（点击在新标签页打开）',
    video_thumb_source: '视频文件未能获取，已归档缩略图（点击在新标签页打开原链接）',
    footer_note: '共 {n} 帖 · {c} 条评论 · {d} 帖已删除',
    lang_label: '语言',
    back_index: '返回索引',
    stickied: '置顶',
    mod: '版主',
    op: '楼主',
    deleted: '[已删除]',
    self_label: '[本板]',
    deleted_tag: '已删除',
    search_placeholder: '搜索标题 / 正文 / 作者…',
    sort_label: '排序',
    sort_newest: '最新在前',
    sort_oldest: '最旧在前',
    sort_top: '顶数最多',
    sort_bottom: '顶数最少',
    flair_label: '标签筛选',
    media_label: '仅显示含媒体',
    clear_filters: '清除全部条件',
    date_label: '按日期筛选',
    year_label: '年',
    month_label: '月',
    day_label: '日',
    date_any: '全部',
    view_label: '浏览方式',
    view_paged: '分页（25/页）',
    view_flow: '瀑布流',
    page_prev: '上一页',
    page_next: '下一页',
    page_of: '第 {n} / {m} 页',
    results_count: '匹配 {n} / 共 {m} 帖',
    about_label: '关于本存档',
    subreddit_label: '板块信息',
    subreddit_title_suffix: '板块信息',
    subreddit_created_label: '建立时间',
    subreddit_rules_label: '板块规则',
    subreddit_moderators_label: '版主',
    subreddit_source_note: '以上板块说明与规则文本保留原文（英文原文 + 中文创建时间），未作翻译或改写。',
    empty_result: '没有匹配的帖子。'
  },
  en: {
    content_warning: 'This archive contains suicide-related content. Please browse with care.',
    submitted_by: 'submitted {date} by {author}',
    comments_count: '{n} comments',
    comments_count_1: '1 comment',
    comments_view_label: 'comments',
    comment_score: '{n} points',
    comment_score_1: '1 point',
    no_comments: 'no comments',
    media_unavailable: 'media unavailable',
    video_archived: 'video file archived (click to open in a new tab)',
    video_thumb_source: 'video file could not be fetched, thumbnail archived (click to open the source link)',
    footer_note: '{n} posts · {c} comments · {d} removed',
    lang_label: 'Language',
    back_index: 'back to index',
    stickied: 'stickied',
    mod: 'MOD',
    op: 'OP',
    deleted: '[deleted]',
    self_label: '[self]',
    deleted_tag: 'removed',
    search_placeholder: 'search title / body / author…',
    sort_label: 'sort',
    sort_newest: 'newest first',
    sort_oldest: 'oldest first',
    sort_top: 'most upvoted',
    sort_bottom: 'least upvoted',
    flair_label: 'flair filter',
    media_label: 'only posts with media',
    clear_filters: 'clear all filters',
    date_label: 'date filter',
    year_label: 'year',
    month_label: 'month',
    day_label: 'day',
    date_any: 'any',
    view_label: 'view',
    view_paged: 'paged (25/page)',
    view_flow: 'infinite scroll',
    page_prev: 'previous',
    page_next: 'next',
    page_of: 'page {n} of {m}',
    results_count: '{n} of {m} posts',
    about_label: 'about this archive',
    subreddit_label: 'the subreddit',
    subreddit_title_suffix: 'subreddit info',
    subreddit_created_label: 'created',
    subreddit_rules_label: 'community rules',
    subreddit_moderators_label: 'moderators',
    subreddit_source_note: 'The subreddit description and rules above are reproduced verbatim from the original rules page; nothing was translated or rewritten.',
    empty_result: 'no posts match.'
  },
  ja: {
    content_warning: 'このアーカイブには自殺を主題とする内容が含まれます。ご留意のうえご覧ください。',
    submitted_by: '{date} に {author} が投稿',
    comments_count: 'コメント {n} 件',
    comments_count_1: 'コメント 1 件',
    comments_view_label: 'コメント表示',
    comment_score: '{n} ポイント',
    no_comments: 'コメントなし',
    media_unavailable: 'メディアは利用できません',
    video_archived: '動画ファイルはアーカイブ済み（新規タブで開く）',
    video_thumb_source: '動画ファイルは取得不可、サムネイルはアーカイブ済み（クリックで元リンクを開く）',
    footer_note: '投稿 {n} · コメント {c} · 削除 {d} 件',
    lang_label: '言語',
    back_index: '索引に戻る',
    stickied: '固定',
    mod: 'MOD',
    op: '投稿者',
    deleted: '[削除済み]',
    self_label: '[self]',
    deleted_tag: '削除済み',
    search_placeholder: 'タイトル / 本文 / 投稿者を検索…',
    sort_label: '並び順',
    sort_newest: '新着順',
    sort_oldest: '古い順',
    sort_top: '高評価順',
    sort_bottom: '低評価順',
    flair_label: 'フレア絞り込み',
    media_label: 'メディアのある投稿のみ',
    clear_filters: '条件をすべて解除',
    date_label: '日付絞り込み',
    year_label: '年',
    month_label: '月',
    day_label: '日',
    date_any: 'すべて',
    view_label: '表示方式',
    view_paged: 'ページ（25件/頁）',
    view_flow: '無限スクロール',
    page_prev: '前へ',
    page_next: '次へ',
    page_of: '{n} / {m} ページ',
    results_count: '{n} / {m} 件',
    about_label: 'このアーカイブについて',
    subreddit_label: 'サブレディット情報',
    subreddit_title_suffix: 'サブレディット情報',
    subreddit_created_label: '作成日',
    subreddit_rules_label: 'コミュニティルール',
    subreddit_moderators_label: 'モデレーター',
    subreddit_source_note: '上記のサブレディット説明とルールは原本のまま掲載（英語原文 + 中国語の作成日付）で、翻訳や書き換えは行っていません。',
    empty_result: '一致する投稿はありません。'
  }
};

function i18nEsc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/* usernames that must not be linked to a reddit profile */
function validUserName(name) {
  var n = String(name || '').trim();
  return n !== '' && n !== '[deleted]' && n !== '[removed]';
}

/* Why a given media item is unavailable. Rendered server-side as
   <span data-media-reason="key"> and swapped here per language. */
const MEDIA_REASONS = {
  origin_404: { 'zh-CN': '源站已删除（404）', en: 'removed from the source (404)',
    ja: 'ソースで削除済み（404）' },
  origin_4xx: { 'zh-CN': '源站拒绝访问（HTTP 错误）', en: 'source rejected access (HTTP error)',
    ja: 'ソースがアクセスを拒否（HTTP エラー）' },
  origin_403: { 'zh-CN': '源站拒绝访问（403）', en: 'source rejected access (403)',
    ja: 'ソースがアクセスを拒否（403）' },
  origin_429: { 'zh-CN': '源站限流（429）', en: 'source rate-limited the request (429)',
    ja: 'ソースのレート制限（429）' },
  origin_5xx: { 'zh-CN': '源站错误（5xx）', en: 'source server error (5xx)',
    ja: 'ソースのサーバーエラー（5xx）' },
  origin_unreachable: { 'zh-CN': '源站不可达', en: 'source unreachable',
    ja: 'ソースに到達不能' },
  origin_timeout: { 'zh-CN': '源站请求超时', en: 'request to source timed out',
    ja: 'ソースへのリクエストがタイムアウト' },
  proxy_policy: { 'zh-CN': '取件通道禁止该域名', en: 'fetch channel blocks this domain',
    ja: '取得チャネルが該当ドメインを禁止' },
  video_unsupported: { 'zh-CN': '视频文件在源站存在，但公共图片代理不输出视频格式',
    en: 'the video exists at the source but the public image proxy does not output video',
    ja: '動画はソースに存在するが、公開画像プロキシは動画形式を出力しない' },
  excluded_by_review: { 'zh-CN': '经人工审核剔除，不归档', en: 'excluded by human review, not archived',
    ja: '人による審査で除外、アーカイブ対象外' },
  removed_copyright: { 'zh-CN': '因潜在版权风险移除', en: 'removed due to potential copyright risk',
    ja: '著作権リスクの可能性により削除' },
  skipped_review: { 'zh-CN': '经人工审核确认源站媒体损坏，放弃抓取',
    en: 'source media confirmed corrupt by human review, fetching given up',
    ja: '人による審査でソースのメディア破損を確認、取得を断念' },
  unknown: { 'zh-CN': '原因未记录', en: 'reason not recorded', ja: '理由は記録なし' }
};

function detectLang() {
  try {
    var s = localStorage.getItem('archive_lang');
    if (s && I18N[s]) { return s; }
  } catch (e) {}
  var l = (navigator.language || 'en').toLowerCase();
  if (l.indexOf('zh') === 0) { return 'zh-CN'; }
  if (l.indexOf('ja') === 0) { return 'ja'; }
  return 'en';
}

function applyLang(lang) {
  if (!I18N[lang]) { lang = 'en'; }
  var d = document;
  Array.prototype.forEach.call(d.querySelectorAll('[data-i18n]'), function (el) {
    var k = el.getAttribute('data-i18n');
    if (I18N[lang][k] !== undefined) { el.textContent = I18N[lang][k]; }
  });
  Array.prototype.forEach.call(d.querySelectorAll('[data-i18n-tpl]'), function (el) {
    var k = el.getAttribute('data-i18n-tpl');
    var tpl = I18N[lang][k];
    if (tpl === undefined) { return; }
    var time = el.querySelector('time');
    var timeHTML = time ? time.outerHTML : '';
    // variables come from every data-* attribute of the element itself
    var html = tpl;
    Array.prototype.forEach.call(el.attributes, function (attr) {
      if (attr.name.indexOf('data-') === 0 && attr.name !== 'data-i18n-tpl') {
        var key = attr.name.slice(5);
        var val = attr.value;
        if (key === 'author') {
        val = validUserName(val)
          ? '<a class="author" href="https://www.reddit.com/user/' + i18nEsc(val) +
            '/" target="_blank" rel="nofollow">' + i18nEsc(val) + '</a>'
          : '<b class="author">' + i18nEsc(val) + '</b>';
      }
        html = html.split('{' + key + '}').join(val);
      }
    });
    html = html.split('{date}').join(timeHTML);
    el.innerHTML = html;
  });
  Array.prototype.forEach.call(d.querySelectorAll('[data-i18n-fmt]'), function (el) {
    var k = el.getAttribute('data-i18n-fmt');
    var n = el.getAttribute('data-n');
    var key = k;
    if (n === '1' && I18N[lang][k + '_1'] !== undefined) { key = k + '_1'; }
    var tpl = I18N[lang][key];
    if (tpl === undefined) { return; }
    el.textContent = tpl.split('{n}').join(n);
  });
  Array.prototype.forEach.call(d.querySelectorAll('[data-i18n-ph]'), function (el) {
    var k = el.getAttribute('data-i18n-ph');
    if (I18N[lang][k] !== undefined) { el.setAttribute('placeholder', I18N[lang][k]); }
  });
  Array.prototype.forEach.call(d.querySelectorAll('time[data-abs]'), function (t) {
    t.textContent = t.getAttribute('data-abs');
  });
  Array.prototype.forEach.call(d.querySelectorAll('[data-media-reason]'), function (el) {
    var k = el.getAttribute('data-media-reason');
    var r = MEDIA_REASONS[k];
    var label = r ? (r[lang] || r['en']) : null;
    if (label) { el.textContent = label; }
  });
  d.documentElement.setAttribute('lang', lang);
  Array.prototype.forEach.call(d.querySelectorAll('.langswitch a'), function (a) {
    if (a.getAttribute('data-lang') === lang) { a.classList.add('current'); }
    else { a.classList.remove('current'); }
  });
  try { localStorage.setItem('archive_lang', lang); } catch (e) {}
  // notify list.js etc. that the language changed
  d.dispatchEvent(new CustomEvent('langchange', { detail: lang }));
}

function setLang(lang) { applyLang(lang); }

function initWarning() {
  var bar = document.getElementById('content-warning');
  var btn = document.getElementById('cw-close');
  if (!bar || !btn) { return; }
  var dismissed = false;
  try { dismissed = localStorage.getItem('archive_warn_dismissed') === '1'; } catch (e) {}
  bar.style.display = dismissed ? 'none' : 'block';
  btn.addEventListener('click', function () {
    bar.style.display = 'none';
    try { localStorage.setItem('archive_warn_dismissed', '1'); } catch (e) {}
  });
}

document.addEventListener('DOMContentLoaded', function () {
  Array.prototype.forEach.call(document.querySelectorAll('.langswitch a'), function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault();
      setLang(a.getAttribute('data-lang'));
    });
  });
  applyLang(detectLang());
  initWarning();
});
