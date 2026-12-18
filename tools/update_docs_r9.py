#!/usr/bin/env python3
"""Round 9 docs: online links + no-CLI publishing guide in the trilingual
READMEs, and online links on the about page."""
import io
import os

ROOT = r"C:\DSED\rsa2026nov"

GH = "https://github.com/doincyberspace/RSA2026NOV"
IA = "https://archive.org/details/RSA2026NOV"

CN_OLD = """## 数据量"""
CN_NEW = """## 在线发布

- GitHub 仓库：<https://github.com/doincyberspace/RSA2026NOV>
- Internet Archive：<https://archive.org/details/RSA2026NOV>
- 网页版（Cloudflare Pages）：部署后把 `https://rsa2026nov.pages.dev`
  之类的域名补回本节

## 数据量"""

CN_GUIDE = """
## 手动上传指南（不用命令行）

三个平台全部用浏览器操作。先在本目录准备好：三个 tar.gz
（raw / site / tools）、文档 md 文件、以及解压出来的 `site/` 文件夹。

### GitHub（<https://github.com/doincyberspace/RSA2026NOV>）

1. 登录后打开仓库页面 → **Add file** → **Upload files**（空仓库则直接
   点 "uploading an existing file"）
2. 拖入：`README*.md`、`UPDATE*.md`、`video_review*.md`、
   `r-rorochan_1999_tools_202611.tar.gz`（0.1 MB，没问题）；填 commit
   message → **Commit changes**
3. **大包走 Release**：仓库页 → **Releases** → **Draft a new release**
   → 填 tag（如 `2026-11`）→ 把 `r-rorochan_1999_raw_202611.tar.gz`
   （434 MB）与 `r-rorochan_1999_site_202611.tar.gz`（403 MB）拖到
   "Attach binaries" → **Publish**。Release 单文件上限 2 GB，够用
4. 注意：**普通 git 文件单文件不能超过 100 MB**，所以三个大 tar.gz
   千万别走步骤 2 的普通上传，只走 Release

### Internet Archive（<https://archive.org/details/RSA2026NOV>）

1. 注册/登录 archive.org，打开上面的条目页 → 右侧 **Edit** →
   **Edit page**（若条目不存在：右上角 Create → New item 新建）
2. 填 metadata：title、description（可贴"项目简介"一段）、
   Subject（如 `reddit; subreddit; archive; memorial`）、Language
   勾 zh/en/ja、License 按需（数据和文本建议 CC0-BY，代码 MIT）
3. 在 upload 区把三个 tar.gz 全部拖进去 → **Save changes**。
   IA 没有实用的单文件大小上限，434 MB 正常
4. 回到详情页确认 "DOWNLOAD OPTIONS" 列出三个包；条目页可粘贴
   README 的链接作为描述

### Cloudflare Pages（发布网页版）

1. 登录 <https://dash.cloudflare.com> → 左侧 **Workers & Pages** →
   **Create** → **Pages** 选项卡 → **Direct Upload**
2. 项目名填 `rsa2026nov` → Create project
3. 把 `site/` 文件夹**里面的内容**（不是 site 文件夹本身）拖进上传区
   → **Deploy**
4. 完成，得到 `https://rsa2026nov.pages.dev` 之类的域名；把域名填回
   本文件"在线发布"一节与 about 页（about 页链接在构建脚本中改）
5. **注意**：Pages 单文件上限 20 MB，本站
   `site/assets/media/jynesa/DASH_1080.mp4` 为 21.3 MB，会被拒。
   两种处理：把该视频转码出 20 MB 以下的**部署用副本**（原始文件仍在
   raw 包内，参照 17sgdyz 的替换机制），或改用 R2 存大文件（不推荐，
   破坏离线完整性）。需要副本可让构建流程准备
"""

EN_OLD = """## Data volume"""
EN_NEW = f"""## Published online

- GitHub repository: <https://github.com/doincyberspace/RSA2026NOV>
- Internet Archive: <https://archive.org/details/RSA2026NOV>
- Web edition (Cloudflare Pages): add the `https://rsa2026nov.pages.dev`
  style domain back to this section once deployed

## Data volume"""

