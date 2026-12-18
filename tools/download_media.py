#!/usr/bin/env python3
"""Phase 2: extract media URLs from raw submissions/comments and download them.

Media sources handled:
  - i.redd.it direct links (images, gifs, mp4s hosted on i.redd.it)
  - reddit galleries (gallery_data + media_metadata -> i.redd.it originals)
  - v.redd.it videos (media.reddit_video.fallback_url direct mp4)
  - external hosts: only when the server answers with an image/video/audio
    Content-Type via a HEAD/GET probe (e.g. imgur direct files). Page links
    (youtube, twitter, niconico, albums...) are recorded but NOT downloaded.
  - thumbnails (thumbs.redditmedia.com / external-preview.redd.it / i.ytimg.com)

This environment blocks reddit/CDN hostnames at the TLS layer (SNI reset),
so every fetch falls back to the public image proxy images.weserv.nl, which
retrieves files server-side from its own (unrestricted) network. Weserv only
outputs images, so v.redd.it videos cannot be retrieved and are recorded as
dead links with the reason captured in media_index.json.
    for external posts so the site can show them locally.

Outputs (in raw/):
  media_index.json   full URL -> local path mapping with status per item
  dead_links.json    failed downloads (dead links) with HTTP codes
  media_av_scan.json video/audio inventory for the mandatory user review halt

Organized as raw/media/<post_id>/<filename>
"""

import concurrent.futures as cf
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

RAW = r"C:\DSED\rsa2026nov\raw"
MEDIA = os.path.join(RAW, "media")
UA = "Mozilla/5.0 ( compatible ; rsa2026nov-archive/1.0 ) reddit-media-backup"
THREADS = 8

# human review decisions (raw/video_decisions.json, from video_review.md)
_dec_path = os.path.join(RAW, "video_decisions.json")
DECISIONS = {}
if os.path.exists(_dec_path):
    with open(_dec_path, "r", encoding="utf-8") as _f:
        DECISIONS = json.load(_f)
EXCLUDED_POSTS = set(DECISIONS.get("excluded", []))
GIVE_UP_POSTS = set(DECISIONS.get("give_up", []))
SKIP_VIDEO_POSTS = EXCLUDED_POSTS | GIVE_UP_POSTS

MIME_EXT = {
    "image/jpeg": "jpg", "image/png": "png", "image/gif": "gif",
    "image/webp": "webp", "image/bmp": "bmp", "image/tiff": "tif",
    "video/mp4": "mp4", "video/webm": "webm", "video/quicktime": "mov",
    "video/x-matroska": "mkv", "audio/mpeg": "mp3", "audio/mp4": "m4a",
    "audio/x-m4a": "m4a", "audio/ogg": "ogg", "audio/wav": "wav",
}
AV_EXTS = {".mp4", ".webm", ".mov", ".mkv", ".mp3", ".m4a", ".m4a", ".ogg", ".wav", ".avi"}

ITEMS = []  # collected media items


