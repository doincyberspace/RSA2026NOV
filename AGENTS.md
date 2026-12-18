# AGENTS.md — AI 协作指南 / Repository Guide for AI Agents / エージェント向けガイド

> 三语单文件：中文 | English | 日本語（三个章节内容一致）
> Trilingual single file: the three sections below say the same thing.
> 三言語単一ファイル：以下の 3 セクションは同じ内容です。

---

## 中文

### 项目性质

本仓库是 r/rorochan_1999（纪念日本主播 Rorochan_1999，2013 年去世的
Reddit 板块）的完整离线存档：

- `raw/`：原始抓取结果（文本 JSON、媒体文件、URL 映射与各类记录 JSON）
- `site/`：可浏览的静态站点（`file://` 直接打开可用）
- `tools/`：全部抓取 / 构建 / 校验脚本
- `README*.md`、`UPDATE*.md`、`video_review*.md`：三语文档（随目录分发，
  不在任何 tar.gz 包内）

板块涉及自杀题材的讨论与纪念内容。请以尊重逝者的方式处理所有内容，
不要在文档或代码注释中复述事件细节。

### 硬性规则（必须遵守）

1. **剔除条目永不抓取**：以下 6 个自杀直播相关视频条目已被人工审核剔除，
   永远不得下载、恢复或以任何形式加入交付物：`1vzchqi`、`iey3u4`、
   `ioqdkl`、`ix4wpm`、`jnkw33`、`kvr2s9`（其缩略图亦已移除）。另因
   潜在版权风险移除：`v71dzv`、`or0cpw`，同样不得恢复。完整记录见
   `raw/removed_media.json`、`raw/video_decisions.json`
2. **`raw/` 只增不改**：不修改、不删除原始抓取结果；所有后续操作以
   JSON 留痕（如 `raw/removed_media.json`、`raw/audio_merge.json`），
   保持可审计
3. **站点必须全离线**：`file://` 协议直接打开可用。禁止 `fetch()` 加载
   本地 JSON（浏览器会拦截），数据以内联 `<script>window.POSTS=[...]</script>`
   注入；不引入任何外部 CDN / 字体 / 脚本依赖
4. **三语同步**：README / UPDATE / video_review 的任何内容变更必须同步
   到中文、英文、日文三个版本（README.md = 英文默认，README_CN.md，
   README_JA.md；video_review.md = 英文默认，video_review_CN.md，
   video_review_JA.md；UPDATE.md / UPDATE_CN.md / UPDATE_JA.md 同理）
5. **发布纪律**：普通 git 文件单文件上限 100 MB，大包（raw / site 的
   tar.gz）只走 GitHub Releases；文档 md 不打进任何 tar.gz

### 技术要点

- **DASH 音视频分离**：v.redd.it 的视频与音频是独立文件。每帖的
  `DASHPlaylist.mpd` 清单列出各表示（音频 BaseURL：`DASH_audio.mp4`，
  CMAF 时代上传为 `CMAF_AUDIO_64.mp4`）。音频回填工具为
  `tools/merge_audio.py`（ffmpeg 流复制无损合并，逐帖记录见
  `raw/audio_merge.json`）。18 个存档视频中 15 个含 aac 音轨；
  ivluuy、jlz7dc、jlz7q4 源上传本身无音轨，保持无声
- **数据来源**：文本 Arctic Shift REST API（免凭据，重叠游标分页）；
  媒体为 reddit CDN（网络封锁期图片经 images.weserv.nl 代理）。死链
  逐条记录于 `raw/dead_links.json`
- **扫描脚本路径**：`tools/scan_media.py` 内 RAW 路径硬编码为原始工作
  目录，对其他目录使用时需以 import 方式覆盖 `scan_media.RAW` /
  `scan_media.MEDIA` 再调用 `main()`

### 常用命令

```powershell
py tools\fetch_arctic_shift.py    # 阶段 1：文本抓取
py tools\verify_stats.py          # 数据校验
py tools\download_media.py        # 阶段 2：媒体抓取（尊重 video_decisions.json）
py tools\scan_media.py            # 音视频清单（注意 RAW 路径，见上）
py tools\merge_audio.py           # 音频回填（可重入，已有音轨自动跳过）
py tools\build_site.py            # 阶段 3：站点生成
py tools\validate_site.py         # 站点校验（应为 0 错误）
py tools\prepackage_report.py     # 打包前报告
# 打包：Windows 自带 tar 按文件夹分包（raw / site / tools）
```

