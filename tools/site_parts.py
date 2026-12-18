#!/usr/bin/env python3
"""HTML chrome/templates for the static archive (old-reddit style).

Shared by index.html, post pages and about.html. All strings are plain
Python; the builder interpolates real values before writing files.
"""

import html

HEAD = (
    '<!DOCTYPE html>\n<html lang="en">\n<head>\n'
    '<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    '<title>{title}</title>\n'
    '<link rel="stylesheet" href="{rel}assets/style.css">\n'
    '<script src="{rel}assets/i18n.js" defer></script>\n'
    '{extra}\n'
    '</head>\n<body>\n<div id="main-wrap">\n'
    '<header>\n'
    ' <div class="brand"><a href="{index}">r/rorochan_1999</a>'
    '<a class="about-link" href="{subreddit}" data-i18n="subreddit_label">the subreddit</a>'
    '<a class="about-link" href="{about}" data-i18n="about_label">about</a></div>\n'
    ' <div class="langswitch">\n'
    '  <a href="#" data-lang="zh-CN">中文</a><span class="sep">|</span>'
    '<a href="#" data-lang="en">EN</a><span class="sep">|</span>'
    '<a href="#" data-lang="ja">日本語</a>\n </div>\n'
    '</header>\n'
    '<div id="content-warning" class="content-warning" style="display:none">\n'
    ' <span data-i18n="content_warning">This archive contains suicide-related '
    'content. Please browse with care.</span>\n'
    ' <button type="button" id="cw-close">&times;</button>\n'
    '</div>\n'
)

FOOT_TPL = (
    '<footer>\n <div class="footer-note" data-i18n-tpl="footer_note" '
    'data-n="{n}" data-c="{c}" data-d="{d}">{n} posts · {c} comments · '
    '{d} removed</div>\n</footer>\n</div>\n</body>\n</html>\n'
)


def head(title, rel, extra=""):
    about = rel + "about.html"
    subreddit = rel + "subreddit.html"
    return (HEAD.replace("{title}", html.escape(title))
            .replace("{rel}", rel).replace("{extra}", extra)
            .replace("{index}", rel + "index.html").replace("{about}", about)
            .replace("{subreddit}", subreddit))


def foot(n, c, d):
    return FOOT_TPL.replace("{n}", str(n)).replace("{c}", str(c)).replace("{d}", str(d))


def control_bar(flairs, lang="en"):
    """Search / sort / flair / media / date controls above the listing table."""
    opts = {"new": "", "old": "", "top": "", "bottom": ""}
    lang_defaults = {
        "new": "newest first", "old": "oldest first",
        "top": "most upvoted", "bottom": "least upvoted",
    }
    sel = "".join(f'<option value="{k}"{opts[k]}>{lang_defaults[k]}</option>'
                  for k in ("new", "old", "top", "bottom"))
    return (
        '<div class="control-bar">\n'
        ' <input type="search" id="q" class="search-box" '
        'data-i18n-ph="search_placeholder" placeholder="search title / body / author…">\n'
        ' <label class="sort-label"><span data-i18n="sort_label">sort</span>\n'
        '  <select id="sort">\n' + sel + '\n  </select></label>\n'
        ' <div class="date-block">\n'
        '  <span class="date-title" data-i18n="date_label">date filter</span>\n'
        '  <label class="date-label"><span data-i18n="year_label">year</span>'
        '<select id="f-year"><option value="" data-i18n="date_any">any</option></select></label>\n'
        '  <label class="date-label"><span data-i18n="month_label">month</span>'
        '<select id="f-month"><option value="" data-i18n="date_any">any</option></select></label>\n'
        '  <label class="date-label"><span data-i18n="day_label">day</span>'
        '<select id="f-day"><option value="" data-i18n="date_any">any</option></select></label>\n'
        ' </div>\n'
        ' <div class="flair-block">\n'
        '  <span class="flair-title" data-i18n="flair_label">flair filter</span>\n'
        '  <div id="flair-list" class="flair-list"></div>\n'
        ' </div>\n'
        ' <div class="view-block">\n'
        '  <span class="view-title" data-i18n="view_label">view</span>\n'
        '  <button type="button" id="view-paged" class="view-btn" '
        'data-i18n="view_paged">paged (25/page)</button>\n'
        '  <button type="button" id="view-flow" class="view-btn" '
        'data-i18n="view_flow">infinite scroll</button>\n'
        ' </div>\n'
        ' <label class="media-filter"><input type="checkbox" id="media-only">\n'
        '  <span data-i18n="media_label">only posts with media</span></label>\n'
        ' <button type="button" id="clear-filters" '
        'data-i18n="clear_filters">clear all filters</button>\n'
        ' <span id="result-count" class="result-count"></span>\n'
        '</div>\n'
        '<div id="pagebar" class="pagebar pagebar-top"></div>\n'
        '<div id="flow-sentinel"></div>\n'
    )


