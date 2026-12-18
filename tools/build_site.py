#!/usr/bin/env python3
"""Phase 3: build the browsable static archive (old-reddit style, file:// safe).

Outputs under C:/DSED/rsa2026nov/site/:
  index.html        listing + inline window.POSTS data (no fetch; search /
                    sort / flair / media filters run fully offline)
  post/<id>.html    one page per post (selftext, media, full comment tree)
  about.html        project background page
  assets/media/     local copies of archived media
assets/style.css, assets/i18n.js, assets/list.js are static files, kept as-is.
"""

import html
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from md_lite import md_lite
from site_parts import head, foot, control_bar, ABOUT_BODY

ROOT = r"C:\DSED\rsa2026nov"
RAW = os.path.join(ROOT, "raw")
SITE = os.path.join(ROOT, "site")
MIME_EXT = {"image/jpeg": "jpg", "image/png": "png", "image/gif": "gif",
            "video/mp4": "mp4", "video/webm": "webm", "image/webp": "webp"}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


stats = load(os.path.join(RAW, "stats.json")) if os.path.exists(os.path.join(RAW, "stats.json")) else {}
subs = load(os.path.join(RAW, "submissions.json"))
coms = load(os.path.join(RAW, "comments.json"))
media_index = load(os.path.join(RAW, "media_index.json")) if os.path.exists(os.path.join(RAW, "media_index.json")) else {}
removed = set()
rm_path = os.path.join(RAW, "removed_media.json")
if os.path.exists(rm_path):
    removed = set(load(rm_path).get("removed", []))


def m_local(url):
    info = media_index.get(url)
    if not info or info.get("status") != "ok":
        return None
    loc = info.get("local")
    if not loc or loc in removed:
        return None
    return loc.replace("\\", "/")


def m_reason_key(url):
    """Classify why a media item is unavailable, from media_index notes."""
    info = media_index.get(url)
    if not info:
        return "unknown"
    note = str(info.get("note") or "")
    if "copyright" in note:
        return "removed_copyright"
    if info.get("status") == "excluded_by_review":
        return "excluded_by_review"
    if info.get("status") == "skipped_review":
        return "skipped_review"
    note = str(info.get("note") or "")
    if "unsupported" in note:
        return "video_unsupported"
    if "Domain or TLD blocked" in note:
        return "proxy_policy"
    if "unresolvable" in note:
        return "origin_unreachable"
    if "timed out" in note:
        return "origin_timeout"
    if "unreachable" in note or "SNI" in note:
        return "origin_unreachable"
    import re as _re
    m = _re.search(r"error: (\d{3})", note)
    if m:
        c = m.group(1)
        if c == "404":
            return "origin_404"
        if c == "429":
            return "origin_429"
        if c[0] == "5":
            return "origin_5xx"
        return "origin_4xx"
    return "unknown"


def post_thumb_local(pid):
    """The reddit thumbnail of a post (may exist even when the video is gone)."""
    for url, info in media_index.items():
        if info.get("post_id") == pid and info.get("source") == "thumbnail" \
                and info.get("status") == "ok" and info.get("local") \
                and info["local"] not in removed:
            return info["local"].replace("\\", "/")
    return None


def media_url(local_path):
    p = local_path.replace("\\", "/")
    return "assets/media/" + p[len("media/"):]


# site-side media substitutes (e.g. a lossless-recompressed copy of a very
# large PNG so the deployment stays under per-file size limits); the original
# remains in raw/media
subs_path = os.path.join(RAW, "media_substitutes.json")
MEDIA_SUBS = load(subs_path) if os.path.exists(subs_path) else {}


def media_source(local_path):
    """Filesystem source for a site copy: substitute if registered, else raw."""
    p = local_path.replace("\\", "/")
    src = MEDIA_SUBS.get(p)
    if src:
        return os.path.join(RAW, src.replace("\\", "/"))
    return os.path.join(RAW, p)


def abs_date(utc):
    return time.strftime("%Y-%m-%d", time.gmtime(utc)) if utc else ""


def esc(x):
    return html.escape(str(x))


def valid_username(name):
    n = (name or "").strip()
    return n not in ("", "[deleted]", "[removed]")