EN_GUIDE = """
## Manual publishing guide (no command line)

All three platforms work from the browser alone. Have ready in this
directory: the three tar.gz files (raw / site / tools), the md docs, and
the extracted `site/` folder.

### GitHub (<https://github.com/doincyberspace/RSA2026NOV>)

1. Sign in, open the repository page → **Add file** → **Upload files**
   (an empty repo shows "uploading an existing file" directly)
2. Drag in: `README*.md`, `UPDATE*.md`, `video_review*.md`,
   `r-rorochan_1999_tools_202611.tar.gz` (0.1 MB, fine); fill the commit
   message → **Commit changes**
3. **Big packages go through Releases**: repo page → **Releases** →
   **Draft a new release** → pick a tag (e.g. `2026-11`) → drag
   `r-rorochan_1999_raw_202611.tar.gz` (434 MB) and
   `r-rorochan_1999_site_202611.tar.gz` (403 MB) into "Attach
   binaries" → **Publish**. Release assets go up to 2 GB per file
4. Note: **regular git files are capped at 100 MB each**, so never upload
   the large tar.gz through step 2; use Releases only

### Internet Archive (<https://archive.org/details/RSA2026NOV>)

1. Sign in to archive.org, open the item page → **Edit** (right side) →
   **Edit page** (if it does not exist: Create → New item)
2. Fill the metadata: title, description (the intro paragraph works),
   Subject (e.g. `reddit; subreddit; archive; memorial`), Language
   zh/en/ja, License as needed (CC0-BY for data and text, MIT for code)
3. Drag all three tar.gz into the upload area → **Save changes**.
   archive.org has no practical per-file limit; 434 MB is fine
4. Back on the details page confirm "DOWNLOAD OPTIONS" lists the three
   packages; the README links can be pasted into the description

### Cloudflare Pages (publishing the web edition)

1. Sign in at <https://dash.cloudflare.com> → **Workers & Pages** →
   **Create** → **Pages** tab → **Direct Upload**
2. Project name `rsa2026nov` → Create project
3. Drag the **contents** of the `site/` folder (not the folder itself)
   into the upload area → **Deploy**
4. Done: you get a `https://rsa2026nov.pages.dev` style domain; write it
   back into the "Published online" section of this README and the about
   page (the about-page links live in the build script)
5. **Note**: Pages caps a single file at 20 MB, and
   `site/assets/media/jynesa/DASH_1080.mp4` is 21.3 MB and will be
   rejected. Two options: transcode a **deployment-only copy** below
   20 MB (the pristine file stays in the raw package, same as the 17sgdyz
   substitution mechanism), or store big files on R2 (not recommended;
   it breaks offline integrity). The build pipeline can prepare the copy
"""

JA_OLD = """## データ量"""
JA_NEW = f"""## オンライン公開

- GitHub リポジトリ: <https://github.com/doincyberspace/RSA2026NOV>
- Internet Archive: <https://archive.org/details/RSA2026NOV>
- ウェブ版（Cloudflare Pages）: デプロイ後に
  `https://rsa2026nov.pages.dev` 形式のドメインを本節に書き戻す

## データ量"""

JA_GUIDE = """
## 手動アップロードガイド（コマンドライン不要）

3 つのプラットフォームすべてブラウザだけで完結します。このディレクトリに
tar.gz 3 つ（raw / site / tools）、md ドキュメント、展開した `site/`
フォルダを用意しておきます。

### GitHub（<https://github.com/doincyberspace/RSA2026NOV>）

1. ログインしてリポジトリを開き **Add file** → **Upload files**
   （空リポジトリなら "uploading an existing file" を直接クリック）
2. `README*.md`・`UPDATE*.md`・`video_review*.md`・
   `r-rorochan_1999_tools_202611.tar.gz`（0.1 MB）をドラッグ、
   commit message を記入 → **Commit changes**
3. **大きなパッケージは Release 経由**: リポジトリ → **Releases** →
   **Draft a new release** → tag（例: `2026-11`）を入力 →
   `r-rorochan_1999_raw_202611.tar.gz`（434 MB）と
   `r-rorochan_1999_site_202611.tar.gz`（403 MB）を
   "Attach binaries" にドラッグ → **Publish**。Release 資産は
   1 ファイル 2 GB まで
4. 注意: **通常の git ファイルは 1 ファイル 100 MB 上限**のため、
   大きな tar.gz は手順 2 で絶対に上げず、Release のみ使う

### Internet Archive（<https://archive.org/details/RSA2026NOV>）

1. archive.org にログインし上記アイテムを開く → 右の **Edit** →
   **Edit page**（存在しない場合は Create → New item で新規作成）
2. metadata を記入: title、description（「プロジェクト概要」の段落を
   転記）、Subject（例: `reddit; subreddit; archive; memorial`）、
   Language は zh/en/ja、License は任意（データ・文章は CC0-BY、
   コードは MIT を推奨）
3. アップロード欄に tar.gz 3 つをすべてドラッグ → **Save changes**。
   IA に実質的なファイルサイズ上限はなく、434 MB でも問題ない
4. 詳細ページに戻り "DOWNLOAD OPTIONS" に 3 つのパッケージが
   表示されることを確認。説明欄に README のリンクを貼るとよい

### Cloudflare Pages（ウェブ版の公開）

1. <https://dash.cloudflare.com> にログイン → 左の **Workers &
   Pages** → **Create** → **Pages** タブ → **Direct Upload**
2. プロジェクト名を `rsa2026nov` にして Create project
3. `site/` フォルダの**中身**（フォルダそのものではなく）を
   アップロード欄にドラッグ → **Deploy**
4. 完了すると `https://rsa2026nov.pages.dev` 形式のドメインが
   付くので、この README の「オンライン公開」と about ページ
   （about ページのリンクはビルドスクリプト内にある）に書き戻す
5. **注意**: Pages は 1 ファイル 20 MB 上限。
   `site/assets/media/jynesa/DASH_1080.mp4` は 21.3 MB で弾かれる。
   対処法: 20 MB 以下に再エンコードした**デプロイ専用コピー**を
   作る（原本は raw パッケージ内で無傷、17sgdyz と同じ置換仕組み）、
   または R2 に大ファイルを置く（オフライン完全性が壊れるため
   非推奨）。コピーが必要ならビルド流程で用意可能
"""