ABOUT_BODY = {
    "zh-CN": """<h1>关于本存档</h1>
<div class="about-body">
<p>本站是 Reddit 板块 r/rorochan_1999 的完整离线静态存档。该板块是
日本主播 Rorochan_1999（2013 年去世）的社区纪念与讨论板块。</p>
<p><b>存档目的</b>：在板块被限制发帖之后，完整保留其全部公开文本与媒体内容，
便于离线浏览与研究，不依赖 Reddit 账号或在线服务。</p>
<p><b>数据来源</b>：Arctic Shift（arctic-shift.photon-reddit.com）提供的
板块全量 submissions 与 comments 数据；媒体文件从 reddit CDN（i.redd.it /
v.redd.it / 缩略图服务器）抓取。本页面为纯静态 HTML，可断网浏览。</p>
<p><b>数据范围</b>：覆盖板块全部公开历史，自 2020-04-24 建板起，
至 2026-10-26 板块被限制发帖前最后一条帖子为止。</p>
<p><b>敏感内容提示</b>：本板块内容围绕一起自杀事件，包含纪念、讨论、
二次创作等用户生成内容；部分历史帖子含自杀题材的严肃讨论。已按人工审核
剔除了自杀直播相关的原始视频/音频文件；其余内容均为存档原貌。</p>
<p><b>说明</b>：站点支持中文 / English / 日本語 切换（右上角），设置会保存在
浏览器本地。帖子与评论内容为发帖当时的状态，部分已被作者或版主删除，
均如实标注。</p>
<p><b>在线获取</b>：GitHub 仓库
<a href="https://github.com/doincyberspace/RSA2026NOV" target="_blank" rel="nofollow">github.com/doincyberspace/RSA2026NOV</a>；
Internet Archive 条目
<a href="https://archive.org/details/RSA2026NOV" target="_blank" rel="nofollow">archive.org/details/RSA2026NOV</a>。</p>
</div>""",
    "en": """<h1>About this archive</h1>
<div class="about-body">
<p>This is a complete offline static archive of the Reddit community
r/rorochan_1999, a memorial and discussion subreddit for the Japanese
streamer Rorochan_1999, who died in 2013.</p>
<p><b>Purpose</b>: to preserve the subreddit's full public text and media
after it was restricted, so it can be browsed and studied offline without
any Reddit account or online service.</p>
<p><b>Data source</b>: all submissions and comments come from Arctic Shift
(arctic-shift.photon-reddit.com); media files were fetched from the reddit
CDN (i.redd.it / v.redd.it / thumbnail servers). This site is plain static
HTML and works fully offline.</p>
<p><b>Coverage</b>: the full public history of the subreddit, from its
creation on 2020-04-24 up to the last post on 2026-10-26, made before the
subreddit was restricted.</p>
<p><b>Sensitive content</b>: the subreddit revolves around a suicide and
contains memorials, discussion and fan works; some threads discuss suicide
explicitly. Original livestream video/audio was removed by human review;
everything else is archived as-is.</p>
<p><b>Notes</b>: the interface supports 中文 / English / 日本語
(top right); the choice is stored in the browser. Posts and comments are
shown as they were; some were deleted by their authors or moderators and
are marked accordingly.</p>
<p><b>Get it online</b>: the GitHub repository
<a href="https://github.com/doincyberspace/RSA2026NOV" target="_blank" rel="nofollow">github.com/doincyberspace/RSA2026NOV</a> and the Internet Archive item
<a href="https://archive.org/details/RSA2026NOV" target="_blank" rel="nofollow">archive.org/details/RSA2026NOV</a>.</p>
</div>""",
    "ja": """<h1>このアーカイブについて</h1>
<div class="about-body">
<p>本サイトは Reddit コミュニティ r/rorochan_1999 の完全オフライン静的
アーカイブです。同コミュニティは 2013 年に亡くなった日本人ストリーマー
Rorochan_1999 の追悼・議論を目的としていました。</p>
<p><b>目的</b>: 投稿制限（制限表示）移行後、サブレディットの公開テキスト・
メディアを完全に保存し、Reddit アカウントやオンラインサービスに依存せず
オフラインで閲覧・調査できるようにすること。</p>
<p><b>データソース</b>: 全ての投稿・コメントは Arctic Shift
(arctic-shift.photon-reddit.com) によるデータ、メディアは reddit CDN
(i.redd.it / v.redd.it / サムネイルサーバー) より取得。本サイトは純静的
HTML で、完全にオフライン動作します。</p>
<p><b>範囲</b>: 2020-04-24 の開設から、投稿制限前の最終投稿
2026-10-26 までの公開履歴全体。</p>
<p><b>注意</b>: 自殺事件を主題とするコミュニティであり、追悼・議論・
二次創作が含まれます。自殺配信の原本動画・音声は人による審査で除外
しました。それ以外は当時のままアーカイブしています。</p>
<p><b>その他</b>: 中文 / English / 日本語 に対応（右上）、設定は
ブラウザに保存されます。削除された投稿・コメントはその旨表示します。</p>
<p><b>オンライン</b>: GitHub リポジトリ
<a href="https://github.com/doincyberspace/RSA2026NOV" target="_blank" rel="nofollow">github.com/doincyberspace/RSA2026NOV</a>、Internet Archive アイテム
<a href="https://archive.org/details/RSA2026NOV" target="_blank" rel="nofollow">archive.org/details/RSA2026NOV</a>。</p>
</div>""",
}