def author_markup(name):
    au = esc(name or "[deleted]")
    if valid_username(name):
        return (f'<a class="author" href="https://www.reddit.com/user/{au}/" '
                f'target="_blank" rel="nofollow">{au}</a>')
    return f'<b class="author">{au}</b>'


def mtime_html(utc):
    d = abs_date(utc)
    return f'<time datetime="{utc}" data-abs="{d}">{d}</time>'


def meta_html(author, utc):
    au = esc(author or "[deleted]")
    return (f'<span class="meta" data-i18n-tpl="submitted_by" data-author="{au}">'
            f'{mtime_html(utc)}{author_markup(author)}</span>')


def is_deleted(s):
    st = s.get("selftext") or ""
    au = s.get("author") or ""
    return st in ("[removed]", "[deleted]") or au in ("[deleted]", "[removed]")


def gallery_url(mid, meta):
    mime = (meta or {}).get("m", "image/jpeg")
    return f"https://i.redd.it/{mid}.{MIME_EXT.get(mime, 'jpg')}"


def post_media_plan(s):
    """Ordered media items for one submission (for the post page body)."""
    plan = []
    rv = ((s.get("media") or {}).get("reddit_video")
          or (s.get("secure_media") or {}).get("reddit_video") or {})
    if s.get("is_video") or rv:
        u = rv.get("fallback_url") or s.get("url")
        if isinstance(u, str) and u.startswith("http"):
            plan.append({"kind": "video", "url": u, "local": m_local(u)})
    if s.get("is_gallery") and s.get("gallery_data"):
        meta = s.get("media_metadata") or {}
        for it in s["gallery_data"]["items"]:
            mid = it.get("media_id")
            if not mid:
                continue
            m = meta.get(mid)
            if m and m.get("e") == "RedditVideo":
                su = (m.get("s") or {}).get("u")
                u = su if isinstance(su, str) and su.startswith("http") else None
                if u:
                    plan.append({"kind": "video", "url": u, "caption": it.get("caption"),
                                 "local": m_local(u)})
            else:
                u = gallery_url(mid, m)
                plan.append({"kind": "image", "url": u, "caption": it.get("caption"),
                             "local": m_local(u)})
    dom = str(s.get("domain") or "")
    if dom == "i.redd.it" and not s.get("is_gallery"):
        u = s.get("url_overridden_by_dest") or s.get("url")
        if isinstance(u, str) and u.startswith("http"):
            plan.append({"kind": "image", "url": u, "local": m_local(u)})
    if dom not in ("self.Rorochan_1999", "i.redd.it", "v.redd.it", "reddit.com", ""):
        u = s.get("url_overridden_by_dest") or s.get("url")
        if isinstance(u, str) and u.startswith("http"):
            own = m_local(u)  # the external file itself, if successfully archived
            th = s.get("thumbnail")
            th_local = m_local(th) if isinstance(th, str) and th.startswith("http") else None
            plan.append({"kind": "external", "url": u, "local": own or th_local,
                         "own": own})
    return [p for p in plan if p.get("url")]


def post_has_media(s, plan):
    if post_thumb_local(s["id"]):
        return True
    return any(p.get("local") for p in plan)


def comment_tree(clist):
    kids = {}
    for c in clist:
        pid = c.get("parent_id") or ""
        if not (pid.startswith("t1_") or pid.startswith("t3_")):
            pid = "t3_" + str(c.get("link_id") or "")
        kids.setdefault(pid, []).append(c)
    for k in kids:
        kids[k].sort(key=lambda c: c.get("created_utc") or 0)
    return kids


