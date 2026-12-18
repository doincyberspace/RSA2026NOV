#!/usr/bin/env python3
"""Update docs for round 5: 17sgdyz PNG compression, v71dzv/or0cpw copyright
removal, paged/waterfall view for posts and comments, repackaging."""
import io
import os

ROOT = r"C:\DSED\rsa2026nov"

# ---------------- README volume tables ----------------
READMES = {
    "README_CN.md": [
        ("| 媒体文件（本地存档成功）    | 1,324 个（约 520 MB，含 20 个视频） |",
         "| 媒体文件（本地存档成功）    | 1,320 个（约 420 MB，含 18 个视频） |"),
        ("| 死链 / 未能获取       | 212 条（全部记录原因）              |",
         "| 死链 / 未能获取       | 224 条（全部记录原因）              |"),
        ("- 已获取的 20 个视频均为人工审核判定为无害的纪念、翻唱、绘画过程等内容；另有 23 个视频经重试确认为源站已删除（死链），1 个按审核决定放弃抓取（源站媒体损坏）",
         "- 已获取的 18 个视频均为人工审核判定为无害的纪念、翻唱、绘画过程等内容；另有 23 个视频经重试确认为源站已删除（死链），1 个按审核决定放弃抓取（源站媒体损坏）；另因潜在版权风险移除 2 个视频（v71dzv、or0cpw）及其缩略图（原帖作者翻奏/转载的受版权保护作品）"),
        ("- **搜索**：按标题 / 正文 / 作者关键词过滤，大小写不敏感",
         "- **分页 / 瀑布流**：主页与帖子页评论均可切换分页（每页 25 条）与无限滚动瀑布流，设置保存在浏览器 localStorage\n- **搜索**：按标题 / 正文 / 作者关键词过滤，大小写不敏感"),
        ("2. 部分媒体为死链（源站已删除）：212 条，逐条记录于 `dead_links.json`",
         "2. 部分媒体为死链或被剔除（源站已删除 / 审核剔除 / 版权移除）：224 条，逐条记录于 `dead_links.json`"),
        ("│   ├── media_av_review.txt       人工审查用清单",
         "│   ├── media_av_review.txt       人工审查用清单\n│   ├── media_compressed/         部署用压缩副本（原始文件保留在 media/）\n│   ├── media_substitutes.json    站点部署用的媒体替换映射"),
    ],
    "README.md": [
        ("| Media files archived locally | 1,324 (~520 MB, including 20 videos) |",
         "| Media files archived locally | 1,320 (~420 MB, including 18 videos) |"),
        ("| Dead links / unretrievable | 212 (each with its reason recorded) |",
         "| Dead links / unretrievable | 224 (each with its reason recorded) |"),
        ("- The 20 archived videos were all judged harmless by human review (memorials,\n  song covers, drawing processes, etc.). Another 23 videos were confirmed\n  deleted from the source after retrial (dead links), and one was given up per\n  review decision (source media corrupt)",
         "- The 18 archived videos were all judged harmless by human review (memorials,\n  song covers, drawing processes, etc.). Another 23 videos were confirmed\n  deleted from the source after retrial (dead links), one was given up per\n  review decision (source media corrupt), and 2 (v71dzv, or0cpw) were later\n  removed with their thumbnails due to potential copyright risk"),
        ("- **Search**: filter by title / body / author keywords, case-insensitive",
         "- **Paged / waterfall**: the listing and the comment trees of post pages can\n  switch between pagination (25 items per page) and infinite scroll; the\n  preference is stored in the browser's localStorage\n- **Search**: filter by title / body / author keywords, case-insensitive"),
        ("2. 212 media items are dead links (deleted at the source); each is recorded\n   with its reason in `raw/dead_links.json`",
         "2. 224 media items are dead links or excluded (deleted at the source /\n   removed by human review / removed for copyright); each is recorded with its\n   reason in `raw/dead_links.json`"),
        ("│   ├── media_av_review.txt       human-review worksheet",
         "│   ├── media_av_review.txt       human-review worksheet\n│   ├── media_compressed/         deployment copies (originals kept in media/)\n│   ├── media_substitutes.json    site-side media substitution map"),
    ],
    "README_JA.md": [
        ("| ローカル保存成功したメディア | 1,324 ファイル（約 520 MB、動画 20 本を含む） |",
         "| ローカル保存成功したメディア | 1,320 ファイル（約 420 MB、動画 18 本を含む） |"),
        ("| リンク切れ / 取得失敗 | 212 件（全件に理由を記録） |",
         "| リンク切れ / 取得失敗 | 224 件（全件に理由を記録） |"),
        ("- 保存した 20 本の動画はすべて人による審査で無害と判定されたもの\n  （追悼、歌ってみた、描画過程など）です。さらに 23 本は再試行の結果、\n  ソースで削除済み（リンク切れ）と確認、1 本は審査判断により取得断念\n  （ソースのメディア破損）",
         "- 保存した 18 本の動画はすべて人による審査で無害と判定されたもの\n  （追悼、歌ってみた、描画過程など）です。さらに 23 本は再試行の結果、\n  ソースで削除済み（リンク切れ）と確認、1 本は審査判断により取得断念\n  （ソースのメディア破損）、2 本（v71dzv、or0cpw）は著作権リスクの\n  可能性によりサムネイルとともに削除しました"),
        ("- **検索**: タイトル / 本文 / 投稿者キーワードで絞り込み、大文字小文字を区別しない",
         "- **ページ / 瀑布流**: 一覧と投稿ページのコメントは、ページ分割\n  （25 件/頁）と無限スクロールを切替可能、設定はブラウザの\n  localStorage に保存\n- **検索**: タイトル / 本文 / 投稿者キーワードで絞り込み、大文字小文字を区別しない"),
        ("2. 212 件のメディアがリンク切れ（ソース削除）。理由は `raw/dead_links.json`\n   に一件ずつ記録",
         "2. 224 件のメディアがリンク切れまたは除外（ソース削除 / 人による審査\n   で除外 / 著作権リスクで削除）。理由は `raw/dead_links.json` に一件ずつ記録"),
        ("│   ├── media_av_review.txt       人による審査ワークシート",
         "│   ├── media_av_review.txt       人による審査ワークシート\n│   ├── media_compressed/         デプロイ用圧縮コピー（原本は media/ に保持）\n│   ├── media_substitutes.json    サイト用メディア置換マップ"),
    ],
}

