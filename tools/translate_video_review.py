#!/usr/bin/env python3
"""Produce the trilingual video_review docs.

- video_review.md       English (default language, same convention as README.md)
- video_review_CN.md    Chinese: the human reviewer's original wording, kept
                        verbatim, plus a language-link line
- video_review_JA.md    Japanese

The per-entry notes (the reviewer's decisions) are translated by the lookup
tables below; every ID, URL, filename, title and number is copied verbatim
from the Chinese source. The Chinese file is also scrubbed of local proxy
details (replaced with the generic "under a network proxy environment"
wording) per the project docs policy.
"""
import io
import os
import re

ROOT = r"C:\DSED\rsa2026nov"
SRC_NAME = "video_review.md"  # run before renaming: this is the Chinese file

LANG_LINKS = "[中文](video_review_CN.md) | [English](video_review.md) | [日本語](video_review_JA.md)"

# ----------------------------------------------------------------Chinese fixes
CN_REPLACE = [
    ("代理（v2rayN 127.0.0.1:20808）恢复直连能力后按本清单执行：",
     "在网络代理环境下按本清单执行："),
]

# ------------------------------------------------------------------EN strings
EN = {
    "h1": "# r/rorochan_1999 Video Review List (mandatory halt point)",
    "generated": "Generated: 2026-11-08 17:26 UTC",
    "overview_h": "## Overview",
    "overview": [
        "- Posts containing video: **49**",
        "- Video entries (incl. videos inside galleries): **50** URLs",
        "- Actual video files downloaded locally: **0** (images.weserv.nl only",
        "  outputs images; v.redd.it videos could not be retrieved, see",
        "  raw/dead_links.json)",
        "- Preview thumbnails of video posts (small images downloaded): **17**",
    ],
    "principles_h": "## Disposition principles",
    "principles": [
        "Any actual video/audio file of the suicide livestream related to this",
        "incident must never enter the final deliverables. Due to network",
        "restrictions this archive contains **no video/audio files at all**;",
        "the entries below are only metadata of video posts and their preview",
        "thumbnails. After review, please decide:",
        "",
        "1. Whether the preview thumbnails (17 files in thumbnails/) stay in",
        "   the deliverables",
        "2. Whether any entry needs further removal from the site / data",
        "   package",
    ],
    "list_h": "## List",
    "title": "- Title: ",
    "author_date": lambda a, d: f"- Author: {a}　Date: {d}",
    "source": "- Video source (v.redd.it): ",
    "dur_res": lambda t, r: f"- Duration: {t}s　Resolution: {r}",
    "thumb_none": "- Preview thumbnail: none (not retrieved)",
    "thumb_local": "- Preview thumbnail (local): ",
    "status": "- Post status: ",
    "outcome_h": "## Execution outcome (added 2026-11-09)",
    "outcome": [
        "Executed against this list under a network proxy environment:",
        "",
        "- **Retry results**: 20 video files were retrieved successfully",
        "  (1vazetc, iee6uz, ipn8u3, ivluuy, j4pjiu, j7f0pa, ja8nry, jlz7dc,",
        "  jlz7q4, jn7ypf, jpy6gz, jtnupb, jynesa, kwygb5, nfpmeo, or0bxh,",
        "  or0cpw, qotnv5, r0v6c6, v71dzv), about 215 MB in total, all passing",
        "  the mp4 magic-byte check",
        "- **Excluded**: no video was downloaded for 1vzchqi, iey3u4, ioqdkl,",
        "  ix4wpm, jnkw33, kvr2s9; the local preview thumbnail of 1vzchqi was",
        "  also deleted from raw/media and excluded from every deliverable",
        "  (see raw/removed_media.json)",
        "- **Given up**: v1jeye given up as decided; the thumbnail is kept",
        "- **Still dead links**: 23 video entries were confirmed removed at",
        "  the source (403) after retries, including p14mbv (a mocking video",
        "  missed by the list generation and never individually reviewed;",
        "  not retrieved, source 403)",
    ],
    "appendix_h": "## Appendix: original URL list of all video entries (the video items of dead_links)",
    "followup_h": "## Follow-up (2026-11-11)",
    "followup": [
        "- The two videos v71dzv and or0cpw and their thumbnails were removed",
        "  from the deliverables due to potential copyright risk (the original",
        "  author / work is copyrighted); see the copyright_removed section",
        "  of raw/removed_media.json",
        "- The 26.3MB original image of 17sgdyz was losslessly compressed",
        "  (14.5MB) for deployment on the site",
    ],
}