def comment_html(c, kids, depth, op_author):
    cid = c.get("id")
    body = c.get("body") or ""
    if not body or body in ("[deleted]", "[removed]"):
        bodyhtml = '<div class="comment-body deleted" data-i18n="deleted">[deleted]</div>'
    else:
        bodyhtml = f'<div class="comment-body">{md_lite(body, m_local)}</div>'
    score = c.get("score")
    if score is None:
        score = 0
    au = author_markup(c.get("author"))
    tags = ""
    if c.get("stickied"):
        tags += ' <span class="tag tag-sticky" data-i18n="stickied">stickied</span>'
    if c.get("distinguished") in ("moderator", "admin"):
        tags += ' <span class="tag tag-mod" data-i18n="mod">MOD</span>'
    if c.get("author") and c.get("author") == op_author:
        tags += ' <span class="tag tag-op" data-i18n="op">OP</span>'
    cssdepth = min(depth, 8)
    children = "".join(comment_html(ck, kids, depth + 1, op_author)
                       for ck in kids.get("t1_" + cid, []))
    return (f'<div class="comment depth-{cssdepth}{" deep" if depth >= 8 else ""}" id="{cid}">\n'
            f'<div class="comment-head">{au} '
            f'<span class="tag-score" data-i18n-fmt="comment_score" data-n="{score}">{score} points</span> '
            f'{mtime_html(c.get("created_utc"))}{tags}</div>\n'
            f'{bodyhtml}\n'
            f'<div class="comment-kids">{children}</div>\n</div>\n')


