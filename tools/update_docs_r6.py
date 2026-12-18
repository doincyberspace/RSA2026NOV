#!/usr/bin/env python3
"""Round 6 docs: subreddit info page + username links + repackage."""
import io
import os

ROOT = r"C:\DSED\rsa2026nov"

READMES = {
    "README_CN.md": [
        ("- **分页 / 瀑布流**：主页与帖子页评论均可切换分页（每页 25 条）与无限滚动瀑布流，设置保存在浏览器 localStorage",
         "- **版块信息页**（`subreddit.html`）：板块说明、创建时间、十条规则与版主，保留原文\n- **用户名链接**：点击任意用户名（帖子、评论、列表）在新标签页打开其 Reddit 主页\n- **分页 / 瀑布流**：主页与帖子页评论均可切换分页（每页 25 条）与无限滚动瀑布流，设置保存在浏览器 localStorage"),
        ("│   ├── crosscheck_pullpush.json  PullPush 交叉校验记录（未执行，见下）",
         "│   ├── crosscheck_pullpush.json  PullPush 交叉校验记录（未执行，见下）\n│   ├── subreddit_info.json       板块说明与规则（保留原文）"),
    ],
    "README.md": [
        ("- **Paged / waterfall**: the listing and the comment trees of post pages can",
         "- **Subreddit info page** (`subreddit.html`): the community description,\n  creation date, all ten rules and the moderator, kept verbatim in the original\n- **Username links**: clicking any username (posts, comments, listing) opens the\n  user's Reddit profile in a new tab\n- **Paged / waterfall**: the listing and the comment trees of post pages can"),
        ("│   ├── crosscheck_pullpush.json  PullPush cross-check record (not executed, see below)",
         "│   ├── crosscheck_pullpush.json  PullPush cross-check record (not executed, see below)\n│   ├── subreddit_info.json       subreddit description and rules (verbatim)"),
    ],
    "README_JA.md": [
        ("- **ページ / 瀑布流**: 一覧と投稿ページのコメントは、ページ分割",
         "- **サブレディット情報ページ**（`subreddit.html`）: コミュニティ説明、\n  作成日付、10 件のルールとモデレーターを原文のまま掲載\n- **ユーザー名リンク**: 任意のユーザー名（投稿・コメント・一覧）を\n  クリックすると Reddit のプロフィールを新規タブで開く\n- **ページ / 瀑布流**: 一覧と投稿ページのコメントは、ページ分割"),
        ("│   ├── crosscheck_pullpush.json  PullPush 交叉検査記録（未実施、後述）",
         "│   ├── crosscheck_pullpush.json  PullPush 交叉検査記録（未実施、後述）\n│   ├── subreddit_info.json       サブレディット説明とルール（原文のまま）"),
    ],
}

UPDATES = {
    "UPDATE_CN.md": """

## 第 6 轮（2026-11-11）：版块信息页、用户名链接、重打包

### 完成

- **新版块信息页 `site/subreddit.html`**：板块说明（含原介绍链接）、
  创建时间、十条规则、版主 u/TawmanPlays（含本地化的版主头像）。
  全部文本保留原文（英文原文 + 中文创建时间），仅页面外壳三语化；
  数据来源 `raw/subreddit_info.json`（由项目所有人提供的规则文本
  解析生成）。页头新增"板块信息"入口
- **用户名链接**：帖子页、评论、主页列表的任何用户名点击后在新标签页
  打开其 Reddit 主页（https://www.reddit.com/user/<name>/，外链需
  显式点击）；`[deleted]` / `[removed]` 用户名不加链接。服务端静态
  渲染与 JS 重渲染（i18n 切换）均一致
- **重打包**：raw 包新增 `subreddit_info.json`；site 包新增
  `subreddit.html`、`assets/mod-tawmanplays.jpg` 及上述改动
""",
    "UPDATE.md": """

## Round 6 (2026-11-11): subreddit info page, username links, repackage

### Done

- **New subreddit info page `site/subreddit.html`**: the community
  description (with its original info link), the creation date, all ten
  rules, and the moderator u/TawmanPlays (with a locally stored moderator
  avatar). All text is kept verbatim from the original rules text; only the
  page chrome is trilingual. Data from `raw/subreddit_info.json`, parsed
  from the rules text supplied by the project owner. The header gained a
  "the subreddit" entry
- **Username links**: every username on post pages, comments and the listing
  links to its Reddit profile (https://www.reddit.com/user/<name>/) in a new
  tab (external, explicit click only); `[deleted]` / `[removed]` names are
  not linked. Server-rendered markup and JS re-rendering (language switch)
  stay consistent
- **Repackaged**: the raw package gains `subreddit_info.json`; the site
  package gains `subreddit.html`, `assets/mod-tawmanplays.jpg` and the
  changes above
""",
    "UPDATE_JA.md": """

## 第 6 ラウンド（2026-11-11）: サブレディット情報ページ、ユーザー名リンク、再パッケージ

### 完了

- **新サブレディット情報ページ `site/subreddit.html`**: コミュニティ説明\n  （原本の情報リンク含む）、作成日付、10 件のルール、モデレーター\n  u/TawmanPlays（ローカル保存のアバター付き）。テキストはすべて原本\n  のまま、ページ外装のみ三言語化。データは `raw/subreddit_info.json`\n  （プロジェクト所有者提供のルールテキストから解析）。ヘッダーに\n  「サブレディット情報」エントリーを追加
- **ユーザー名リンク**: 投稿ページ・コメント・一覧のすべてのユーザー名\n  が Reddit プロフィール（https://www.reddit.com/user/<name>/）へ\n  新規タブでリンク（外链、明示的なクリックのみ）。`[deleted]` /\n  `[removed]` にはリンクを付けない。サーバー側静的レンダリングと\n  JS 再レンダリング（言語切替）で一貫
- **再パッケージ化**: raw パッケージに `subreddit_info.json` を追加、\n  site パッケージに `subreddit.html`、`assets/mod-tawmanplays.jpg` と\n  上記の変更を反映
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
            print(f"  !! not found in {os.path.basename(path)}: {a[:50]!r}")
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(t)
    return applied


for fn, edits in READMES.items():
    n = patch(os.path.join(ROOT, fn), edits)
    print(f"README {fn}: {n}/{len(edits)}")

for fn, text in UPDATES.items():
    p = os.path.join(ROOT, fn)
    with io.open(p, "r", encoding="utf-8") as f:
        t = f.read()
    marker = {"UPDATE_CN.md": "第 6 轮", "UPDATE.md": "Round 6", "UPDATE_JA.md": "第 6 ラウンド"}[fn]
    if marker in t:
        print(f"UPDATE {fn}: already present, skipped")
        continue
    t = t.rstrip("\n") + text
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(t)
    print(f"UPDATE {fn}: appended")
