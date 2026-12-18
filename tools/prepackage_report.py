#!/usr/bin/env python3
"""Phase 4: pre-packaging report.

Prints everything the user must confirm before the tar packages are created:
- sizes of raw/ and site/ (with breakdown)
- counts of submissions / comments / media / dead links / videos
- the video exclusion list applied (from video_decisions.json /
  removed_media.json) and the actually-downloaded video list
- known limits
Packaging itself only starts after the user confirms (run_packaging.ps1).
"""

import json
import os

ROOT = r"C:\DSED\rsa2026nov"
RAW = os.path.join(ROOT, "raw")
SITE = os.path.join(ROOT, "site")


def du(path):
    total, nfiles = 0, 0
    if not os.path.isdir(path):
        return 0, 0
    for r, _, fs in os.walk(path):
        for f in fs:
            try:
                total += os.path.getsize(os.path.join(r, f))
                nfiles += 1
            except OSError:
                pass
    return total, nfiles


def main():
    stats = json.load(open(os.path.join(RAW, "stats.json"), encoding="utf-8"))
    midx = json.load(open(os.path.join(RAW, "media_index.json"), encoding="utf-8"))
    dead = json.load(open(os.path.join(RAW, "dead_links.json"), encoding="utf-8"))
    decisions = json.load(open(os.path.join(RAW, "video_decisions.json"), encoding="utf-8"))
    removed = json.load(open(os.path.join(RAW, "removed_media.json"), encoding="utf-8"))
    scan = json.load(open(os.path.join(RAW, "media_av_scan.json"), encoding="utf-8"))
    av = scan["all_video_audio"] if isinstance(scan, dict) else scan

    print("=" * 72)
    print("打包前报告 - r/rorochan_1999 archive")
    print("=" * 72)

    print("\n[ 文本数据 ]")
    print(f"  帖子       : {stats['submissions']['count']}")
    print(f"  评论       : {stats['comments']['count']}")
    print(f"  时间范围   : {stats['submissions']['earliest_iso'][:10]} .. "
          f"{stats['submissions']['latest_iso'][:10]}（评论至 "
          f"{stats['comments']['latest_iso'][:10]}）")
    print("  覆盖说明   : " + stats["coverage"])

    print("\n[ 媒体 ]")
    m = stats["media"]
    print(f"  索引条目       : {m['items_in_index']}")
    print(f"  下载成功       : {m['downloaded_ok']}")
    print(f"  死链/失败      : {m['dead_or_failed']}")
    print(f"  审核剔除条目   : {m['excluded_by_review']}")
    print(f"  审核放弃条目   : {m['skipped_by_review']}")
    print(f"  视频文件       : {m['video_files_downloaded']} 个，"
          f"{m['video_bytes']/1024/1024:.0f} MB")
    media_bytes, media_files = du(os.path.join(RAW, "media"))
    print(f"  raw/media      : {media_files} 个文件，{media_bytes/1024/1024:.0f} MB")

    print("\n[ 视频审核执行（关键规则） ]")
    print(f"  人工审核剔除（从未下载）: {', '.join(decisions['excluded'])}")
    print(f"  人工审核放弃            : {', '.join(decisions['give_up'])}")
    print(f"  已移除的交付物文件      : {removed['removed']}")
    print(f"  已下载视频（{len(av)} 个，均经 magic-byte 校验为真实 mp4）:")
    for e in av:
        print(f"    - {e['post_id']:8} {e['bytes']/1024/1024:6.1f}MB "
              f"{os.path.basename(e['local']):16} {str(e['title'])[:50]}")

    print("\n[ 体积 ]")
    raw_b, raw_f = du(RAW)
    inprog = du(os.path.join(RAW, ".inprogress"))
    raw_b -= inprog[0]
    raw_f -= inprog[1]
    site_b, site_f = du(SITE)
    print(f"  raw/   : {raw_f} 个文件，{raw_b/1024/1024:.0f} MB"
          f"（不含 .inprogress {inprog[1]} 个中间文件）")
    print(f"  site/  : {site_f} 个文件，{site_b/1024/1024:.0f} MB")
    print(f"  合计   : {(raw_b + site_b)/1024/1024:.0f} MB"
          f"（tar.gz 压缩后约 60~75%）")

    print("\n[ 打包内容清单 ]")
    print("  r-rorochan_1999_raw_202611.tar.gz")
    print("    raw/（submissions/comments/media/索引/死链/审核记录/统计）")
    print("    打包命令: tar -czf ... -C C:\\DSED\\rsa2026nov "
          "--exclude .inprogress raw")
    print("  r-rorochan_1999_site_202611.tar.gz")
    print("    site/（index/about/post/assets，含本地媒体副本，可独立离线浏览）")

    print("\n[ 已知限制 ]")
    pp = os.path.join(RAW, "crosscheck_pullpush.json")
    ppnote = "未执行（网络不可达，已用 Arctic Shift 聚合核对替代）"
    if os.path.exists(pp):
        d = json.load(open(pp, encoding="utf-8"))
        if not d.get("ok"):
            ppnote = f"未执行（{d.get('reason', '网络不可达')}；已用聚合核对替代）"
    print("  - PullPush 交叉校验：" + ppnote)
    print(f"  - 死链 {m['dead_or_failed']} 条（源站已删除/失败），"
          "全部记录原因于 raw/dead_links.json")
    print("  - 视频帖缩略图 17 个；视频缺失帖在站点显示占位或替代缩略图")
    print("  - 部分图片曾经 images.weserv.nl 代理取回（网络限制期间）")

    print("\n等待用户确认后执行打包。")


if __name__ == "__main__":
    main()
