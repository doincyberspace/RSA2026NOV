#!/usr/bin/env python3
"""Assemble the video-review package for the mandatory halt point.

Writes C:/DSED/rsa2026nov/video_review/:
  video_review.md    every video-related post: id, title, author, date,
                     original URL, retrieval status, thumbnail path
  thumbnails/        preview thumbnails downloaded for video posts
"""
import json
import os
import shutil
import time

ROOT = r"C:\DSED\rsa2026nov"
RAW = os.path.join(ROOT, "raw")
REVIEW = os.path.join(ROOT, "video_review")

subs = json.load(open(os.path.join(RAW, "submissions.json"), encoding="utf-8"))
midx = json.load(open(os.path.join(RAW, "media_index.json"), encoding="utf-8"))
dead = json.load(open(os.path.join(RAW, "dead_links.json"), encoding="utf-8"))

video_urls = {d["url"] for d in dead if d.get("kind") == "video"}

posts = {}
for s in subs:
    sid = s["id"]
    if s.get("is_video"):
        posts[sid] = s
    if s.get("is_gallery") and s.get("gallery_data"):
        meta = s.get("media_metadata") or {}
        for it in s["gallery_data"]["items"]:
            m = meta.get(it.get("media_id") or "")
            if m and m.get("e") == "RedditVideo":
                posts[sid] = s

thumbs = {}
for url, info in midx.items():
    if info.get("status") == "ok" and info.get("post_id") in posts \
            and info.get("source") == "thumbnail":
        thumbs.setdefault(info["post_id"], []).append((url, info))

os.makedirs(os.path.join(REVIEW, "thumbnails"), exist_ok=True)

lines = []
lines.append("# r/rorochan_1999 视频审查清单（强制暂停点）")
lines.append("")
lines.append(f"生成时间：{time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}")
lines.append("")
lines.append("## 总览")
lines.append("")
lines.append(f"- 含视频的帖子数：**{len(posts)}**")
lines.append(f"- 视频条目（含画廊内视频）：**{len(video_urls)}** 个 URL")
lines.append(f"- 视频实文件已下载到本地：**0**（images.weserv.nl 仅输出图片，")
lines.append("  无法取回 v.redd.it 视频；详见 raw/dead_links.json）")
lines.append(f"- 视频帖预览缩略图（已下载小图）：**{sum(len(v) for v in thumbs.values())}**")
lines.append("")
lines.append("## 处置原则")
lines.append("")
lines.append("本事件相关的自杀直播视频/音频实文件一律不得进入最终交付物。")
lines.append("因网络限制，本存档实际**不含任何视频/音频文件**；下列条目仅是")
lines.append("视频帖的元数据与其预览缩略图。审阅后请决定：")
lines.append("")
lines.append(("1. 预览缩略图（thumbnails/ 内 {n} 个文件）是否保留在交付物中"
              .replace("{n}", str(sum(len(v) for v in thumbs.values())))))
lines.append("2. 是否需要从站点/数据包中进一步移除任何条目")
lines.append("")
lines.append("## 清单")
lines.append("")
for sid in sorted(posts):
    s = posts[sid]
    t = time.strftime("%Y-%m-%d", time.gmtime(s.get("created_utc") or 0))
    title = s.get("title") or "(no title)"
    author = s.get("author") or "[deleted]"
    perm = "https://www.reddit.com" + (s.get("permalink") or "")
    vids = [d for d in dead if d.get("post_id") == sid and d.get("kind") == "video"]
    lines.append(f"### {sid}")
    lines.append("")
    lines.append(f"- 标题：{title}")
    lines.append(f"- 作者：{author}　日期：{t}")
    lines.append(f"- permalink：{perm}")
    if s.get("is_video"):
        rv = (s.get("media") or {}).get("reddit_video") or {}
        lines.append(f"- 视频源（v.redd.it）：{rv.get('fallback_url') or s.get('url')}")
        if rv.get("duration"):
            lines.append(f"- 时长：{rv.get('duration')}s　分辨率：{rv.get('width')}x{rv.get('height')}")
    for d in vids:
        if d["url"] not in [x.get("url") for x in (vids[:0])]:
            pass
    gvids = [v for v in vids if "gallery" in str(v.get("source"))]
    if s.get("is_gallery") and gvids:
        lines.append(f"- 画廊内视频条目：{len(gvids)} 个（{', '.join(d['url'] for d in gvids[:3])}{'…' if len(gvids) > 3 else ''})")
    th = thumbs.get(sid) or []
    if th:
        for url, info in th:
            dst = os.path.join(REVIEW, "thumbnails", sid + "_" + os.path.basename(info["local"]))
            shutil.copy2(os.path.join(RAW, info["local"]), dst)
            lines.append(f"- 预览缩略图（本地）：thumbnails/{os.path.basename(dst)}")
    else:
        lines.append("- 预览缩略图：无（未取到）")
    dl = s.get("removed_by_category")
    if dl:
        lines.append(f"- 帖子状态：{dl}")
    lines.append("")

lines.append("## 附：所有视频条目的原始 URL 列表（dead_links 中的 video 项）")
lines.append("")
for d in sorted(dead, key=lambda x: (x.get("post_id") or "")):
    if d.get("kind") == "video":
        lines.append(f"- {d.get('post_id')} | {d['url']} | {d.get('note', '')}")

with open(os.path.join(REVIEW, "video_review.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("video_review.md written:", os.path.join(REVIEW, "video_review.md"))
print("thumbnails copied:", sum(len(v) for v in thumbs.values()))
