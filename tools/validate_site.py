#!/usr/bin/env python3
"""Validate the generated site: structure, links, inline data, media refs."""

import json
import os
import re

ROOT = r"C:\DSED\rsa2026nov"
SITE = os.path.join(ROOT, "site")
RAW = os.path.join(ROOT, "raw")
errors = []
warnings = []


def read(p, enc="utf-8"):
    with open(p, "r", encoding=enc) as f:
        return f.read()


# ---- index inline data ------------------------------------------------------
idx = read(os.path.join(SITE, "index.html"))
m = re.search(r"window\.POSTS = (\[.*?\]);\s*</script>", idx, re.S)
if not m:
    errors.append("index.html has no window.POSTS inline data")
else:
    data = json.loads(m.group(1))
    if len(data) != 1987:
        errors.append(f"window.POSTS length {len(data)} != 1987")
    need = {"id", "ti", "au", "sc", "u", "d", "fl", "sf", "nf", "media",
            "th", "cc", "dl", "dm", "lk", "self"}
    missing_keys = {k for k in need if k not in data[0]}
    if missing_keys:
        errors.append(f"POSTS entries missing keys: {sorted(missing_keys)}")
    ids = [p["id"] for p in data]
    if len(set(ids)) != len(ids):
        errors.append("POSTS ids not unique")
    dl = sum(1 for p in data if p.get("dl"))
    print(f"index: {len(data)} posts, deleted-marked {dl}, with-media "
          f"{sum(1 for p in data if p.get('media'))}")
    for p in data:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", p["d"]):
            errors.append(f"post {p['id']} date not absolute: {p['d']!r}")
            break
    for p in data:
        if p["th"] and not os.path.exists(os.path.join(SITE, p["th"])):
            errors.append(f"post {p['id']} thumb missing: {p['th']}")
            break

# ---- assets referenced ------------------------------------------------------
for p in (os.path.join(SITE, "index.html"),
          os.path.join(SITE, "about.html")):
    h = read(p)
    for ref in re.findall(r'(?:src|href)="([^"]+)"', h):
        if ref.startswith(("http", "#", "data:")):
            continue
        if ref.endswith((".js", ".css")):
            if not os.path.exists(os.path.join(SITE, ref)):
                errors.append(f"missing asset {ref} in {p}")
for p in (os.path.join(SITE, "index.html"), os.path.join(SITE, "about.html")):
    if "fetch(" in read(p):
        errors.append(f"fetch() found in {p} (banned on file://)")

# ---- post pages (sample) ----------------------------------------------------
posts = sorted(os.listdir(os.path.join(SITE, "post")))
if len(posts) != 1987:
    errors.append(f"post pages count {len(posts)} != 1987")
sample = posts[::40] + posts[-3:]
excluded_posts = {"1vzchqi", "iey3u4", "ioqdkl", "ix4wpm", "jnkw33", "kvr2s9"}
for fn in sample:
    pid = fn[:-5]
    h = read(os.path.join(SITE, "post", fn))
    if "assets/i18n.js" not in h or "assets/style.css" not in h:
        errors.append(f"asset refs missing in {fn}")
    for ref in re.findall(r'(?:src|href)="((?:\.\./)?assets/[^"]+)"', h):
        cand = os.path.normpath(os.path.join(SITE, "post", ref))
        if not os.path.exists(cand):
            errors.append(f"broken local media ref in {fn}: {ref}")
    if pid in excluded_posts:
        # excluded videos must not be referenced anywhere in the page
        if re.search(r"v\.redd\.it/[a-z0-9]+", h):
            w = [ln for ln in h.splitlines() if "v.redd.it" in ln]
            if any(x for x in w if "media_unavailable" not in x and "reddit</a>" not in x):
                errors.append(f"excluded post {pid} video reference present")

# ---- media coverage ---------------------------------------------------------
midx = json.load(open(os.path.join(RAW, "media_index.json"), encoding="utf-8"))
ok = {v["local"] for v in midx.values()
      if v.get("status") == "ok" and v.get("local")}
removed = set(json.load(open(os.path.join(RAW, "removed_media.json"), encoding="utf-8"))
              .get("removed", []))
site_media = os.path.join(SITE, "assets", "media")
if os.path.isdir(site_media):
    got = {os.path.relpath(os.path.join(r, f), os.path.join(SITE, "assets"))
           .replace("\\", "/")
           for r, _, fs in os.walk(site_media) for f in fs}
    miss = (ok - removed) - got
    if miss:
        warnings.append(f"media ok-but-not-copied: {len(miss)} e.g. {sorted(miss)[:3]}")
    extra = got & removed
    if extra:
        errors.append(f"removed files still copied to site: {sorted(extra)}")

# ---- excluded video files must not exist anywhere under site/ --------------
for pid in excluded_posts:
    d = os.path.join(site_media, pid)
    if os.path.isdir(d) and os.listdir(d):
        errors.append(f"media dir for excluded post {pid} still has files: {os.listdir(d)}")

print()
print("errors:", len(errors))
for e in errors[:30]:
    print("  !", e)
print("warnings:", len(warnings))
for w in warnings[:10]:
    print("  ~", w)
if not errors and not warnings:
    print("site validation OK")