def main():
    os.makedirs(os.path.join(SITE, "post"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "assets", "media"), exist_ok=True)

    by_post = {}
    for c in coms:
        by_post.setdefault(str(c.get("link_id") or "").replace("t3_", ""), []).append(c)
    kids_glob = {ln: comment_tree(cl) for ln, cl in by_post.items()}

    n_del = sum(1 for s in subs if is_deleted(s))

    # ---------------- index: inline data + JS listing engine ----------------
    posts_js = []
    for s in subs:
        pid = s["id"]
        plan = post_media_plan(s)
        thumb = None
        for p in plan:
            if p["kind"] == "image" and p.get("local"):
                thumb = media_url(p["local"])
                break
        if not thumb:
            tl = post_thumb_local(pid)
            if tl:
                thumb = media_url(tl)
        posts_js.append({
            "id": pid,
            "ti": s.get("title") or "",
            "au": s.get("author") or "[deleted]",
            "sc": s.get("score") or 0,
            "u": s.get("created_utc") or 0,
            "d": abs_date(s.get("created_utc")),
            "fl": s.get("link_flair_text") or "",
            "sf": bool(s.get("is_self")),
            "nf": bool(s.get("over_18")),
            "media": post_has_media(s, plan),
            "th": thumb or "",
            "cc": len(by_post.get(pid, [])),
            "dl": is_deleted(s),
            "dm": str(s.get("domain") or ""),
            "lk": f"post/{pid}.html",
            "self": (s.get("selftext") or "")[:1200],
        })
    payload = json.dumps(posts_js, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e")
    inline = f'<script>window.POSTS = {payload};</script>\n'

    index = (head("r/rorochan_1999 - static archive", "",
                  '<script src="assets/list.js" defer></script>')
             + control_bar(flairs=[])
             + '<table id="listing">\n'
             '<colgroup><col class="c-score"><col class="c-main"><col class="c-thumb"></colgroup>\n'
             '<tbody id="listing-body"></tbody>\n</table>\n'
             '<div id="pagebar-bottom" class="pagebar pagebar-bottom"></div>\n'
             + inline
             + foot(len(subs), len(coms), n_del))
    with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)

    # ---------------- about.html ----------------
    about_payload = {k: v for k, v in ABOUT_BODY.items()}
    about_payload_js = json.dumps(about_payload, ensure_ascii=False)
    about_payload_js = (about_payload_js.replace("<", "\\u003c")
                        .replace(">", "\\u003e").replace("\n", "\\n"))
    about = (head("about - r/rorochan_1999", "")
             + '<div class="about-page">'
             + ABOUT_BODY["en"]
             + '\n</div>\n'
             + '<script>window.ABOUT_BODIES = ' + about_payload_js + ';</script>\n'
             + '<script>\n'
             + 'document.addEventListener("langchange", function (ev) {\n'
             + '  var box = document.querySelector(".about-page");\n'
             + '  var lang = ev.detail || "en";\n'
             + '  var bodies = window.ABOUT_BODIES || {};\n'
             + '  if (box && bodies[lang]) { box.innerHTML = bodies[lang]; }\n'
             + '});\n'
             + 'document.addEventListener("DOMContentLoaded", function () {\n'
             + '  var box = document.querySelector(".about-page");\n'
             + '  var lang = (document.documentElement.getAttribute("lang") || "en");\n'
             + '  var bodies = window.ABOUT_BODIES || {};\n'
             + '  if (box && bodies[lang]) { box.innerHTML = bodies[lang]; }\n'
             + '});\n'
             + '</script>\n'
             + foot(len(subs), len(coms), n_del))
    with open(os.path.join(SITE, "about.html"), "w", encoding="utf-8") as f:
        f.write(about)

    # ---------------- subreddit.html ----------------
    sub_info_path = os.path.join(RAW, "subreddit_info.json")
    if os.path.exists(sub_info_path):
        info = load(sub_info_path)
        desc = re.sub(r"(https?://[^\s]+)",
                      r'<a href="\1" target="_blank" rel="nofollow">\1</a>',
                      esc(info["description"]))
        # normalize the creation note (e.g. "创建于 2020年4月24日") to ISO date
        m = re.search(r"(\d{4})\D(\d{1,2})\D(\d{1,2})", info.get("created_note", ""))
        created = (f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
                   if m else info.get("created_note", ""))
        parts = [
            '<div class="subreddit-page">',
            f'<h1 class="sub-name">{esc(info["display_name"])}</h1>',
            '<p class="sub-created"><span data-i18n="subreddit_created_label">created</span>: '
            f'<b>{esc(created)}</b></p>',
            f'<div class="sub-description">{desc}</div>',
            '<h2 data-i18n="subreddit_rules_label">community rules</h2>',
        ]
        for r in info["rules"]:
            paras = "".join(f"<p>{esc(p)}</p>" for p in r["paragraphs"])
            parts.append(f'<div class="rule"><h3><span class="rule-n">{r["n"]}</span>'
                         f'<span class="rule-title">{esc(r["title"])}</span></h3>{paras}</div>')
        parts.append('<h2 data-i18n="subreddit_moderators_label">moderators</h2>')
        for m in info["moderators"]:
            parts.append('<div class="mod-item">'
                         '<img class="mod-avatar" src="assets/mod-tawmanplays.jpg" '
                         'alt="moderator avatar">'
                         f'<a class="mod-name" href="{esc(m["url"])}" target="_blank" '
                         f'rel="nofollow">{esc(m["name"])}</a>'
                         f'<span class="mod-note">{esc(m.get("note") or "")}</span></div>')
        parts.append('<p class="sub-source-note" data-i18n="subreddit_source_note">'
                     'reproduced verbatim</p>')
        parts.append("</div>")
        sub_page = head("subreddit info - r/rorochan_1999", "") + "\n".join(parts) \
            + foot(len(subs), len(coms), n_del)
        with open(os.path.join(SITE, "subreddit.html"), "w", encoding="utf-8") as f:
            f.write(sub_page)

    # ---------------- post pages ----------------
    for s in subs:
        pid = s["id"]
        plan = post_media_plan(s)
        post_thumb = post_thumb_local(pid)
        cl = by_post.get(pid, [])
        OP = s.get("author")
        tree = ""
        if cl:
            kt = kids_glob[pid]
            tree = "".join(comment_html(top, kt, 0, OP)
                           for top in kt.get("t3_" + pid, []))
        else:
            tree = '<div class="no-comments" data-i18n="no_comments">no comments</div>'
        selftext = s.get("selftext") or ""
        body = md_lite(selftext, m_local) if selftext else ""
        media_html = post_media_block(plan, post_thumb, "../")
        permalink = "https://www.reddit.com" + (s.get("permalink") or "")
        nsfw = ' <span class="nsfw">NSFW</span>' if s.get("over_18") else ""
        flair = (f' <span class="flair">{esc(s.get("link_flair_text"))}</span>'
                 if s.get("link_flair_text") else "")
        del_tag = (' <span class="tag tag-deleted" data-i18n="deleted_tag">'
                   'removed</span>') if is_deleted(s) else ""
        title_inner = esc(s.get("title") or "(no title)")
        if is_deleted(s):
            title_inner = f"<s>{title_inner}</s>"
        page = (head(str(s.get("title") or "(no title)")[:80] + " - r/rorochan_1999", "../",
                     '<script src="../assets/comments.js" defer></script>')
                + '<div class="post-page">\n'
                '<a class="back" href="../index.html" data-i18n="back_index">back to index</a>\n'
                '<table class="post-table"><tr>' + score_cell(s.get("score")) +
                '<td class="main-col">\n'
                '<div class="post-title-block">\n'
                f'<h1 class="post-title">{title_inner}{nsfw}{flair}{del_tag}</h1>\n'
                '<div class="subline">' + meta_html(s.get("author"), s.get("created_utc")) +
                f'<a class="original-link" href="{esc(permalink)}" target="_blank" rel="nofollow">reddit</a>'
                '</div>\n</div>\n'
                f'<div class="post-body">{body}</div>\n'
                + media_html +
                '</td>\n</tr></table>\n'
                '<div class="comments-section">\n'
                f'<h2 data-i18n-fmt="comments_count" data-n="{len(cl)}">{len(cl)} comments</h2>\n'
                '<div class="comments-toolbar" id="comments-toolbar" style="display:none">\n'
                ' <span class="cview-label" data-i18n="comments_view_label">comments</span>\n'
                ' <button type="button" id="cview-paged" class="view-btn" '
                'data-i18n="view_paged">paged (25/page)</button>\n'
                ' <button type="button" id="cview-flow" class="view-btn" '
                'data-i18n="view_flow">infinite scroll</button>\n'
                '</div>\n'
                '<div id="cpagebar-top" class="pagebar"></div>\n'
                '<div id="comments-tree">' + tree + '</div>\n'
                '<div id="comments-sentinel"></div>\n'
                '<div id="cpagebar" class="pagebar"></div>\n'
                '</div>\n</div>\n' + foot(len(subs), len(coms), n_del))
        with open(os.path.join(SITE, "post", pid + ".html"), "w", encoding="utf-8") as f:
            f.write(page)

    # ---------------- media copies ----------------
    n_copied = 0
    for url, info in media_index.items():
        loc = info.get("local")
        if not loc or info.get("status") != "ok" or loc in removed:
            continue
        s = media_source(loc)
        d = os.path.join(SITE, "assets", loc.replace("\\", "/"))
        if os.path.exists(s):
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)
            n_copied += 1

    # ---------------- unavailable-media page list ----------------
    affected = {}
    for s in subs:
        pid = s["id"]
        for p in post_media_plan(s):
            if not p.get("local"):
                rk = m_reason_key(p["url"])
                affected.setdefault(pid, {
                    "page": f"site/post/{pid}.html",
                    "title": s.get("title", ""),
                    "reasons": {},
                })
                affected[pid]["reasons"][rk] = affected[pid]["reasons"].get(rk, 0) + 1
    with open(os.path.join(RAW, "unavailable_media_pages.json"), "w", encoding="utf-8") as f:
        json.dump(list(affected.values()), f, ensure_ascii=False, indent=1)
    reasons_count = {}
    for a in affected.values():
        for rk, n in a["reasons"].items():
            reasons_count[rk] = reasons_count.get(rk, 0) + n
    print(f"media copied: {n_copied}; deleted-marked: {n_del}", flush=True)
    print(f"pages with unavailable media: {len(affected)} "
          f"(reasons: {reasons_count})", flush=True)