---

## English

### What this repo is

A complete offline archive of r/rorochan_1999, the Reddit community
memorial and discussion subreddit for the Japanese streamer Rorochan_1999
(died 2013):

- `raw/`: raw crawl results (text JSON, media files, URL index, record JSONs)
- `site/`: browsable static site (works over `file://`)
- `tools/`: every crawl / build / verification script
- `README*.md`, `UPDATE*.md`, `video_review*.md`: trilingual docs (ship
  with the directory, not inside any tar.gz)

The subreddit contains suicide-related discussion and memorial content.
Handle everything with respect for the deceased; do not recount incident
details in docs or code comments.

### Hard rules (must follow)

1. **Excluded entries are never to be fetched**: the following 6
   suicide-livestream video entries were removed by human review and must
   never be downloaded, restored, or added to any deliverable in any form:
   `1vzchqi`, `iey3u4`, `ioqdkl`, `ix4wpm`, `jnkw33`, `kvr2s9` (their
   thumbnails are removed too). Also removed for potential copyright
   issues: `v71dzv`, `or0cpw` — same ban. Full records:
   `raw/removed_media.json`, `raw/video_decisions.json`
2. **`raw/` is append-only**: never modify or delete the original crawl
   results; every later operation is recorded as JSON (e.g.
   `raw/removed_media.json`, `raw/audio_merge.json`) for auditability
3. **The site must stay fully offline**: it must work when opened over
   `file://`. Never `fetch()` local JSON (browsers block it) — data is
   inlined as `<script>window.POSTS=[...]</script>`; no external CDN /
   font / script dependencies
4. **Trilingual parity**: any content change to README / UPDATE /
   video_review must be applied to all three languages (README.md is the
   English default, plus README_CN.md and README_JA.md; video_review.md
   is the English default, plus video_review_CN.md and video_review_JA.md;
   likewise UPDATE.md / UPDATE_CN.md / UPDATE_JA.md)
5. **Publishing discipline**: regular git files cap at 100 MB per file;
   the big packages (raw / site tar.gz) go through GitHub Releases only;
   the md docs are never packaged into any tar.gz

### Technical notes

- **DASH splits video and audio**: v.redd.it serves them as separate
  files. Each post's `DASHPlaylist.mpd` manifest lists the
  representations (audio BaseURL: `DASH_audio.mp4`; CMAF-era uploads use
  `CMAF_AUDIO_64.mp4`). The audio restoration tool is
  `tools/merge_audio.py` (lossless ffmpeg stream copy; per-post record in
  `raw/audio_merge.json`). 15 of the 18 archived videos carry an aac
  audio track; ivluuy, jlz7dc and jlz7q4 have no audio track at the
  source and remain silent
- **Data sources**: text via the Arctic Shift REST API (credential-free,
  overlap-cursor pagination); media from the reddit CDN (during the
  network-blocking period images went through the images.weserv.nl
  proxy). Dead links are recorded one by one in `raw/dead_links.json`
- **Scanner path**: `tools/scan_media.py` hardcodes its RAW path to the
  original working directory; to run it against another tree, import it
  and override `scan_media.RAW` / `scan_media.MEDIA` before calling
  `main()`

### Common commands

```powershell
py tools\fetch_arctic_shift.py    # stage 1: text crawl
py tools\verify_stats.py          # data verification
py tools\download_media.py        # stage 2: media crawl (honors video_decisions.json)
py tools\scan_media.py            # AV inventory (mind the RAW path, see above)
py tools\merge_audio.py           # audio restoration (re-entrant, skips muxed files)
py tools\build_site.py            # stage 3: site build
py tools\validate_site.py         # site validation (must be 0 errors)
py tools\prepackage_report.py     # pre-packaging report
# packaging: Windows built-in tar, one package per folder (raw / site / tools)
```

---

## 日本語

### このリポジトリについて

r/rorochan_1999（2013 年に亡くなった日本人ストリーマー Rorochan_1999 の
追悼・議論サブレディット）の完全なオフラインアーカイブです：