# ------------------------------------------------------------------JA strings
JA = {
    "h1": "# r/rorochan_1999 動画審査リスト（必須停止ポイント）",
    "generated": "生成日時: 2026-11-08 17:26 UTC",
    "overview_h": "## 概要",
    "overview": [
        "- 動画を含む投稿数: **49**",
        "- 動画エントリ（ギャラリー内動画を含む）: **50** URL",
        "- ローカルにダウンロード済みの動画実ファイル: **0**（images.weserv.nl は",
        "  画像のみ出力し、v.redd.it 動画は取得不可。詳細は raw/dead_links.json）",
        "- 動画投稿のプレビュー縮小図（ダウンロード済み小画像）: **17**",
    ],
    "principles_h": "## 処分方針",
    "principles": [
        "本件に関する自殺配信の動画/音声実ファイルは、一切最終成果物に",
        "含めてはならない。ネットワーク制限のため本アーカイブには",
        "**動画/音声ファイルは一切含まれない**。以下のエントリは動画投稿の",
        "メタデータとそのプレビュー縮小図のみである。審査のうえ、以下を",
        "決定されたい:",
        "",
        "1. プレビュー縮小図（thumbnails/ 内の 17 ファイル）を成果物に",
        "   残すかどうか",
        "2. サイト / データパッケージからさらに除外すべきエントリが",
        "   あるかどうか",
    ],
    "list_h": "## リスト",
    "title": "- タイトル: ",
    "author_date": lambda a, d: f"- 投稿者: {a}　日付: {d}",
    "source": "- 動画ソース (v.redd.it): ",
    "dur_res": lambda t, r: f"- 再生時間: {t}s　解像度: {r}",
    "thumb_none": "- プレビュー縮小図: なし（取得できず）",
    "thumb_local": "- プレビュー縮小図（ローカル）: ",
    "status": "- 投稿ステータス: ",
    "outcome_h": "## 実行結果（2026-11-09 追記）",
    "outcome": [
        "ネットワークプロキシ環境下で本リストに従って実行:",
        "",
        "- **再取得結果**: 20 件の動画ファイルの取得に成功（1vazetc、",
        "  iee6uz、ipn8u3、ivluuy、j4pjiu、j7f0pa、ja8nry、jlz7dc、jlz7q4、",
        "  jn7ypf、jpy6gz、jtnupb、jynesa、kwygb5、nfpmeo、or0bxh、or0cpw、",
        "  qotnv5、r0v6c6、v71dzv）、合計約 215 MB、すべて mp4",
        "  マジックバイト検査に合格",
        "- **除外**: 1vzchqi、iey3u4、ioqdkl、ix4wpm、jnkw33、kvr2s9 の動画は",
        "  ダウンロードしなかった。1vzchqi のローカルプレビュー縮小図も",
        "  raw/media から削除し、いかなる成果物からも除外した",
        "  （raw/removed_media.json を参照）",
        "- **断念**: v1jeye は決定通り断念、縮小図は保持",
        "- **引き続きデッドリンク**: 23 件の動画エントリは再試行の結果、",
        "  ソース側で削除済み（403）と確認された。p14mbv（リスト生成時の",
        "  漏れで個別審査が未了の嘲笑系動画、ソース 403 で取得できず）を含む",
    ],
    "appendix_h": "## 附録: 全動画エントリの原本 URL リスト（dead_links の video 項）",
    "followup_h": "## 追記（2026-11-11）",
    "followup": [
        "- v71dzv、or0cpw の 2 つの動画とその縮小図は、著作権リスク",
        "  （原作者 / 原作品が著作権保護の対象）のため成果物から削除した。",
        "  raw/removed_media.json の copyright_removed 節を参照",
        "- 17sgdyz の 26.3MB 原画像を可逆圧縮（14.5MB）し、サイトの",
        "  デプロイに使用",
    ],
}