def load(what):
    with open(os.path.join(RAW, f"{what}.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def ext_to_mime_guess(path):
    return None


def add(post_id, url, kind, source, title="", author="", extra=None):
    if not url or not isinstance(url, str):
        return
    ITEMS.append({
        "post_id": post_id, "url": url, "kind": kind, "source": source,
        "title": title, "author": author,
        "extra": extra or {},
    })


def gallery_orig_url(media_id, meta):
    """Build the original-file URL for a gallery media item.

    Images/gif: https://i.redd.it/<media_id>.<ext> (canonical original).
    RedditVideo items: use the v.redd.it source URL from metadata.
    """
    meta = meta or {}
    if meta.get("e") == "RedditVideo":
        s = meta.get("s") or {}
        for key in ("u", "gif", "mp4"):
            v = s.get(key)
            if isinstance(v, str) and v.startswith("http"):
                return v
    mime = meta.get("m", "image/jpeg")
    ext = MIME_EXT.get(mime, "jpg")
    return f"https://i.redd.it/{media_id}.{ext}"


def extract_submissions(rows):
    for r in rows:
        pid, title, author = r["id"], r.get("title", ""), r.get("author", "")
        dom = str(r.get("domain") or "")
        if r.get("is_video") or dom == "v.redd.it":
            rv = ((r.get("media") or {}).get("reddit_video")
                  or (r.get("secure_media") or {}).get("reddit_video") or {})
            if rv.get("fallback_url"):
                add(pid, rv["fallback_url"], "video", "media.reddit_video",
                    title, author, {"duration": rv.get("duration"),
                                    "height": rv.get("height"), "is_gif": rv.get("is_gif")})
            else:
                add(pid, r.get("url"), "video", "url (no media obj)", title, author)
        if r.get("is_gallery") and r.get("gallery_data"):
            gdata = r["gallery_data"]["items"]
            meta = r.get("media_metadata") or {}
            for it in gdata:
                mid = it.get("media_id")
                if not mid:
                    continue
                m = meta.get(mid)
                if not m:
                    add(pid, f"https://i.redd.it/{mid}.jpg", "image",
                        "gallery (no metadata)", title, author)
                    continue
                kind = "video" if (m.get("e") == "RedditVideo" or str(m.get("m", "")).startswith("video")) else "image"
                add(pid, gallery_orig_url(mid, m), kind, "gallery", title, author,
                    {"media_id": mid, "mime": m.get("m")})
        if dom == "i.redd.it" and not r.get("is_gallery"):
            u = r.get("url_overridden_by_dest") or r.get("url")
            kind = "video" if str(u).lower().endswith((".mp4", ".webm", ".mov", ".gifv")) else "image"
            add(pid, u, kind, "url", title, author)
        elif dom in ("imgur.com", "m.imgur.com", "i.imgur.com"):
            u = r.get("url_overridden_by_dest") or r.get("url")
            # turn page/album links into obvious non-downloadable records,
            # direct file links (i.imgur.com/<id>.<ext>) stay downloadable
            add(pid, u, "image", "imgur", title, author)
        elif dom not in ("self.Rorochan_1999", "v.redd.it", "i.redd.it", "reddit.com", ""):
            u = r.get("url_overridden_by_dest") or r.get("url")
            add(pid, u, "external", f"domain:{dom}", title, author)
        # thumbnails for any post that has a URL-ish thumbnail
        th = r.get("thumbnail")
        if isinstance(th, str) and th.startswith("http"):
            add(pid, th, "thumbnail", "thumbnail", title, author)


REddit_media_re = re.compile(
    r"https?://(?:i\.redd\.it|i\.reddituploads\.com|preview\.redd\.it|external-preview\.redd\.it|v\.redd\.it|thumbs\.redditmedia\.com|b\.thumbs\.redditmedia\.com|a\.thumbs\.redditmedia\.com|i\.ytimg\.com|i\.imgur\.com)/\S+",
    re.IGNORECASE)


def extract_comments(rows):
    for c in rows:
        body = c.get("body") or ""
        if not body or body in ("[deleted]", "[removed]"):
            continue
        pid = (c.get("link_id") or "").replace("t3_", "")
        for url in REddit_media_re.findall(body):
            kind = "video" if "v.redd.it" in url else "image"
            add(pid, url.rstrip(")"), kind, f"comment:{c.get('id')}", "",
                c.get("author", ""))


def fetch_bytes(url, timeout=90, retries=2):
    """GET url -> (code, content_type, data). code may be None on transport error."""
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                ct = r.headers.get("Content-Type") or ""
                return 200, ct, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429,) or 500 <= e.code < 600:
                time.sleep(2 ** attempt * 2)
                continue
            try:
                return e.code, None, e.read()
            except Exception:
                return e.code, None, None
        except Exception:
            time.sleep(2 ** attempt * 2)
    return None, None, None


def wesrv_url(url):
    """images.weserv.nl proxy URL for an arbitrary source URL."""
    u = url.split("://", 1)[1] if "://" in url else url
    return "https://images.weserv.nl/?url=" + urllib.parse.quote(u, safe="")


def sniff_kind(data):
    if data.startswith(b"\x89PNG") or data.startswith(b"\xff\xd8\xff") \
            or data.startswith(b"GIF8"):
        return "image"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image"
    if len(data) > 12 and data[4:8] == b"ftyp":
        return "mp4"
    if data.startswith(b"ID3") or data[:2] in (b"\xff\xfb", b"\xff\xf3"):
        return "mp3"
    if data.startswith(b"\x1a\x45\xdf\xa3"):
        return "mkv"
    return "nonmedia"


IMG_EXT_FROM_KIND = {"image": "jpg", "mp4": "mp4", "mp3": "mp3", "mkv": "mkv"}


def decide(item):
    """Decide the local filename for an item, or None if not downloadable."""
    url = item["url"]
    p = urllib.parse.urlparse(url)
    host = (p.netloc or "").lower()
    path = urllib.parse.unquote(p.path)
    base = os.path.basename(path).strip()
    if host.endswith("imgur.com"):
        # only direct i.imgur.com file links
        if host == "i.imgur.com" and "." in base:
            return base if "." in base else None
        return None  # album/page -> not a file
    if host in ("i.redd.it", "preview.redd.it", "external-preview.redd.it",
                "v.redd.it", "thumbs.redditmedia.com", "b.thumbs.redditmedia.com",
                "a.thumbs.redditmedia.com", "i.ytimg.com", "i.reddituploads.com"):
        # v.redd.it: use structured name from path segments
        if host == "v.redd.it":
            vid = [s for s in p.path.split("/") if s]
            name = (vid[0] if vid else "video")
            q = urllib.parse.parse_qs(p.query)
            fname = base if base and "." in base else f"{name}.mp4"
            return fname
        if not base or "." not in base:
            # gallery style hash without extension: keep as-is with jpg guess
            return base + ".jpg" if base else None
        return base
    # all other hosts: probe first; filename derived from path if media response
    return base if base and "." in base else None


def main():
    subs = load("submissions")
    print(f"submissions: {len(subs)}", flush=True)
    extract_submissions(subs)
    comps = load("comments")
    print(f"comments: {len(comps)}", flush=True)
    extract_comments(comps)
    print(f"media items extracted: {len(ITEMS)}", flush=True)

    # dedupe identical (post_id, url)
    seen = set()
    uniq = []
    for it in ITEMS:
        key = (it["post_id"], it["url"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)
    print(f"unique items: {len(uniq)}", flush=True)

    # external links are classified by attempting the download (direct, then
    # via the images.weserv.nl proxy) and sniffing the response bytes; page
    # links (youtube watch pages, imgur albums...) come back as HTML and are
    # recorded as not_media_link without any pre-probing.

    # assign numbers so we can synthesize filenames when the path has none
    for n, it in enumerate(uniq):
        it["n"] = n

    # cache of hosts whose direct (non-proxy) connection transport-fails,
    # so we only ever pay that cost once per host (this network resets the
    # TLS handshake for reddit-family SNI names - see module docstring)
    host_bad = set()

    def worker(item):
        url0 = str(item["url"])
        if item["post_id"] in EXCLUDED_POSTS:
            # human review excluded this video entry entirely: never download,
            # drop any already-downloaded preview file, and document the removal
            note = "excluded by human review (video_review.md)"
            if item["kind"] == "video":
                item.update(status="excluded_by_review", http_code=None,
                            bytes=0, local=None, note=note)
            else:
                old = item.get("local")
                item.update(status="excluded_by_review", http_code=None,
                            bytes=0, local=None, note=note)
                if old:
                    p = os.path.join(RAW, old)
                    if os.path.exists(p):
                        os.remove(p)
            return item
        if item["kind"] == "video" and item["post_id"] in GIVE_UP_POSTS:
            item.update(status="skipped_review", http_code=None, bytes=0,
                        local=None, note="human review: source media corrupt "
                                         "(browser error), gave up fetching")
            return item
        if not url0.startswith("http"):
            item.update(status="not_media_link", http_code=None, bytes=0, local=None,
                        note="relative/empty url (crosspost permalink or missing)")
            return item
        fname = decide(item)
        # fast resume: dest already on disk -> done without any network
        if fname is not None:
            safe = re.sub(r"[^A-Za-z0-9._-]", "_", fname)[:120]
            dest0 = os.path.join(MEDIA, item["post_id"], safe)
            if os.path.exists(dest0) and os.path.getsize(dest0) > 0:
                item.update(status="ok", http_code=200, bytes=os.path.getsize(dest0),
                            content_type=None, channel="cached",
                            local=os.path.relpath(dest0, RAW).replace("\\", "/"))
                return item
        host = urllib.parse.urlparse(url0).hostname or ""
        candidates = []
        if host not in host_bad:
            candidates.append(("direct", item["url"]))
        candidates.append(("proxy", wesrv_url(item["url"])))
        note = ""
        for channel, url in candidates:
            t = 20 if channel == "direct" else 90
            code, ct, data = fetch_bytes(url, timeout=t, retries=1 if channel == "direct" else 2)
            if channel == "direct":
                if code is None:                      # transport failure
                    host_bad.add(host)
                    note = "origin unreachable (network SNI reset)"
                    continue
                if data is None:
                    note = f"origin http_{code}"
                    continue
            if not data:
                note = note or (f"http_{code}" if code else "unreachable")
                continue
            kind = sniff_kind(data)
            want = item["kind"]
            accept = (kind == "image" and want != "video") or \
                     (kind in ("mp4", "mkv") and want == "video") or \
                     (kind == "mp3" and want == "video")
            if accept:
                if fname is None:
                    fname = f"external_{item['n']:05d}.{IMG_EXT_FROM_KIND[kind]}"
                safe = re.sub(r"[^A-Za-z0-9._-]", "_", fname)[:120]
                dest = os.path.join(MEDIA, item["post_id"], safe)
                if not os.path.exists(dest) or os.path.getsize(dest) == 0:
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with open(dest, "wb") as f:
                        f.write(data)
                item.update(status="ok", http_code=code, bytes=len(data),
                            content_type=ct, channel=channel,
                            local=os.path.relpath(dest, RAW).replace("\\", "/"))
                return item
            if channel == "proxy":
                try:
                    msg = json.loads(data.decode("utf-8", "replace")).get("message", "")
                except Exception:
                    msg = ""
                if "unsupported image format" in msg:
                    note = "proxy: unsupported format (video via images.weserv.nl impossible)"
                elif msg:
                    note = f"proxy: origin {msg}"
                else:
                    note = "proxy: response not a media file"
            else:
                note = note or (f"origin http_{code}" if code else "unreachable")
        item.update(status="not_media_link" if ("not a media file" in note
                    or "unsupported image format" in note)
                    else "dead", http_code=None, bytes=0, local=None, note=note)
        return item

    def run_batch(items, label):
        done = []
        with cf.ThreadPoolExecutor(max_workers=THREADS) as ex:
            futs = [ex.submit(worker, i) for i in items]
            for n, f in enumerate(cf.as_completed(futs), 1):
                done.append(f.result())
                if n % 200 == 0:
                    print(f"  {label} {n}/{len(items)} processed", flush=True)
        print(f"  {label} complete: {len(done)}", flush=True)
        return done

    done = run_batch(uniq, "all")

    ok = [i for i in done if i["status"] == "ok"]
    dead = [i for i in done if i["status"] not in ("ok", "not_media_link")]
    skip = [i for i in done if i["status"] == "not_media_link"]
    print(f"downloaded={len(ok)} failed={len(dead)} not-media-links={len(skip)}", flush=True)

    index = {i["url"]: {"local": i["local"], "status": i["status"],
                        "post_id": i["post_id"], "kind": i["kind"],
                        "bytes": i.get("bytes"), "source": i.get("source"),
                        "channel": i.get("channel"), "note": i.get("note")}
             for i in done}
    with open(os.path.join(RAW, "media_index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    with open(os.path.join(RAW, "dead_links.json"), "w", encoding="utf-8") as f:
        json.dump([{k: i.get(k) for k in ("url", "post_id", "status", "http_code",
                                          "kind", "title", "author", "source",
                                          "bytes", "note")}
                   for i in dead], f, ensure_ascii=False, indent=1)

    # mandatory video/audio scan for the user-review halt
    av = []
    post_titles = {r["id"]: (r.get("title", ""), r.get("author", ""),
                             str(r.get("domain") or ""), r.get("permalink", ""))
                   for r in subs}
    for i in done:
        if i["status"] != "ok":
            continue
        lp = i["local"] or ""
        if os.path.splitext(lp)[1].lower() in AV_EXTS:
            pid = i["post_id"]
            t, a, dom, perm = post_titles.get(pid, ("", "", "", ""))
            av.append({
                "local": lp, "post_id": pid, "title": t, "author": a,
                "domain": dom, "permalink": perm,
                "bytes": i.get("bytes"), "url": i["url"],
                "duration": (i.get("extra") or {}).get("duration"),
                "kind": i["kind"], "source": i["source"],
            })
    av.sort(key=lambda x: (x["post_id"], x["local"]))
    with open(os.path.join(RAW, "media_av_scan.json"), "w", encoding="utf-8") as f:
        json.dump(av, f, ensure_ascii=False, indent=1)
    print(f"video/audio files found: {len(av)} (see media_av_scan.json)", flush=True)


if __name__ == "__main__":
    main()
