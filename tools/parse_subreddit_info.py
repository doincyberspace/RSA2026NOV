#!/usr/bin/env python3
"""Parse the r/rorochan_1999 rules text (verbatim, as supplied by the user)
into raw/subreddit_info.json for the subreddit info page. Original text is
preserved exactly; only structure is added."""
import io
import json
import os
import re

SRC = r"C:\Users\DOIN\Desktop\r-rorochan_1999-rules.txt"
DST = r"C:\DSED\rsa2026nov\raw\subreddit_info.json"

with io.open(SRC, "r", encoding="utf-8") as f:
    raw = f.read()
lines = [l.rstrip("\r") for l in raw.split("\n")]

display = lines[0].strip()
description = lines[1].strip()
created = lines[2].strip()

rules = []
i = 5  # skip the "r/Rorochan_1999 规则" header line
cur = None
while i < len(lines):
    l = lines[i].strip()
    if re.fullmatch(r"\d{1,2}", l):
        if cur:
            rules.append(cur)
        cur = {"n": int(l), "title": "", "paragraphs": []}
        i += 1
        continue
    if l == "版主":
        if cur:
            rules.append(cur)
            cur = None
        i += 1
        break
    if cur is not None:
        if not cur["title"]:
            if l:
                cur["title"] = l
        elif l:
            cur["paragraphs"].append(l)
    i += 1

mods = []
avatar_url = ""
while i < len(lines):
    l = lines[i].strip()
    m = re.match(r"头像（方形.*?）：(\S+)", l)
    if m:
        avatar_url = m.group(1)
    m = re.match(r"\[u/([^\]]+)\]\((https?://[^\)]+)\)", l)
    if m:
        mods.append({"name": "u/" + m.group(1), "url": m.group(2),
                     "note": ""})
        # the trailing line after the link is a short note (display name/flair)
        if i + 1 < len(lines) and lines[i + 1].strip() and \
                not re.match(r"\[u/|^头像", lines[i + 1].strip()):
            mods[-1]["note"] = lines[i + 1].strip()
            i += 1
    i += 1

data = {
    "display_name": display,
    "description": description,
    "created_note": created,
    "rules": rules,
    "moderators": mods,
    "avatar_url": avatar_url,
    "source": "rules page text supplied verbatim by the project owner, 2026-11",
}
with io.open(DST, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print("rules parsed:", len(rules), "| mods:", len(mods))
for r in rules:
    print(f"  {r['n']}. {r['title']} ({len(r['paragraphs'])} paragraphs)")
for m in mods:
    print("  mod:", m["name"], m["url"], "| note:", m["note"])
print("avatar:", avatar_url[:80])