# -------------------------------------------------------per-entry notes (EN)
NOTE_EN = {
    "10j922b": "Post and video have both been removed; contains no harmful content.",
    "1vazetc": "A report on the Rorochan_1999 incident by a local TV station. Not harmful; the video file should be fetched again.",
    "1vzchqi": "The thumbnail is a black frame. No need to attempt to fetch the video again, because this video comes from a Famicom-era pixel porn game and the poster is an internet troll. Noted that the video file was removed after screening.",
    "iee6uz": "A clip from Rorochan_1999's pre-death livestream; she is playing the piano. Attempt to fetch the video file again.",
    "iey3u4": "The post was removed but the video file is still accessible; it is a clip of the suicide livestream. Noted that the video file was removed after screening.",
    "ioqdkl": "The post was removed but the video file is still accessible; it is a clip of the suicide livestream. Noted that the video file was removed after screening.",
    "ioqe4f": "The video file has been removed.",
    "ipib9o": "The video file has been removed.",
    "ipic4f": "The video file has been removed.",
    "ipn8u3": "Not harmful; it is someone drawing Rorochan_1999 as seen in the MV. Attempt to fetch the video file again.",
    "ivluuy": "The process of drawing a tribute artwork. Attempt to fetch the video file again.",
    "ix4wpm": "The post was removed by Reddit's Anti-Evil Operations team; it is the original suicide-livestream video. Marked as removed after human review.",
    "j4pjiu": "Someone is making her UTAU voice source. Fetch the original video again.",
    "j7f0pa": "Harmless.",
    "ja8nry": "Please fetch the video again.",
    "jac9xu": "The video file has been removed.",
    "jlz5yj": "The video file has been removed.",
    "jlz7dc": "The video file is still up.",
    "jlz7q4": "Both the video file and the post are still up.",
    "jn7ypf": "Harmless content.",
    "jnkw33": "The original suicide-livestream video. Marked as removed after human review.",
    "jpy6gz": "Harmless content.",
    "jtnupb": "Fetch the video again.",
    "jynesa": "Fetch the video again.",
    "k6xz9w": "The video has been removed.",
    "kvr2s9": "Contains footage of the suicide livestream. Marked as removed after human review.",
    "kwyedr": "The video file has been removed.",
    "kwygb5": "The video file is still up and can be fetched.",
    "l5sokw": "The video file has been removed.",
    "litc9m": "The video file has been removed.",
    "litl6w": "The video file has been removed.",
    "nfpmeo": "The video file is still up.",
    "oqzab4": "The video file has been removed.",
    "oqzbjs": "The video file has been removed.",
    "or005i": "The video file has been removed.",
    "or05bs": "The video file has been removed.",
    "or09x2": "The video file has been removed.",
    "or0bxh": "The video file is still up and can be fetched.",
    "or0cpw": "The video file is still up; it is a performance video of “さよなら人類”. May run into copyright issues.",
    "qoqknt": "The video file has been removed.",
    "qorwi8": "The video file has been removed.",
    "qotnv5": "The video file can be fetched.",
    "r0v6c6": "Both the video file and the post are still up and can be fetched.",
    "syd3p3": "The video file has been removed.",
    "ttrbvz": "The video file has been removed.",
    "v1jeye": "The browser reported “An error occurred while processing this media.” Gave up fetching and noted the situation.",
    "v71dzv": "The video file is still up; it is the original video of “るるちゃんの自殺配信”. May run into copyright issues.",
    "v7dvwi": "The video file has been removed.",
    "v9wqho": "The video file has been removed.",
}