UPDATES = {
    "UPDATE_CN.md": """

## 第 9 轮（2026-11-11）：在线链接与发布指南、about 页链接

### 完成

- **README 三语新增"在线发布"章节**：GitHub 仓库与 Internet Archive
  条目链接，预留 Cloudflare Pages 域名位置；并新增"手动上传指南
  （不用命令行）"章节：GitHub 网页上传 + Release 传大包（100MB 与
  2GB 限制说明）、archive.org 条目编辑与 metadata、Cloudflare Pages
  Direct Upload 步骤及 20MB 单文件限制提示
- **about 页面三语正文新增"在线获取"段**：含 GitHub 与 Internet
  Archive 两个外链（target="_blank" rel="nofollow"），随站点构建
  生成
- **提示**：`site/assets/media/jynesa/DASH_1080.mp4`（21.3MB）超出
  Cloudflare Pages 的 20MB 单文件上限，已在指南中写明处理方案
  （部署用压缩副本 / R2），需要时再做
""",
    "UPDATE.md": """

## Round 9 (2026-11-11): online links and publishing guide, about-page links

### Done

- **Trilingual README gained a "Published online" section** with the
  GitHub repository and Internet Archive item links, reserving a spot
  for the Cloudflare Pages domain, plus a new "Manual publishing guide
  (no command line)" section: GitHub web upload with Releases for the
  big packages (the 100MB and 2GB limits), archive.org item editing and
  metadata, Cloudflare Pages Direct Upload steps and its 20MB
  per-file cap
- **The about page gained a "Get it online" paragraph** in all three
  languages with the GitHub and Internet Archive links
  (target="_blank" rel="nofollow"), generated by the site build
- **Note**: `site/assets/media/jynesa/DASH_1080.mp4` (21.3MB) exceeds
  Cloudflare Pages' 20MB per-file limit; the guide documents the
  remedies (deployment-only compressed copy / R2) for when it is needed
""",
    "UPDATE_JA.md": """

## 第 9 ラウンド（2026-11-11）: オンラインリンクと公開ガイド、about ページのリンク

### 完了

- **README 三言語に「オンライン公開」節を追加**: GitHub リポジトリと
  Internet Archive アイテムのリンク、Cloudflare Pages ドメインの
 予約欄。さらに「手動アップロードガイド（コマンドライン不要）」節を
  新設: GitHub のウェブアップロードと Release 経由の大パッケージ
  （100MB・2GB 制限の説明）、archive.org アイテム編集と metadata、
  Cloudflare Pages Direct Upload の手順と 1 ファイル 20MB 上限の注意
- **about ページの三言語本文に「オンライン」段落を追加**:
  GitHub と Internet Archive の外部リンク
  （target="_blank" rel="nofollow"）、サイトビルドで生成
- **注意**: `site/assets/media/jynesa/DASH_1080.mp4`（21.3MB）は
  Cloudflare Pages の 1 ファイル 20MB 上限を超えるため、ガイドに
  対処法（デプロイ専用圧縮コピー / R2）を明記。必要時に対応
""",
}


def patch(path, old, new):
    t = io.open(path, encoding="utf-8").read()
    if old not in t:
        print(f"  !! anchor not found in {os.path.basename(path)}: {old!r}")
        return False
    t = t.replace(old, new)
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(t)
    return True


for fn, anchor, guide in [
    ("README_CN.md", CN_OLD, CN_GUIDE),
    ("README.md", EN_OLD, EN_GUIDE),
    ("README_JA.md", JA_OLD, JA_GUIDE),
]:
    p = os.path.join(ROOT, fn)
    if patch(p, anchor, guide):
        print(f"README {fn}: section inserted")
    else:
        print(f"README {fn}: FAILED")

for fn, text in UPDATES.items():
    p = os.path.join(ROOT, fn)
    t = io.open(p, encoding="utf-8").read()
    marker = {"UPDATE_CN.md": "第 9 轮", "UPDATE.md": "Round 9",
              "UPDATE_JA.md": "第 9 ラウンド"}[fn]
    if marker in t:
        print(f"UPDATE {fn}: already present, skipped")
        continue
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(t.rstrip("\n") + text)
    print(f"UPDATE {fn}: appended")
