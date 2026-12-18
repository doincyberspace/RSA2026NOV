#!/usr/bin/env python3
"""Fetch all submissions and comments of a subreddit from the Arctic Shift API.

- No authentication required.
- Pagination by created_utc ascending. Uses an INCLUSIVE overlap cursor
  (after = last_utc - 1) so rows sharing a timestamp with the previous
  page's last row are never skipped; dedup by id removes the overlap.
- Rate-limit aware: ~1 req/s pacing, exponential backoff on 429/5xx/422.
- Incremental JSONL progress so an interrupted run can resume from the
  highest timestamp already seen.
- Verifies row count against the aggregate endpoint.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://arctic-shift.photon-reddit.com"
SUBREDDIT = "rorochan_1999"
RAW = r"C:\DSED\rsa2026nov\raw"
TMP = os.path.join(RAW, ".inprogress")
PAGE_LIMIT = 100
USER_AGENT = "rsa2026nov-archive/1.0 (single-subreddit text backup)"

endpoints = {
    "submissions": "/api/posts/search",
    "comments": "/api/comments/search",
}
aggregates = {
    "submissions": "/api/posts/search/aggregate",
    "comments": "/api/comments/search/aggregate",
}


def api_get(path, params, retries=7):
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))["data"]
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            if e.code in (429, 422) or 500 <= e.code < 600:
                wait = min(2 ** attempt * 2, 90)
                print(f"  ! HTTP {e.code} body={body[:160]!r} retry in {wait}s "
                      f"(attempt {attempt+1}/{retries})", flush=True)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            wait = min(2 ** attempt * 2, 90)
            print(f"  ! {type(e).__name__}: {e}, retry in {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"giving up on {url}")


def aggregate_total(what):
    data = api_get(aggregates[what], {
        "subreddit": SUBREDDIT, "aggregate": "created_utc",
        "frequency": "year", "after": "2019-01-01", "sort": "asc",
    })
    return sum(int(b["count"]) for b in data), data


def load_progress(what):
    """Return (seen_ids, max_utc) from the incremental JSONL, if any."""
    jsonl = os.path.join(TMP, f"{what}.jsonl")
    seen, max_utc = set(), None
    if os.path.exists(jsonl):
        with open(jsonl, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    seen.add(r["id"])
                    u = r["created_utc"]
                    if max_utc is None or u > max_utc:
                        max_utc = u
                except Exception:
                    pass
    return seen, max_utc


def fetch_all(what):
    """Fetch every row ascending created_utc with an inclusive overlap cursor."""
    path = endpoints[what]
    jsonl = os.path.join(TMP, f"{what}.jsonl")
    os.makedirs(TMP, exist_ok=True)

    seen, max_utc = load_progress(what)
    if seen:
        print(f"  resume: {len(seen)} rows collected, up to utc={max_utc}", flush=True)

    # first page: either from scratch, or overlapping the last known second
    cursor = None if max_utc is None else max_utc - 1
    rows_new = 0
    page_n = 0
    last_progress = time.time()

    while True:
        params = {"subreddit": SUBREDDIT, "sort": "asc", "limit": PAGE_LIMIT}
        if cursor is not None:
            params["after"] = cursor
        page = api_get(path, params)
        page_n += 1
        fresh = [r for r in page if r["id"] not in seen]
        with open(jsonl, "a", encoding="utf-8") as f:
            for r in fresh:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        seen.update(r["id"] for r in fresh)
        rows_new += len(fresh)

        if time.time() - last_progress > 5:
            print(f"  pages={page_n} total={len(seen)} (new this run {rows_new})", flush=True)
            last_progress = time.time()

        if not page:
            break
        last_utc = page[-1]["created_utc"]
        if len(page) < PAGE_LIMIT:
            break  # fewer than a full page after an inclusive cursor => done
        if not fresh:
            # pathological: >= PAGE_LIMIT rows share one timestamp and the
            # overlap window is stuck. Force an exclusive advance.
            print(f"  ! tie overflow at {last_utc}, advancing exclusively", flush=True)
            cursor = last_utc
        else:
            cursor = last_utc  # next query overlaps by one second
        time.sleep(1.0)

    print(f"  done: pages={page_n} total_rows={len(seen)} new={rows_new}", flush=True)
    return seen


def finalize(what):
    jsonl = os.path.join(TMP, f"{what}.jsonl")
    rows = {}
    with open(jsonl, "r", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            rows[r["id"]] = r
    arr = sorted(rows.values(), key=lambda r: (r["created_utc"], r["id"]))
    out = os.path.join(RAW, f"{what}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(arr, f, ensure_ascii=False)
    return arr


def main():
    only = sys.argv[1:] or ["submissions", "comments"]
    results = {}
    for what in only:
        print(f"=== {what} ===", flush=True)
        expected, buckets = aggregate_total(what)
        print(f"  aggregate expects {expected} rows: " +
              ", ".join(f"{b['created_utc'][:4]}={b['count']}" for b in buckets), flush=True)
        seen = fetch_all(what)
        arr = finalize(what)
        results[what] = (len(arr), arr)
        if len(arr) != expected:
            print(f"  WARNING: final {len(arr)} != aggregate {expected}", flush=True)
        else:
            print(f"  OK: {len(arr)} rows matches aggregate", flush=True)

    print("\n=== stats ===", flush=True)
    for what, (n, arr) in results.items():
        t = [r["created_utc"] for r in arr]
        print(f"{what}: {n} rows, created_utc {min(t)} .. {max(t)}")


if __name__ == "__main__":
    main()