# -------------------------------------------------------per-entry notes (JA)
NOTE_JA = {
    "10j922b": "投稿と動画はどちらも削除されており、有害な内容は含まれない。",
    "1vazetc": "地方テレビ局による Rorochan_1999 件の報道。有害ではなく、動画ファイルの再取得を試みるべき。",
    "1vzchqi": "縮小図は黒い画面。この動画はファミコン時代のドットポルノゲームに由来し、投稿者はネットトロールであることが判明したため、動画ファイルの再取得は不要。この動画ファイルは審査により除外された旨を明記。",
    "iee6uz": "Rorochan_1999 生前の配信の切り抜き。内容は彼女がピアノを弾いているもの。動画ファイルの再取得を試みる。",
    "iey3u4": "投稿は削除されたが動画ファイルはまだアクセス可能。自殺配信の切り抜き。この動画ファイルは審査により除外された旨を明記。",
    "ioqdkl": "投稿は削除されたが動画ファイルはまだアクセス可能。自殺配信の切り抜き。この動画ファイルは審査により除外された旨を明記。",
    "ioqe4f": "動画ファイルは削除済み。",
    "ipib9o": "動画ファイルは削除済み。",
    "ipic4f": "動画ファイルは削除済み。",
    "ipn8u3": "有害な内容は含まれず、MV に登場する Rorochan_1999 を描いている。動画ファイルの再取得を試みる。",
    "ivluuy": "追悼イラストの制作過程。動画ファイルの再取得を試みる。",
    "ix4wpm": "投稿は Reddit のアンチ悪運用チームにより削除。自殺配信の元動画。人による審査後に除外された旨を明記。",
    "j4pjiu": "彼女の UTAU 音源を制作している人物。元動画を再取得。",
    "j7f0pa": "無害。",
    "ja8nry": "動画を再取得すること。",
    "jac9xu": "動画ファイルは削除済み。",
    "jlz5yj": "動画ファイルは削除済み。",
    "jlz7dc": "動画ファイルはまだ存在する。",
    "jlz7q4": "動画ファイルも投稿もまだ存在する。",
    "jn7ypf": "無害な内容。",
    "jnkw33": "自殺配信の元動画。人による審査により除外された旨をマーク。",
    "jpy6gz": "無害な内容。",
    "jtnupb": "動画を再取得。",
    "jynesa": "動画を再取得。",
    "k6xz9w": "動画は削除済み。",
    "kvr2s9": "自殺配信の断片を含む。人による審査により除外された旨をマーク。",
    "kwyedr": "動画ファイルは削除済み。",
    "kwygb5": "動画ファイルはまだ存在し、取得可能。",
    "l5sokw": "動画ファイルは削除済み。",
    "litc9m": "動画ファイルは削除済み。",
    "litl6w": "動画ファイルは削除済み。",
    "nfpmeo": "動画ファイルはまだ存在する。",
    "oqzab4": "動画ファイルは削除済み。",
    "oqzbjs": "動画ファイルは削除済み。",
    "or005i": "動画ファイルは削除済み。",
    "or05bs": "動画ファイルは削除済み。",
    "or09x2": "動画ファイルは削除済み。",
    "or0bxh": "動画ファイルはまだ存在し、取得可能。",
    "or0cpw": "動画ファイルはまだ存在する。《さよなら人類》の演奏動画。著作権の問題が生じる可能性あり。",
    "qoqknt": "動画ファイルは削除済み。",
    "qorwi8": "動画ファイルは削除済み。",
    "qotnv5": "動画ファイルは取得可能。",
    "r0v6c6": "動画ファイルも投稿もまだ存在し、取得可能。",
    "syd3p3": "動画ファイルは削除済み。",
    "ttrbvz": "動画ファイルは削除済み。",
    "v1jeye": "ブラウザが「このメディアの処理中にエラーが発生しました」と報告。取得を断念し、その旨を明記。",
    "v71dzv": "動画ファイルはまだ存在する。《るるちゃんの自殺配信》の元動画。著作権の問題が生じる可能性あり。",
    "v7dvwi": "動画ファイルは削除済み。",
    "v9wqho": "動画ファイルは削除済み。",
}

