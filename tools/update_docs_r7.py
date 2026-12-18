#!/usr/bin/env python3
"""Round 7 docs: subreddit page fix (rel path), date format, video_review
trilingual docs, doc reference updates."""
import io
import os

ROOT = r"C:\DSED\rsa2026nov"

# (old, new) replacements
README_FIX = [
    # stale folder-style references -> trilingual file names
    ("`video_review/video_review.md`", "`video_review_CN.md`（中文，人工审核原文）/`video_review.md`（英译）/`video_review_JA.md`（日译）"),
    ("`video_review/video_review.md`", "`video_review.md`"),
]

edits = {
    "README_CN.md": [
        ("└── video_review.md                视频人工审核决定记录（过程留档）",
         "├── video_review.md                视频人工审核清单（英译版，共有）\n├── video_review_CN.md             视频人工审核清单（中文原文）\n├── video_review_JA.md             视频人工审核清单（日译版）\n└── README.md / README_CN.md ...   其余文档（同上轮）"),
        ("经逐条人工审核（`video_review/video_review.md`）",
         "经逐条人工审核（`video_review_CN.md`，英文版 `video_review.md`、日文版 `video_review_JA.md`）"),
    ],
    "README.md": [
        ("└── video_review.md               human video-review decisions (kept on record)",
         "├── video_review.md               video review list (English translation)\n├── video_review_CN.md             video review list (Chinese original)\n├── video_review_JA.md             video review list (Japanese translation)\n└── UPDATE.md / UPDATE_CN.md ...   other docs (as before)"),
        ("(`video_review/video_review.md`). The six entries flagged for removal",
         "(`video_review_CN.md`, with English and Japanese translations `video_review.md` / `video_review_JA.md`). The six entries flagged for removal"),
    ],
    "README_JA.md": [
        ("└── video_review.md               動画審査の決定記録（記録資料）",
         "├── video_review.md               動画審査リスト（英訳版）\n├── video_review_CN.md             動画審査リスト（中文原文）\n├── video_review_JA.md             動画審査リスト（日本語訳）\n└── UPDATE.md / UPDATE_CN.md ...   その他ドキュメント（前輪までと同じ）"),
        ("1 本ずつ人による審査を行い（`video_review/video_review.md`）、除外を",
         "1 本ずつ人による審査を行い（`video_review_CN.md`、英訳 `video_review.md`・日訳 `video_review_JA.md`）、除外を"),
    ],
}

UPDATES = {
    "UPDATE_CN.md": """

## 第 7 轮（2026-11-11）：subreddit 页修复、日期改写、video_review 三语化

### 完成

- **修复 subreddit.html 全白崩溃**：生成时该页错误使用了 `post/` 子目录页面
  的相对前缀 `../assets/...`，而它位于 `site/` 根，Chrome 按规范解析到
  不存在的 `C:/DSED/.../assets/`，CSS/JS/头像全部 404。改为根级相对路径
  `assets/...` 后样式恢复
- **创建时间改写**：版块信息页的"创建于 2020年4月24日"按用户要求改为
  ISO 格式 `2020-04-24`（规则正文保留原文不变）
- **video_review.md 三语化**：`video_review_CN.md`（中文，人工审核原文，
  仅加语言链接并把代理细节改为"在网络代理环境下"）；`video_review.md`
  改为英文译本（默认语言，与 README 命名一致）；新增 `video_review_JA.md`
  日文译本。全部 49 条目逐条翻译审核决定，ID/URL/文件名/标题/数值原样保留
- **文档引用更新**：README 三语中残留的 `video_review/video_review.md`
  旧路径改为三语文件名
""",
    "UPDATE.md": """

## Round 7 (2026-11-11): subreddit page fix, date reformat, video_review trilingual

### Done

- **Fixed the all-white subreddit.html crash**: the page had been generated
  with the `../assets/...` prefix used by pages in `post/`, but it lives at
  the `site/` root, so Chrome resolved the links to a nonexistent
  `C:/DSED/.../assets/` and the CSS/JS/avatar all 404'd. Switched to the
  root-level `assets/...` paths and the styles came back
- **Creation date reformat**: "创建于 2020年4月24日" on the subreddit info
  page replaced with the ISO format `2020-04-24` at the user's request
  (the rules text stays verbatim)
- **video_review.md trilingual**: `video_review_CN.md` (the Chinese
  original of the human review, only gaining a language-link line and the
  generic "under a network proxy environment" wording in place of local
  proxy details); `video_review.md` is now the English translation (default
  language, matching the README naming); added `video_review_JA.md` in
  Japanese. All 49 per-entry review decisions were translated; IDs, URLs,
  filenames, titles and numbers were kept verbatim
- **Doc references**: stale `video_review/video_review.md` paths in the
  trilingual READMEs replaced with the three file names
""",
    "UPDATE_JA.md": """

## 第 7 ラウンド（2026-11-11）: subreddit ページ修正、日付表記変更、video_review 三言語化

### 完了

- **subreddit.html の真っ白崩壊を修正**: `post/` 内ページ用の相対接頭辞
  `../assets/...` を誤って使用していたが、このページは `site/` ルートに
  あるため、Chrome は存在しない `C:/DSED/.../assets/` に解決し、
  CSS/JS/アバターがすべて 404 になっていた。ルート相対パス `assets/...` に
  修正しスタイルが復元
- **作成日付の表記変更**: サブレディット情報ページの「创建于 2020年4月24日」を
  ユーザー指示により ISO 形式 `2020-04-24` に変更（ルール本文は原文維持）
- **video_review.md の三言語化**: `video_review_CN.md`（中国語、人による
  審査原文。言語リンクの追加と、プロキシ詳細を「ネットワークプロキシ環境下」
  の表記に置換したのみ）；`video_review.md` は英訳版（デフォルト言語、
  README の命名規則に合わせる）に差し替え；`video_review_JA.md` の日本語訳
  を新設。全 49 エントリの審査結論を翻訳し、ID/URL/ファイル名/タイトル/
  数値は原本のまま維持
- **ドキュメント参照の更新**: 三言語 README に残っていた
  `video_review/video_review.md` の旧パスを三つのファイル名に更新
""",
}


def patch(path, edits_list):
    with io.open(path, "r", encoding="utf-8") as f:
        t = f.read()
    applied = 0
    for a, b in edits_list:
        if a in t:
            t = t.replace(a, b)
            applied += 1
        else:
            print(f"  !! not found in {os.path.basename(path)}: {a[:60]!r}")
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(t)
    return applied


for fn, ed in edits.items():
    n = patch(os.path.join(ROOT, fn), ed)
    print(f"README {fn}: {n}/{len(ed)}")

for fn, text in UPDATES.items():
    p = os.path.join(ROOT, fn)
    with io.open(p, "r", encoding="utf-8") as f:
        t = f.read()
    marker = {"UPDATE_CN.md": "第 7 轮", "UPDATE.md": "Round 7",
              "UPDATE_JA.md": "第 7 ラウンド"}[fn]
    if marker in t:
        print(f"UPDATE {fn}: already present, skipped")
        continue
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(t.rstrip("\n") + text)
    print(f"UPDATE {fn}: appended")
