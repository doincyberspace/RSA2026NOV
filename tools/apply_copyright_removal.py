#!/usr/bin/env python3
"""Apply the 2026-11-10 post-review decisions:

1. Remove v71dzv and or0cpw videos AND their thumbnails (flagged as potential
   copyright infringement): delete files from raw/media and the existing
   site/ copies, mark the media_index entries with the reason, and update
   dead_links.json / removed_media.json.
2. Register the lossless-optimized copy of 17sgdyz's 26.3MB PNG as the
   site-side substitute (raw/media_substitutes.json). The original stays in
   raw/ untouched.
"""
import json
import os
import shutil

RAW = r"C:\DSED\rsa2026nov\raw"
SITE = r"C:\DSED\rsa2026nov\site"
VIDEOS = ["v71dzv", "or0cpw"]
NOTE = "removed 2026-11-10: potential copyright infringement, user decision"

SUBSTITUTE_LOCAL = "media/17sgdyz/rme1w2aiplzb1.png"
COMPRESSED_LOCAL = "media_compressed/17sgdyz/rme1w2aiplzb1.png"
COMPRESSED_SRC = r"C:\Users\DOIN\AppData\Local\Temp\opencode\pngtest\opt.png"


def main():
    idx_path = os.path.join(RAW, "media_index.json")
    idx = json.load(open(idx_path, encoding="utf-8"))
    rm_path = os.path.join(RAW, "removed_media.json")
    removed = json.load(open(rm_path, encoding="utf-8"))

    # ---- 1. copyright removals ------------------------------------------------
    targets = {url: info for url, info in idx.items()
               if info.get("post_id") in VIDEOS}
    deleted = []
    for url, info in targets.items():
        loc = info.get("local")
        if loc:
            for base in (RAW, SITE):
                p = os.path.join(base, loc)
                if os.path.exists(p):
                    os.remove(p)
                    deleted.append(p)
        info.update(status="excluded_by_review", http_code=None, bytes=0,
                    local=None, channel=None, note=NOTE)
    # drop stale entries for these posts from removed_media, then re-add
    removed["removed"] = [r for r in removed.get("removed", [])
                          if not any(r.startswith(f"media/{p}/") for p in VIDEOS)]
    removed["removed"].extend(sorted({i["local"] for i in targets.values() if i.get("local")}))
    removed.setdefault("copyright_removed", {})
    removed["copyright_removed"] = {
        "date": "2026-11-10",
        "posts": VIDEOS,
        "reason": "potential copyright infringement (user decision; the two videos "
                  "that the human review had noted as copyright-risky)",
        "files": sorted({i["local"] for i in targets.values() if i.get("local")}),
    }
    with open(rm_path, "w", encoding="utf-8") as f:
        json.dump(removed, f, ensure_ascii=False, indent=1)

    # ---- regenerate dead_links.json from media_index ---------------------------
    dead = []
    for url, info in idx.items():
        if info.get("status") in ("ok", "not_media_link"):
            continue
        dead.append({"url": url, "post_id": info.get("post_id"),
                     "status": info.get("status"), "http_code": None,
                     "kind": info.get("kind"), "bytes": 0,
                     "title": "", "author": "",
                     "source": info.get("source"), "note": info.get("note")})
    with open(os.path.join(RAW, "dead_links.json"), "w", encoding="utf-8") as f:
        json.dump(dead, f, ensure_ascii=False, indent=1)
    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=1)

    # ---- 2. PNG substitute ------------------------------------------------------
    os.makedirs(os.path.join(RAW, "media_compressed", "17sgdyz"), exist_ok=True)
    shutil.copy2(COMPRESSED_SRC, os.path.join(RAW, COMPRESSED_LOCAL))
    with open(os.path.join(RAW, "media_substitutes.json"), "w", encoding="utf-8") as f:
        json.dump({SUBSTITUTE_LOCAL: COMPRESSED_LOCAL}, f, ensure_ascii=False, indent=1)

    ok = sum(1 for i in idx.values() if i.get("status") == "ok")
    files = sum(len(fs) for _, _, fs in os.walk(os.path.join(RAW, "media")))
    print(f"deleted: {len(deleted)} files; media_index ok: {ok}; "
          f"raw/media files on disk: {files}; dead links: {len(dead)}")


if __name__ == "__main__":
    main()