# ---------------------------------------------------------Chinese entry notes
# (verbatim from the source, kept to sanity-check that every entry is covered)
NOTE_CN = {
    "10j922b": "原帖和视频已被删除，不含有害内容",
    "1vazetc": "系当地电视台对 Rorochan_1999 事件的报道，不含有害内容，应尝试再次抓取视频文件",
    "1vzchqi": "缩略图为黑屏。无需再次试图抓取视频文件，因为我发现这个视频来自一个红白机年代的像素色情游戏，发帖的人是个网络巨魔。注明该视频文件已在筛选后被移除。",
    "iee6uz": "来自 Rorochan_1999 生前直播的切片，内容是她在弹钢琴。尝试再次抓取视频文件。",
    "iey3u4": "帖子已被删除，视频文件仍然可以访问，是自杀直播的切片。注明该视频文件已在筛选后被移除。",
    "ioqdkl": "帖子已被删除，视频文件仍然可以访问，是自杀直播的切片。注明该视频文件已在筛选后被移除。",
    "ioqe4f": "视频文件已被删除。",
    "ipib9o": "视频文件已被删除。",
    "ipic4f": "视频文件已被删除。",
    "ipn8u3": "不含无害内容，是有人在画 MV 里的 Rorochan_1999。尝试再次抓取视频文件。",
    "ivluuy": "致敬画作的绘画过程。尝试再次抓取视频文件。",
    "ix4wpm": "帖子已被 Reddit 反邪恶运营团队移除，是自杀直播原视频。标注该视频已在人工筛选后被移除。",
    "j4pjiu": "有人在做她的 UTAU 音源。再次抓取原视频。",
    "j7f0pa": "无害。",
    "ja8nry": "请再次抓取视频。",
    "jac9xu": "视频文件已被删除。",
    "jlz5yj": "视频文件已被删除。",
    "jlz7dc": "视频文件还在。",
    "jlz7q4": "视频文件和帖子都在。",
    "jn7ypf": "无害内容。",
    "jnkw33": "自杀直播原视频。标记为已在人工筛选中被删除。",
    "jpy6gz": "无害内容。",
    "jtnupb": "再次抓取视频。",
    "jynesa": "再次抓取视频。",
    "k6xz9w": "视频已被删除。",
    "kvr2s9": "包含自杀直播片段。标记为已在人工筛选中被删除。",
    "kwyedr": "视频文件已被删除。",
    "kwygb5": "视频文件还在，可以抓取。",
    "l5sokw": "视频文件已被删除。",
    "litc9m": "视频文件已被删除。",
    "litl6w": "视频文件已被删除。",
    "nfpmeo": "视频文件还在。",
    "oqzab4": "视频文件已被删除。",
    "oqzbjs": "视频文件已被删除。",
    "or005i": "视频文件已被删除。",
    "or05bs": "视频文件已被删除。",
    "or09x2": "视频文件已被删除。",
    "or0bxh": "视频文件还在，可以抓取。",
    "or0cpw": "视频文件还在，《さよなら人類》的演奏视频。可能会遇到版权问题。",
    "qoqknt": "视频文件已被删除。",
    "qorwi8": "视频文件已被删除。",
    "qotnv5": "视频文件可以抓取。",
    "r0v6c6": "视频文件和帖子都在，可以抓取。",
    "syd3p3": "视频文件已被删除。",
    "ttrbvz": "视频文件已被删除。",
    "v1jeye": "浏览器报错“处理此媒体时出错。”放弃抓取并注明情况。",
    "v71dzv": "视频文件还在。《るるちゃんの自殺配信》的原视频。可能会遇到版权问题。",
    "v7dvwi": "视频文件已被删除。",
    "v9wqho": "视频文件已被删除。",
}


def read_lines():
    with io.open(os.path.join(ROOT, SRC_NAME), "r", encoding="utf-8") as f:
        return f.read().split("\n")


def write_lines(name, lines):
    with io.open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip("\n") + "\n")


def split_sections(lines):
    """Return (head_lines, entries, appendix_lines) where entries is a list of
    (post_id, block_lines). The list section runs from '## 清单' to
    '## 执行结果'."""
    out = {"head": [], "entries": [], "appendix": []}
    mode = "head"
    cur = None
    for ln in lines:
        if ln.startswith("## 清单"):
            mode = "list"
            out["head"].append(ln)
            continue
        if ln.startswith("## 执行结果"):
            mode = "appendix"
            if cur:
                out["entries"].append(cur)
                cur = None
            out["appendix"].append(ln)
            continue
        if mode == "list" and ln.startswith("### "):
            if cur:
                out["entries"].append(cur)
            cur = [ln[4:].strip(), []]
            continue
        if mode == "list" and cur is not None:
            cur[1].append(ln)
        elif mode == "head":
            out["head"].append(ln)
        else:
            out["appendix"].append(ln)
    if cur:
        out["entries"].append(cur)
    return out


def render_entry(pid, block, L, notes):
    out = [f"### {pid}"]
    note_done = False
    for ln in block:
        if ln.startswith("- 标题："):
            out.append(L["title"] + ln[len("- 标题："):])
        elif ln.startswith("- 作者："):
            m = re.match(r"- 作者：(.+?)　日期：(.+)$", ln)
            if m:
                out.append(L["author_date"](m.group(1), m.group(2)))
            else:
                out.append(ln)
        elif ln.startswith("- permalink："):
            out.append("- permalink: " + ln[len("- permalink："):])
        elif ln.startswith("- 视频源（v.redd.it）："):
            out.append(L["source"] + ln[len("- 视频源（v.redd.it）："):])
        elif ln.startswith("- 时长："):
            m = re.match(r"- 时长：(\d+)s　分辨率：(\d+x\d+)$", ln)
            if m:
                out.append(L["dur_res"](m.group(1), m.group(2)))
            else:
                out.append(ln)
        elif ln.startswith("- 预览缩略图：无"):
            out.append(L["thumb_none"])
        elif ln.startswith("- 预览缩略图（本地）："):
            out.append(L["thumb_local"] + ln[len("- 预览缩略图（本地）："):])
        elif ln.startswith("- 帖子状态："):
            out.append(L["status"] + ln[len("- 帖子状态："):])
        elif ln.strip() == "":
            out.append(ln)
        else:
            # the reviewer's note bullet
            if not note_done:
                note_done = True
                out.append(f"- {notes[pid]}")
    return out