- `raw/`：生のクロール結果（テキスト JSON、メディア、URL インデックス、
  各種記録 JSON）
- `site/`：閲覧可能な静的サイト（`file://` で直接開ける）
- `tools/`：クロール / ビルド / 検証の全スクリプト
- `README*.md`、`UPDATE*.md`、`video_review*.md`：三言語ドキュメント
  （ディレクトリと一緒に配布され、tar.gz には含まれない）

サブレディットには自殺に関する議論と追悼コンテンツが含まれます。
故人への敬意を持って扱い、事件の詳細をドキュメントやコードコメントに
書かないでください。

### ハードルール（必ず守ること）

1. **除外エントリは決して取得しない**：以下の 6 件の自殺配信関連動画
   エントリは人による審査で除外されており、ダウンロード・復元・いかなる
   成果物への追加も永遠に禁止：`1vzchqi`、`iey3u4`、`ioqdkl`、`ix4wpm`、
   `jnkw33`、`kvr2s9`（サムネイルも削除済み）。著作権リスクで削除：
   `v71dzv`、`or0cpw` — 同様に禁止。完全な記録は
   `raw/removed_media.json`、`raw/video_decisions.json`
2. **`raw/` は追記専用**：元のクロール結果の変更・削除禁止。後続の
   操作はすべて JSON として記録し（例：`raw/removed_media.json`、
   `raw/audio_merge.json`）、監査可能に保つ
3. **サイトは完全オフライン**：`file://` で直接開いて動作すること。
   ローカル JSON の `fetch()` は禁止（ブラウザがブロックする）——
   データは `<script>window.POSTS=[...]</script>` としてインライン。
   外部 CDN / フォント / スクリプト依存は一切禁止
4. **三言語同期**：README / UPDATE / video_review への変更は必ず
   中国語・英語・日本語の 3 バージョン全部に適用すること
   （README.md が英語デフォルト、README_CN.md、README_JA.md；
   video_review.md が英語デフォルト、video_review_CN.md、
   video_review_JA.md；UPDATE.md / UPDATE_CN.md / UPDATE_JA.md も同様）
5. **公開の規律**：通常の git ファイルは 1 ファイル 100 MB 上限。
   大きなパッケージ（raw / site の tar.gz）は GitHub Releases のみ。
   md ドキュメントはいかなる tar.gz にも入れない

### 技術メモ

- **DASH は映像と音声を分離**：v.redd.it は別ファイルで配信する。
  各投稿の `DASHPlaylist.mpd` に表現が列挙される（音声 BaseURL:
  `DASH_audio.mp4`、CMAF 時代のアップロードは `CMAF_AUDIO_64.mp4`）。
  音声復元ツールは `tools/merge_audio.py`（ffmpeg ストリームコピーの
  ロスレス合成。逐次記録は `raw/audio_merge.json`）。保存済み 18 本の
  うち 15 本に aac 音声トラックあり。ivluuy・jlz7dc・jlz7q4 はソースの
  アップロード自体に音声トラックがなく無音のまま
- **データソース**：テキストは Arctic Shift REST API（資格情報不要、
  オーバーラップカーソルページング）。メディアは reddit CDN（遮断期の
  画像は images.weserv.nl プロキシ経由）。リンク切れは
  `raw/dead_links.json` に一件ずつ記録
- **スキャナのパス**：`tools/scan_media.py` は RAW パスを元の作業
  ディレクトリにハードコードしている。別のツリーに対して実行するには
  import 後に `scan_media.RAW` / `scan_media.MEDIA` を上書きしてから
  `main()` を呼ぶ

### よく使うコマンド

```powershell
py tools\fetch_arctic_shift.py    # 段階 1: テキストクロール
py tools\verify_stats.py          # データ検証
py tools\download_media.py        # 段階 2: メディアクロール（video_decisions.json を尊重）
py tools\scan_media.py            # 音動画インベントリ（RAW パスに注意、上記参照）
py tools\merge_audio.py           # 音声復元（再実行可、合成済みは自動スキップ）
py tools\build_site.py            # 段階 3: サイト生成
py tools\validate_site.py         # サイト検証（エラー 0 であること）
py tools\prepackage_report.py     # パッケージ前レポート
# パッケージ化：Windows 標準 tar でフォルダ別（raw / site / tools）
```