def score_cell(score):
    n = score if score is not None else "-"
    cls = "score-pos" if (score or 0) > 0 else ("score-neg" if (score or 0) < 0 else "score-zero")
    return ('<td class="score-col"><div class="score">'
            '<div class="arrow-up">&#9650;</div>'
            f'<div class="{cls}">{n}</div>'
            '<div class="arrow-down">&#9660;</div></div></td>')


def post_media_block(plan, post_thumb, rel):
    """Media area of a post page. Videos render as a box: local video file ->
    link to the archived file; video gone but thumbnail kept -> thumbnail that
    links out to the original source (explicit click only). Missing items show
    the specific reason they are unavailable (data-media-reason, trilingual)."""
    parts = []
    for i, p in enumerate(plan, 1):
        rk = m_reason_key(p["url"])
        rst = REASON_TEXTS.get(rk, REASON_TEXTS["unknown"])
        if p["kind"] == "image":
            if p.get("local"):
                src = rel + media_url(p["local"])
                cap = (f'<div class="media-cap">{esc(p["caption"])}</div>'
                       if p.get("caption") else "")
                parts.append(f'<div class="media-item"><a href="{src}" target="_blank">'
                             f'<img src="{src}" alt="media {i}"></a>{cap}</div>')
            else:
                fn = os.path.basename(str(p["url"]))
                parts.append('<div class="media-item media-missing">'
                             f'<div class="media-filename">{esc(fn)}</div>'
                             f'<span class="media-reason" data-media-reason="{rk}">{rst}</span></div>')
        elif p["kind"] == "video":
            u = esc(p["url"])
            fn = os.path.basename(p["local"]) if p.get("local") else os.path.basename(str(p["url"]))
            if p.get("local"):
                src = rel + media_url(p["local"])
                thumb = (f'<a href="{src}" target="_blank"><img class="video-thumb" '
                         f'src="{rel + media_url(post_thumb)}" alt="archived video"></a>'
                         ) if post_thumb else ""
                parts.append(f'<div class="media-item media-video">{thumb}'
                             f'<div class="media-filename">{esc(fn)}</div>'
                             '<span data-i18n="video_archived">video archived</span></div>')
            elif rk == "removed_copyright" or not post_thumb:
                # copyright-removed: no thumbnail, no link to the source.
                # other missing videos with no thumbnail: plain placeholder
                parts.append(f'<div class="media-item media-missing">'
                             f'<div class="media-filename">{esc(fn)}</div>'
                             f'<span class="media-reason" data-media-reason="{rk}">{rst}</span></div>')
            else:
                tsrc = rel + media_url(post_thumb)
                parts.append(f'<div class="media-item media-video-missing">'
                             f'<a href="{u}" target="_blank" rel="nofollow">'
                             f'<img class="video-thumb" src="{tsrc}" alt="video thumbnail">'
                             f'</a><div class="media-filename">{esc(fn)}</div>'
                             '<span data-i18n="video_thumb_source">video unavailable, '
                             'thumbnail kept</span> · '
                             f'<span class="media-reason" data-media-reason="{rk}">{rst}</span></div>')
        elif p["kind"] == "external":
            u = esc(p["url"])
            host = p["url"].split("/")[2] if "://" in p["url"] else p["url"]
            if p.get("own"):
                # the external file itself was archived: show it like an image,
                # linking to the local copy (no auto-request of the live source)
                src = rel + media_url(p["own"])
                parts.append(f'<div class="media-item media-external">'
                             f'<a href="{src}" target="_blank">'
                             f'<img src="{src}" alt="archived external media">'
                             f'<span class="ext-host">{esc(host)}</span></a></div>')
            elif p.get("local"):
                src = rel + media_url(p["local"])
                parts.append(f'<div class="media-item media-external">'
                             f'<a href="{u}" target="_blank" rel="nofollow">'
                             f'<img src="{src}" alt="thumbnail">'
                             f'<span class="ext-host">{esc(host)}</span></a></div>')
            else:
                parts.append(f'<div class="media-item media-missing">'
                             f'<a href="{u}" target="_blank" rel="nofollow">external link</a> · '
                             f'<span class="media-reason" data-media-reason="{rk}">{rst}</span></div>')
    if not parts:
        return ""
    return '<div class="post-media">' + "\n".join(parts) + "</div>"


REASON_TEXTS = {
    "origin_404": "removed from the source (404)",
    "origin_4xx": "source rejected access (HTTP error)",
    "origin_403": "source rejected access (403)",
    "removed_copyright": "removed due to potential copyright risk",
    "origin_429": "source rate-limited the request (429)",
    "origin_5xx": "source server error",
    "origin_unreachable": "source unreachable",
    "origin_timeout": "request to source timed out",
    "proxy_policy": "fetch channel blocks this domain",
    "video_unsupported": "the video exists at the source but the image proxy does not output video",
    "excluded_by_review": "excluded by human review, not archived",
    "skipped_review": "source media confirmed corrupt by human review, fetching given up",
    "unknown": "reason not recorded",
}


if __name__ == "__main__":
    main()
