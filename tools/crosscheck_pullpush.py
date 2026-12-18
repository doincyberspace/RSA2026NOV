#!/usr/bin/env python3
"""Optional cross-validation: sample submissions from the PullPush API and
compare field consistency against the Arctic Shift dump.

- Rate limited to <= 15 req/min (>= 4.05s between requests).
- Exponential backoff on 429/502/Cloudflare challenge (403 + cf body).
- If PullPush persistently blocks us, we report that and exit 0
  (per plan this validation is optional and being blocked is not a failure).
"""

import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

RAW = r"C:\DSED\rsa2026nov\raw"
SUB = "Rorochan_1999"
PP = "https://api.pullpush.io/reddit"
MIN_INTERVAL = 4.05  # 15 req/min ceiling (a bit under to be polite)
SAMPLE_TARGET = 100
OUT = os.path.join(RAW, "crosscheck_pullpush.json")

COMPARE_FIELDS = ["title", "selftext", "url", "author", "score",
                  "num_comments", "over_18", "spoiler", "permalink"]


class Blocked(Exception):
    pass


def pp_get(path, params, retries=5):
    url = PP + path + "/?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": "rsa2026nov-archive/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace").lower()
            except Exception:
                pass
            if "cloudflare" in body or e.code in (403, 502):
                wait = 2 ** attempt * 5
                print(f"  ! {e.code} cloudflare/bad-gateway body-match, retry in {wait}s", flush=True)
                time.sleep(wait)
                continue
            if e.code == 429:
                wait = 2 ** attempt * 5
                print(f"  ! 429, retry in {wait}s", flush=True)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            wait = 2 ** attempt * 5
            print(f"  ! {type(e).__name__}: {e}, retry in {wait}s", flush=True)
            time.sleep(wait)
    raise Blocked("pullpush unavailable")


def main():
    asub = os.path.join(RAW, "submissions.json")
    if not os.path.exists(asub):
        print("arctic shift submissions.json missing - nothing to compare", flush=True)
        return
    with open(asub, "r", encoding="utf-8") as f:
        as_rows = {r["id"]: r for r in json.load(f)}

    last = [0.0]

    def paced_get(path, params):
        dt = time.time() - last[0]
        if dt < MIN_INTERVAL:
            time.sleep(MIN_INTERVAL - dt)
        last[0] = time.time()
        return pp_get(path, params)

    # newest-first sample: size=100 gives one page of recent posts
    try:
        data = paced_get("/search/submission", {"subreddit": SUB, "size": 100})
    except Blocked as e:
        report = {"ok": False, "reason": f"blocked/unavailable: {e}", "compared": 0}
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
        print("cross-check ABORTED (optional step):", e, flush=True)
        return

    sample = data.get("data", []) if isinstance(data, dict) else data
    print(f"pullpush returned {len(sample)} submissions; comparing to arctic-shift", flush=True)

    mismatches, missing, compared = [], [], 0
    for r in sample:
        rid = r.get("id")
        a = as_rows.get(rid)
        if a is None:
            missing.append(rid)
            continue
        compared += 1
        diff = {}
        for fld in COMPARE_FIELDS:
            if fld == "permalink":
                continue
            pv = r.get(fld)
            av = a.get(fld)
            if pv != av:
                # score/num_comments legitimately drift across archives
                diff[fld] = {"pullpush": pv, "arctic_shift": av}
        if diff:
            mismatches.append({"id": rid, "diff": diff})

    # random spot-check of a few old posts too (single request, id lookup)
    ids_pool = [i for i in as_rows if i not in {r.get("id") for r in sample}]
    spot = random.sample(ids_pool, min(10, len(ids_pool)))
    try:
        data2 = paced_get("/search/submission", {"ids": ",".join(spot)})
        spot_rows = data2.get("data", []) if isinstance(data2, dict) else data2
        for r in spot_rows:
            rid = r.get("id")
            a = as_rows.get(rid)
            if a is None:
                continue
            compared += 1
            diff = {f: {"pullpush": r.get(f), "arctic_shift": a.get(f)}
                    for f in COMPARE_FIELDS if f != "permalink" and r.get(f) != a.get(f)}
            if diff:
                mismatches.append({"id": rid, "diff": diff})
    except Blocked as e:
        print("  spot-check skipped:", e, flush=True)

    report = {
        "ok": True,
        "pullpush_sample": len(sample),
        "compared": compared,
        "missing_in_arctic_shift": missing,
        "field_mismatches": mismatches,
        "note": ("score/num_comments drift between archives is expected "
                 "(each archive freezes them at different times)"),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(f"compared={compared} mismatches={len(mismatches)} "
          f"missing_in_AS={len(missing)}", flush=True)


if __name__ == "__main__":
    main()