# ---------------- UPDATE round 5 append ----------------
UPDATES = {
    "UPDATE_CN.md": """

## 第 5 轮（2026-11-11）：压缩、版权移除、分页/瀑布流、重打包

### 完成

- **部署压缩**：17sgdyz 的 26.3MB 原图无损优化为 14.5MB（Pillow
  optimize，同名 PNG，像素不变），供站点部署使用；原图保留在
  `raw/media/`，映射记录于 `raw/media_substitutes.json`，部署副本在
  `raw/media_compressed/`。至此站点侧无任何文件超过 25MB
- **版权移除**：v71dzv（Kamattechan《るるちゃんの自殺配信》MV 转发）
  与 or0cpw（《さよなら人類》翻奏）两个视频及其缩略图从 raw 与站点
  移除（人工审核时即标注"可能遇到版权问题"），`media_index.json` 记录
  原因 removed_copyright，`removed_media.json` 附加版权移除清单
- **分页 / 瀑布流**：主页与帖子页评论新增视图切换（`view-paged` /
  `view-flow`）——分页模式每页 25 条，带页码栏（前/后翻、省略号窗口、
  "第 n/m 页"）；瀑布流模式用 IntersectionObserver 渐进追加。模式保存在
  localStorage，三语界面、与搜索/排序/筛选全部联动（条件变化时重置回第
  1 页）。实浏览器实测通过
- **重打包**：raw 包（新增 media_compressed/ 与 media_substitutes.json）
  与 site 包（含上述全部改动）；剔除项仍为 0

### 数据变化

- 媒体：1,324 → 1,320 个文件，约 420 MB；视频 20 → 18 本
- 死链/剔除：224 条（新增 4 条 removed_copyright）
""",
    "README.md": "",  # README doesn't get UPDATE sections - skip
    "UPDATE.md": """

## Round 5 (2026-11-11): compression, copyright removal, paged/waterfall view, repackage

### Done

- **Deployment compression**: the 26.3MB fan-art PNG of 17sgdyz was
  losslessly optimized to 14.5MB (Pillow optimize, same filename, identical
  pixels) for the site deployment; the original stays in `raw/media`, the
  mapping is recorded in `raw/media_substitutes.json` and the deployment copy
  in `raw/media_compressed/`. No file on the site side exceeds 25MB now
- **Copyright removal**: v71dzv (re-posted Shinsei Kamattechan MV) and or0cpw
  (cover performance of "Sayonara Jinrui") — both flagged as potential
  copyright risks during human review — were removed with their thumbnails
  from raw and the site. `media_index.json` records the removed_copyright
  reason; `removed_media.json` gained a copyright-removal section
- **Paged / waterfall view**: the listing and the comment trees on post pages
  gained a view toggle (paged = 25 items per page with a page bar:
  prev/next, numbered window with ellipses, "page n of m"; flow = infinite
  scroll via IntersectionObserver). The mode persists in localStorage, the
  UI is trilingual, and filters/search/sort reset to page 1. Verified in a
  real browser
- **Repackaged**: the raw package gains media_compressed/ and
  media_substitutes.json; the site package contains all changes above.
  Zero excluded items leaked

### Data changes

- Media: 1,324 -> 1,320 files (~420 MB); videos 20 -> 18
- Dead/excluded links: 224 (4 new removed_copyright entries)
""",
    "UPDATE_JA.md": """

## 第 5 ラウンド（2026-11-11）: 圧縮、著作権リスク削除、ページ/瀑布流、再パッケージ

### 完了

- **デプロイ圧縮**: 17sgdyz の 26.3MB イラスト PNG をロスレス最適化で\n  14.5MB に圧縮（同名 PNG、画素不变）、サイト デプロイに供給。原本は\n  `raw/media/` に保持、対応は `raw/media_substitutes.json`、デプロイ\n  コピーは `raw/media_compressed/`。サイト側に 25MB 超のファイルは\n  なくなりました
- **著作権リスク削除**: v71dzv（Kamattechan《るるちゃんの自殺配信》MV\n  転載）と or0cpw（《さよなら人類》カバー演奏）の動画とサムネイルを\n  raw・サイトから削除（人による審査時に「著作権問題の可能性」と\n  注記されていたもの）。`media_index.json` に removed_copyright の\n  理由を記録、`removed_media.json` に著作権削除セクションを追加
- **ページ / 瀑布流**: 一覧と投稿ページのコメントにビュー切替\n  （ページ＝25 件/頁、前へ/次へ、番号ウィンドウ、「n/m ページ」表示、\n  瀑布流＝IntersectionObserver による漸進追加）を追加。モードは\n  localStorage に保存、三言語 UI、検索/並び替え/絞り込みは第 1 ページ\n  にリセット。実ブラウザで検証済み
- **再パッケージ化**: raw パッケージ（media_compressed/ と\n  media_substitutes.json を追加）と site パッケージ（上記すべて）。\n  除外項目の漏れは 0

### データ変化

- メディア: 1,324 → 1,320 ファイル（約 420 MB）、動画 20 → 18 本
- リンク切れ/除外: 224 件（removed_copyright 4 件追加）
""",
}