def render_head(L):
    o = [L["h1"], "", LANG_LINKS, "", L["generated"], "", L["overview_h"], ""]
    o += L["overview"]
    o += ["", L["principles_h"], ""]
    o += L["principles"]
    o += ["", L["list_h"], ""]
    return o


def render_appendix(lines, L):
    """the source's appendix section (执行结果 / 附 / 后续), translated"""
    # find boundaries by markers in the source order
    src = "\n".join(lines)
    parts = re.split(r"(## 执行结果（2026-11-09 补记）\n|## 附：所有视频条目的原始 URL 列表（dead_links 中的 video 项）\n|## 后续（2026-11-11）\n)",
                     src)
    # parts: [pre, marker, body, marker, body, marker, body]
    markers = re.findall(r"(## 执行结果（2026-11-09 补记）\n|## 附：所有视频条目的原始 URL 列表（dead_links 中的 video 项）\n|## 后续（2026-11-11）\n)", src)
    bodies = re.split(r"## 执行结果（2026-11-09 补记）\n|## 附：所有视频条目的原始 URL 列表（dead_links 中的 video 项）\n|## 后续（2026-11-11）\n", src)[1:]
    out = [L["outcome_h"], ""]
    out += L["outcome"]
    out += ["", L["appendix_h"], ""]
    # the URL list body is language-neutral: keep verbatim
    url_body = bodies[1] if len(bodies) > 1 else ""
    out += [ln for ln in url_body.split("\n") if ln.strip()]
    out += ["", L["followup_h"], ""]
    out += L["followup"]
    return out


def main():
    lines = read_lines()
    # Chinese file: apply fixes, insert language links after the H1
    cn = []
    for ln in lines:
        for a, b in CN_REPLACE:
            ln = ln.replace(a, b)
        cn.append(ln)
    if LANG_LINKS not in cn:
        cn.insert(1, "")
        cn.insert(2, LANG_LINKS)
    write_lines("video_review_CN.md", cn)
    # rename task: the Chinese original becomes video_review_CN.md; we keep
    # video_review.md (English) as the default-language file.
    sec = split_sections(lines)

    missing_en = [pid for pid, _ in sec["entries"] if pid not in NOTE_EN]
    missing_ja = [pid for pid, _ in sec["entries"] if pid not in NOTE_JA]
    # sanity: every Chinese note in the file matches our copy
    mismatched = []
    for pid, block in sec["entries"]:
        blanks = [ln for ln in block if ln.startswith("- ")
                  and not ln.startswith(("- 标题：", "- 作者：", "- permalink：",
                                         "- 视频源", "- 时长：", "- 预览缩略图",
                                         "- 帖子状态：")) and ln.strip()]
        for b in blanks:
            cand = b[2:].strip()
            if pid in NOTE_CN and cand != NOTE_CN[pid]:
                mismatched.append((pid, cand))
    if missing_en or missing_ja or mismatched:
        print("!! missing EN:", missing_en)
        print("!! missing JA:", missing_ja)
        print("!! mismatched CN notes:", mismatched)
        raise SystemExit(1)
    print("entries covered:", len(sec["entries"]))

    en = render_head(EN)
    for pid, block in sec["entries"]:
        en += render_entry(pid, block, EN, NOTE_EN)
        en.append("")
    en += render_appendix(sec["appendix"], EN)
    write_lines("video_review.md", en)

    ja = render_head(JA)
    for pid, block in sec["entries"]:
        ja += render_entry(pid, block, JA, NOTE_JA)
        ja.append("")
    ja += render_appendix(sec["appendix"], JA)
    write_lines("video_review_JA.md", ja)
    print("wrote video_review.md (EN), video_review_CN.md, video_review_JA.md")


if __name__ == "__main__":
    main()
