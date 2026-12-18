#!/usr/bin/env python3
"""Phase 1 verification: integrity checks + stats.json for the README."""

import json
import os
import time

RAW = r"C:\DSED\rsa2026nov\raw"
FILES = {"submissions": "submissions.json", "comments": "comments.json"}
REQUIRED = {"submissions": ["id", "created_utc", "author", "title", "permalink",
                            "subreddit", "score", "url"],
            "comments": ["id", "created_utc", "author", "body", "link_id",
                         "parent_id", "subreddit", "score"]}


def out(stats):
    with open(os.path.join(RAW, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)


def main():
    res = {}
    for what, fname in FILES.items():
        with open(os.path.join(RAW, fname), "r", encoding="utf-8") as f:
            rows = json.load(f)
        ids = [r["id"] for r in rows]
        dupes = len(ids) - len(set(ids))
        missing = [r["id"] for r in rows
                   if any(r.get(k) is None for k in REQUIRED[what])]
        ts = [r["created_utc"] for r in rows]
        res[what] = {
            "count": len(rows),
            "duplicate_ids": dupes,
            "rows_missing_required_fields": len(missing),
            "missing_examples": missing[:5],
            "earliest_utc": min(ts),
            "latest_utc": max(ts),
            "earliest_iso": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(min(ts))),
            "latest_iso": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(max(ts))),
        }
        if what == "submissions":
            au = {}
            for r in rows:
                au[r["author"]] = au.get(r["author"], 0) + 1
            res[what]["distinct_authors"] = len(au)
            res[what]["deleted_authors_posts"] = au.get("[deleted]", 0)
        if what == "comments":
            top = sum(1 for r in rows if not str(r.get("parent_id", "")).startswith("t1_"))
            res[what]["top_level"] = top
            res[what]["deleted_bodies"] = sum(1 for r in rows if (r.get("body") or "") == "[deleted]")
            res[what]["removed_bodies"] = sum(1 for r in rows if (r.get("body") or "") == "[removed]")
    # media (post download rounds)
    midx_path = os.path.join(RAW, "media_index.json")
    if os.path.exists(midx_path):
        midx = json.load(open(midx_path, encoding="utf-8"))
        videos = [v for v in midx.values() if v.get("kind") == "video" and v.get("status") == "ok"]
        res["media"] = {
            "items_in_index": len(midx),
            "downloaded_ok": sum(1 for v in midx.values() if v.get("status") == "ok"),
            "dead_or_failed": sum(1 for v in midx.values() if v.get("status") == "dead"),
            "excluded_by_review": sum(1 for v in midx.values() if v.get("status") == "excluded_by_review"),
            "skipped_by_review": sum(1 for v in midx.values() if v.get("status") == "skipped_review"),
            "video_files_downloaded": len(videos),
            "video_bytes": sum(v.get("bytes") or 0 for v in videos),
        }
    now = int(time.time())
    res["fetch_utc"] = now
    res["fetch_iso"] = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(now))
    res["coverage"] = ("complete public history of the subreddit, from 2020-04-24 "
                       "(creation) to 2026-10-26 (last post before the subreddit "
                       "was restricted)")
    res["source"] = ("Arctic Shift (arctic-shift.photon-reddit.com API) for text; "
                     "reddit CDN via local proxy for media; images.weserv.nl image "
                     "proxy used for a subset during network restrictions")
    out(res)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
