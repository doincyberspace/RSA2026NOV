#!/usr/bin/env python3
"""Minimal markdown renderer + relative-time helpers for the static archive.

Supports (per DESIGN.md 3.2): paragraphs, line breaks, blockquotes, ordered /
unordered lists, code fences, inline code, bold, italic, strike, links and
bare URLs. Not a full CommonMark implementation - deliberately simple.
All text is HTML-escaped first; markdown markers are ASCII so they survive.
"""

import html
import re

_FENCE = re.compile(r"^```")
_INLINE_CODE = re.compile(r"`([^`\n]+)`")
_BOLD = re.compile(r"\*\*([^*\n]+)\*\*")
_ITALIC = re.compile(r"(?<![*\w])\*([^*\n]+)\*(?!\*)")
_UNDER_ITALIC = re.compile(r"(?<![_\w])_([^_\n]+)_(?!_)")
_STRIKE = re.compile(r"~~([^~\n]+)~~")
_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")
_URL = re.compile(r"(?<![\w\"'=])((?:https?://)[^\s<>\]\)]+)(?<![.,;:!\)])")
_SUBREDDIT = re.compile(r"(?<![\w/])/r/([A-Za-z0-9_]{3,21})")
_USER = re.compile(r"(?<![\w/])/u/([A-Za-z0-9_-]{3,20})")


def _inline(text, localizer=None):
    """Inline markdown on already-escaped text. localizer(url) -> local path
    or None; when set, image URLs become inline local <img> links."""
    def imgify(url, label=None):
        img = None
        if localizer:
            loc = localizer(url)
            if loc:
                img = loc
        return img

    def repl_link(m):
        label, url = m.group(1), m.group(2)
        loc = imgify(url, label)
        if loc:
            src = html.escape(loc)
            return (f'<a href="{src}" target="_blank" rel="nofollow">'
                    f'<img class="inline-img" src="{src}" alt="{label}"></a>')
        return (f'<a href="{html.escape(url)}" target="_blank" rel="nofollow">'
                f'{label}</a>')

    text = _INLINE_CODE.sub(lambda m: f'<code>{m.group(1)}</code>', text)
    text = _BOLD.sub(lambda m: f'<strong>{m.group(1)}</strong>', text)
    text = _ITALIC.sub(lambda m: f'<em>{m.group(1)}</em>', text)
    text = _UNDER_ITALIC.sub(lambda m: f'<em>{m.group(1)}</em>', text)
    text = _STRIKE.sub(lambda m: f'<del>{m.group(1)}</del>', text)
    # protect raw URLs inside existing <a>/<img> tags from double-linking
    text = re.sub(r'(<a [^>]*>)', lambda m: '\x01', text)
    text = re.sub(r'(</a>)', lambda m: '\x02', text)
    text = re.sub(r'(<img [^>]*>)', lambda m: '\x03', text)
    text = _LINK.sub(repl_link, text)
    text = _URL.sub(lambda m: (f'<a href="{html.escape(m.group(1))}" target="_blank" '
                               f'rel="nofollow">{html.escape(m.group(1))}</a>'
                               if not _LINK.search(m.group(0)) else m.group(0)), text)
    text = _SUBREDDIT.sub(lambda m: (f'<a href="https://www.reddit.com/r/{m.group(1)}" '
                                     f'target="_blank" rel="nofollow">/r/{m.group(1)}</a>'), text)
    text = _USER.sub(lambda m: (f'<a href="https://www.reddit.com/u/{m.group(1)}" '
                                f'target="_blank" rel="nofollow">/u/{m.group(1)}</a>'), text)
    text = text.replace('\x01', '<a ').replace('\x02', '</a>').replace('\x03', '<img ')
    return text


def md_lite(text, localizer=None):
    """Render markdown-ish text to HTML."""
    if not text:
        return ""
    src = html.escape(text)
    lines = src.split("\n")
    out = []
    para = []
    in_code = False
    code_buf = []
    quote_buf = []
    list_buf = []
    list_ordered = False
    list_depth = 0

    def flush_para():
        if para:
            body = "<br>\n".join(_inline(p, localizer) for p in para)
            out.append(f"<p>{body}</p>")
            para.clear()

    def flush_quote():
        if quote_buf:
            body = _inline(" ".join(quote_buf), localizer)
            out.append(f"<blockquote>{body}</blockquote>")
            quote_buf.clear()

    def flush_list():
        if list_buf:
            tag = "ol" if list_ordered else "ul"
            items = "".join(f"<li>{_inline(i, localizer)}</li>" for i in list_buf)
            out.append(f"<{tag}>{items}</{tag}>")
            list_buf.clear()

    for raw in lines:
        line = raw.rstrip()
        if _FENCE.match(line.strip()):
            if not in_code:
                flush_para(); flush_quote(); flush_list()
                in_code, code_buf = True, []
            else:
                body = "\n".join(code_buf)
                out.append(f"<pre><code>{body}</code></pre>")
                in_code = False
            continue
        if in_code:
            code_buf.append(line)
            continue
        if not line.strip():
            flush_para(); flush_quote(); flush_list()
            continue
        stripped = line.lstrip()
        if stripped.startswith("&gt;") and not quote_buf and not list_buf:
            quote_buf.append(stripped[4:].lstrip())
            continue
        if stripped.startswith("&gt;") and quote_buf:
            quote_buf.append(stripped[4:].lstrip())
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m:
            flush_para(); flush_quote()
            if list_buf and not list_ordered:
                flush_list()
            list_ordered = True
            list_buf.append(m.group(2))
            continue
        m = re.match(r"^[-*+]\s+(.*)$", stripped)
        if m:
            flush_para(); flush_quote()
            if list_buf and list_ordered:
                flush_list()
            list_ordered = False
            list_buf.append(m.group(1))
            continue
        if stripped == "---" or stripped == "***" or stripped == "___":
            flush_para(); flush_quote(); flush_list()
            out.append("<hr>")
            continue
        flush_quote(); flush_list()
        para.append(stripped)
    flush_para(); flush_quote(); flush_list()
    if in_code:  # unterminated fence
        out.append("<pre><code>" + "\n".join(code_buf) + "</code></pre>")
    return "\n".join(out)


# ------------------------------------------------------------------ reltime
def rel_parts(utc, now):
    s = max(0, int(now - utc))
    if s < 60:
        return s, "seconds"
    if s < 3600:
        return s // 60, "minutes"
    if s < 86400:
        return s // 3600, "hours"
    if s < 2592000:
        return s // 86400, "days"
    if s < 31536000:
        return s // 2592000, "months"
    return s // 31536000, "years"


REL_UNITS = {
    "zh-CN": {"seconds": "秒", "minutes": "分钟", "hours": "小时", "days": "天",
              "months": "个月", "years": "年", "ago": "前", "fmt": "{n} {u}{ago}"},
    "en": {"seconds": "second", "minutes": "minute", "hours": "hour", "days": "day",
           "months": "month", "years": "year", "ago": " ago", "fmt": "{n} {u}{ago}"},
    "ja": {"seconds": "秒", "minutes": "分", "hours": "時間", "days": "日",
           "months": "ヶ月", "years": "年", "ago": "前", "fmt": "{n} {u}{ago}"},
}


def rel_time(utc, now, lang="en"):
    n, unit = rel_parts(utc, now)
    u = REL_UNITS[lang][unit]
    if lang == "en" and n != 1:
        u += "s"
    return REL_UNITS[lang]["fmt"].format(n=n, u=u, ago=REL_UNITS[lang]["ago"])