def patch(path, edits):
    with io.open(path, "r", encoding="utf-8") as f:
        t = f.read()
    applied = 0
    for a, b in edits:
        if a in t:
            t = t.replace(a, b)
            applied += 1
        else:
            print(f"  !! not found in {os.path.basename(path)}: {a[:60]!r}")
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(t)
    return applied


for fn, edits in READMES.items():
    p = os.path.join(ROOT, fn)
    n = patch(p, edits)
    print(f"README {fn}: {n}/{len(edits)} edits applied")

for fn, text in UPDATES.items():
    if not text:
        continue
    p = os.path.join(ROOT, fn)
    with io.open(p, "r", encoding="utf-8") as f:
        t = f.read()
    if "第 5 轮" in t or "Round 5" in t or "第 5 ラウンド" in t:
        print(f"UPDATE {fn}: round 5 already present, skipped")
        continue
    t = t.rstrip("\n") + "\n" + text
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(t)
    print(f"UPDATE {fn}: round 5 appended")

# video_review.md outcome note
vr = os.path.join(ROOT, "video_review", "video_review.md")
if not os.path.exists(vr):
    vr = os.path.join(ROOT, "video_review.md")
with io.open(vr, "r", encoding="utf-8") as f:
    t = f.read()
note = ("\n\n## 后续（2026-11-11）\n\n"
        "- v71dzv、or0cpw 两个视频及其缩略图因潜在版权风险（原作者/原作品受版权\n"
        "  保护）从交付物中移除，见 raw/removed_media.json 的 copyright_removed 节\n"
        "- 17sgdyz 的 26.3MB 原图经无损压缩（14.5MB）供站点部署使用\n")
if "后续（2026-11-11）" not in t:
    t = t.rstrip("\n") + note
    with io.open(vr, "w", encoding="utf-8") as f:
        f.write(t)
    print("video_review.md: later-removal note appended")
