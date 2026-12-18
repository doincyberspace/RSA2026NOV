#!/usr/bin/env python3
"""Scan the downloaded media directory and inventory every video/audio file.

- Determines the real file type from magic bytes (does not trust extensions,
  so HTML block pages saved with a media extension can be spotted).
- Lists every audio/video file (mp4/webm/mov/mkv/mp3/m4a/...) with its size
  and the post it came from (title, author, domain, url, duration).
- Flags items whose post title matches suicide/livestream keywords for the
  mandatory user-review halt (critical rule: actual livestream video/audio
  must not enter the deliverables).

Outputs raw\media_av_scan.json and prints a readable summary.
"""

import json
import os

RAW = r"C:\DSED\rsa2026nov\raw"
MEDIA = os.path.join(RAW, "media")

AV_EXTS = {".mp4", ".webm", ".mov", ".mkv", ".avi", ".mp3", ".m4a", ".m4r",
           ".aac", ".ogg", ".wav", ".flv", ".wmv", ".mpg", ".mpeg", ".ts"}

MAGIC = [
    (b"\x89PNG", "png"), (b"\xff\xd8\xff", "jpg"), (b"GIF8", "gif"),
    (b"RIFF", "riff"), (b"\x1a\x45\xdf\xa3", "mkv/webm"),
    (b"ID3", "mp3"), (b"OggS", "ogg"), (b"\x00\x00\x00", "mp4-ish"),
    (b"ftyp", "mp4/mov/m4a"),
]


def sniff(path):
    """Best-effort real type from the first bytes of a file."""
    try:
        with open(path, "rb") as f:
            head = f.read(64)
    except OSError:
        return "unreadable", b""
    low = head.lower()
    if head.startswith(b"\x89PNG"):
        return "png", head
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg", head
    if head.startswith(b"GIF8"):
        return "gif", head
    if head.startswith(b"ID3") or head[:2] == b"\xff\xfb" or head[:2] == b"\xff\xf3":
        return "mp3", head
    if head.startswith(b"OggS"):
        return "ogg", head
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return "mkv/webm", head
    if len(head) >= 12 and head[4:8] == b"ftyp":
        brand = head[8:12]
        brand_s = brand.decode("ascii", "replace")
        if brand.startswith(b"qt"):
            return "mov", head
        if brand.startswith(b"M4") or brand_s in ("M4A ", "M4V ", "M4B ", "f4v ", "avc1"):
            return "m4a/mp4", head
        return "mp4", head
    if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
        return "webp", head
    if head.startswith(b"RIFF") and head[8:12] == b"WAVE":
        return "wav", head
    if head.startswith(b"RIFF") and head[8:12] == b"AVI ":
        return "avi", head
    if b"<html" in low or b"<!doctype" in low or head.startswith(b"<?xml"):
        return "html/xml", head
    if head.startswith(b"{") or head.startswith(b"["):
        return "json/text", head
    return "unknown", head


RISK_KEYWORDS = [
    "suicide", "suicidal", "livestream", "live stream", "live-stream",
    "footage", "leak", "recording", "recorded", "jump", "jumped", "hanging",
    "death", "dead", "dying", "died", "kill", "killed", "goro", "ぐろ",
    "自殺", "自殺", "死亡", "死体", "生配信", "生放送", "配信", "飛降", "飛び降",
    "首吊", "リスカ", "動画", "実写",
]


def main():
    with open(os.path.join(RAW, "submissions.json"), "r", encoding="utf-8") as f:
        subs = json.load(f)
    meta = {r["id"]: {
        "title": r.get("title", ""), "author": r.get("author", ""),
        "domain": str(r.get("domain") or ""), "permalink": r.get("permalink", ""),
        "created_utc": r.get("created_utc"), "url": r.get("url"),
        "selftext": (r.get("selftext") or "")[:200],
    } for r in subs}

    inventory = []
    by_ext = {}
    if not os.path.isdir(MEDIA):
        print("media dir missing - nothing to scan")
        return
    for root, _, files in os.walk(MEDIA):
        for fn in files:
            full = os.path.join(root, fn)
            size = os.path.getsize(full)
            rel = os.path.relpath(full, RAW)
            ext = os.path.splitext(fn)[1].lower()
            real, head = sniff(full)
            entry = {
                "local": rel, "filename": fn, "ext": ext, "bytes": size,
                "real_type": real, "is_video_audio_ext": ext in AV_EXTS,
            }
            pid = os.path.basename(root)
            m = meta.get(pid)
            if m:
                entry["post_id"] = pid
                entry.update(m)
            inventory.append(entry)
            by_ext.setdefault(ext, [0, 0])
            by_ext[ext][0] += 1
            by_ext[ext][1] += size

    print("== all media files by extension ==")
    for ext in sorted(by_ext, key=lambda e: -by_ext[e][1]):
        n, sz = by_ext[ext]
        print(f"  {ext or '(none)':8} {n:5} files  {sz/1024/1024:12.2f} MB")

    av = [e for e in inventory if e["is_video_audio_ext"] or
          e["real_type"] in ("mp4", "mov", "m4a/mp4", "mkv/webm", "avi", "mp3", "ogg", "wav")]
    print(f"\n== video/audio files: {len(av)} ==")
    risk = []
    for e in sorted(av, key=lambda x: x["local"]):
        title = (e.get("title") or "").lower()
        kw = [k for k in RISK_KEYWORDS if k in title]
        e["risk_keywords"] = kw
        e["risk_level"] = "HIGH" if any(k in ("suicide", "自殺", "自殺", "死亡", "livestream",
                                              "live stream", "footage") for k in kw) else \
                           ("MEDIUM" if kw else "LOW")
        mb = e["bytes"] / 1024 / 1024
        dur = ""
        print(f"  [{e['risk_level']:6}] {mb:8.2f}MB {e['real_type']:10} "
              f"{e['local']}  ::  {(e.get('title') or '')[:70]}")
        if e["risk_level"] in ("HIGH", "MEDIUM"):
            risk.append(e)

    print(f"\nrisk HIGH/MEDIUM count: {len(risk)}")

    with open(os.path.join(RAW, "media_av_scan.json"), "w", encoding="utf-8") as f:
        json.dump({"all_video_audio": av, "risk_flagged": risk}, f,
                  ensure_ascii=False, indent=1)
    # human-readable review list for the halt point
    with open(os.path.join(RAW, "media_av_review.txt"), "w", encoding="utf-8") as f:
        f.write("VIDEO/AUDIO FILE REVIEW - mandatory before deliverables\n")
        f.write("=" * 70 + "\n\n")
        f.write(f"total video/audio files: {len(av)}\n")
        f.write(f"flagged HIGH/MEDIUM risk: {len(risk)}\n")
        f.write("keywords used for flagging: " + ", ".join(RISK_KEYWORDS) + "\n\n")
        for e in av:
            f.write(f"[{e['risk_level']}] {e['local']}\n")
            f.write(f"    size={e['bytes']} bytes  type={e['real_type']} (ext {e['ext']})\n")
            if e.get("post_id"):
                f.write(f"    post_id={e['post_id']}  author={e.get('author')}  "
                        f"created_utc={e.get('created_utc')}\n")
                f.write(f"    title={e.get('title')}\n")
                f.write(f"    permalink={e.get('permalink')}\n")
                f.write(f"    url={e.get('url')}\n")
            if e["risk_keywords"]:
                f.write(f"    risk keywords: {', '.join(e['risk_keywords'])}\n")
            f.write("\n")
    print("wrote media_av_scan.json and media_av_review.txt")


if __name__ == "__main__":
    main()
