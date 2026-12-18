# RSA2026NOV - r/Rorochan_1999 サブレディット・アーカイブ（2026年11月）

[中文](README_CN.md) | [English](README.md) | [日本語](README_JA.md)

> **コンテンツ警告**: 本アーカイブは、2013 年に亡くなった日本人ストリーマー
> Rorochan_1999 の追悼・議論コミュニティである r/rorochan_1999 の完全な
> オフラインバックアップです。自殺に関する議論・追悼コンテンツが含まれます。
> ご留意のうえご覧ください。
> 故人への敬意から、事件関連の実況映像の拡散や要求はしないでください。

## プロジェクト概要

r/rorochan_1999 は 2020 年 4 月に開設されたコミュニティ追悼・議論
サブレディットです。本アーカイブは、サブレディットが投稿制限
（restricted）となった後、その**公開履歴全体**を保存します：
2020-04-24 の開設から、**制限前の最終投稿 2026-10-26**
（u/Benjamin_Sanchez22《Something that isn't talked about much about
Rorochan.》）まで、欠落なし。

元のサブレディットは最近、管理されないまま削除されました。本アーカイブは
その完全な公開履歴を保存しています。


## オンライン公開

- GitHub リポジトリ: <https://github.com/doincyberspace/RSA2026NOV>
- Internet Archive: <https://archive.org/details/RSA2026NOV>
- ウェブ版（Cloudflare Pages）: デプロイ後に
  `https://rsa2026nov.pages.dev` 形式のドメインを本節に書き戻す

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
5. **注意**: Pages は 1 ファイル 20 MB 上限。唯一の超限ファイル
   `site/assets/media/jynesa/DASH_1080.mp4` は、すでに 20 MB 以下の
   **デプロイ専用再エンコードコピー**と置き換え済み（原本 23.7 MB は
   raw パッケージに無傷で残る。17sgdyz と同じ置換仕組み、記録は
   `raw/media_substitutes.json`）。そのため `site/` フォルダはそのまま
   Pages にアップロードできる。この再エンコードは映像ストリームのみ
   （H.264 CRF 18——ソースと見た目の違いはなし）。音声トラックは
   ビット同一（ストリームコピー、再エンコードなし）。R2 に大ファイルを
   置くのはオフライン完全性が壊れるため非推奨


| 項目 | 数量 |
| --------------- | -------------------------- |
| 投稿（submissions） | 1,987 |
| コメント | 14,052（うちトップレベル 7,934） |
| 投稿者数 | 909 |
| 投稿の期間 | 2020-04-24 … 2026-10-26 |
| コメントの期間 | 2020-04-30 … 2026-10-29 |
| ローカル保存成功したメディア | 1,320 ファイル（約 432 MB、動画 18 本を含む） |
| リンク切れ / 取得失敗 | 224 件（全件に理由を記録） |

## データソース

- テキスト: Arctic Shift（arctic-shift.photon-reddit.com）REST API。
  `created_utc` 昇順でページング、資格情報不要。行数は同サービスの
  年次集計統計と照合一致
- メディア: reddit CDN（i.redd.it / v.redd.it / サムネイルサーバー）を
  ネットワークプロキシ環境で取得。ネットワーク制限期間中は一部の画像を
  公開画像プロキシ images.weserv.nl 経由で取得

## 技術的流程

1. **テキストクロール** — Arctic Shift REST API
   （arctic-shift.photon-reddit.com）。`created_utc` 昇順でページングし、
   排他カーソルが境界行を取りこぼす問題を「オーバーラップカーソル」
   （after = 前ページ最終タイムスタンプ − 1秒）＋ ID 重複排除で修正。
   422 タイムアウトは指数バックオフで再試行。行数は Arctic Shift 自身の
   年次集計と照合（`raw/stats.json`）。Reddit API 不使用、資格情報不要
2. **メディアクロール** — 投稿 JSON から全メディア URL（i.redd.it /
   v.redd.it / ギャラリー / サムネイル / 外部ホスト）を抽出し、
   `tools/download_media.py` が投稿 ID ごとにダウンロード。ネットワーク
   遮断期の画像は公開画像プロキシ images.weserv.nl 経由、動画は後に
   （プロキシ環境下で）直接取得。失敗は状態と理由を
   `raw/dead_links.json` に一件ずつ記録。ファイル種別は magic-byte 検証
   （`tools/scan_media.py`）
3. **動画の人による審査（必須停止ポイント）** — ダウンロード前に全 50 件の
   動画エントリをプロジェクトオーナーが審査（`video_review_CN.md` と
   英日訳）。自殺配信と印を付けた 6 件は一度もダウンロードせず、1 件は
   断念、20 件を取得、23 件はソース削除済みと確認。別途 2 件は著作権
   リスクで削除（`raw/removed_media.json`、`raw/video_decisions.json`）
4. **音声の復元（2026-12-19）** — v.redd.it の DASH は映像と音声が別
   ファイル。各投稿の `DASHPlaylist.mpd` に記載された音声トラック
   （`DASH_audio.mp4` / `CMAF_AUDIO_64.mp4`）を取得し、保存済み 15 本の
   mp4 にロスレス合成（`tools/merge_audio.py`、記録は
   `raw/audio_merge.json`）。残り 3 本はソースのアップロードに音声
   トラックがなく無音のまま
5. **サイト生成** — `tools/build_site.py` がサイト全体をレンダリング
   （三言語 UI、`file://` 対応、データは `window.POSTS` として
   インライン）。`tools/validate_site.py` で検証（エラー 0）
6. **パッケージと公開** — Windows 標準 `tar` でフォルダ別にパッケージ化
   （raw / site / tools）。md ドキュメントはディレクトリと一緒に配布。
   100 MB 超のパッケージは GitHub Releases 経由

## ディレクトリ構成

```
rsa2026nov/
├── raw/                          生データ（成果物）
│   ├── submissions.json          全投稿（Pushshift 形式のフィールドを保持）
│   ├── comments.json             全コメント
│   ├── media/                    投稿 ID ごとに整理 <post_id>/<file>
│   ├── media_index.json          URL → ローカルパス対応表（状態と理由付き）
│   ├── dead_links.json           全失敗メディア（HTTP 状態 / 理由付き）
│   ├── media_av_scan.json        動画/音声の一覧（magic-byte 検証済み）
│   ├── media_av_review.txt       人による審査ワークシート
│   ├── media_compressed/         デプロイ用圧縮コピー（原本は media/ に保持）
│   ├── media_substitutes.json    サイト用メディア置換マップ
│   ├── removed_media.json        人による審査で除外されたファイル
│   ├── video_decisions.json      動画審査の決定
│   ├── stats.json                検証統計
│   ├── crosscheck_pullpush.json  PullPush 交叉検査記録（未実施、後述）
│   ├── subreddit_info.json       サブレディット説明とルール（原文のまま）
│   └── .inprogress/              クロール中間ファイル（成果物外）
├── site/                         閲覧用静的サイト（成果物）
│   ├── index.html                一覧: 検索 / 並び替え / フレア絞り込み
│   ├── about.html                本アーカイブについて
│   ├── post/<id>.html            投稿ごとのページ（本文 / メディア / コメントツリー）
│   └── assets/                   スタイル、三言語スクリプト、ローカルメディア
├── tools/                        全スクリプト（tools パッケージとして同梱）
├── README.md / README_CN.md / README_JA.md   ドキュメント（英/中/日）
├── UPDATE.md / UPDATE_CN.md / UPDATE_JA.md   変更ログ（英/中/日）
├── video_review.md               動画審査リスト（英訳版）
├── video_review_CN.md             動画審査リスト（中文原文）
├── video_review_JA.md             動画審査リスト（日本語訳）
```

## 閲覧方法

`r-rorochan_1999_site_202611.tar.gz` を展開し、`index.html` を開く
（ダブルクリック）だけで閲覧できます。完全静的ページで、`file://`
プロトコルで直接開け、オフラインで全機能が動作します：

- **サブレディット情報ページ**（`subreddit.html`）: コミュニティ説明、
  作成日付、10 件のルールとモデレーターを原文のまま掲載
- **ユーザー名リンク**: 任意のユーザー名（投稿・コメント・一覧）を
  クリックすると Reddit のプロフィールを新規タブで開く
- **ページ / 瀑布流**: 一覧と投稿ページのコメントは、ページ分割
  （25 件/頁）と無限スクロールを切替可能、設定はブラウザの
  localStorage に保存
- **検索**: タイトル / 本文 / 投稿者キーワードで絞り込み、
  大文字小文字を区別しない
- **並び替え**: 新着順 / 古い順 / 高評価順 / 低評価順
- **絞り込み**: フレア（flair）複数選択、「メディアあり」トグルと
  組み合わせ可能
- **三言語 UI**: 中文 / English / 日本語（右上で切替、設定はブラウザの
  localStorage に保存、初回はブラウザ言語を自動検出）
- **日付**: 常に絶対日付（YYYY-MM-DD）
- 削除された投稿はタイトルに取り消し線 + 「削除済み」タグを表示

保存できなかったメディアには、不可となった具体的な理由（ソース削除、
動画形式は画像プロキシ経由で取得不可、人による審査での除外など）が
プレースホルダに表示されます。

## センシティブな内容の扱い

- **事件の実況動画・音声そのものは一切成果物に含めない**: 動画は
  1 本ずつ人による審査を行い（`video_review_CN.md`、英訳
  `video_review.md`・日訳 `video_review_JA.md`）、除外を
  指定された 6 件（1vzchqi、iey3u4、ioqdkl、ix4wpm、jnkw33、kvr2s9）は
  一切ダウンロードせず、そのサムネイルも除去しました
  （`raw/removed_media.json`）
- 保存した 18 本の動画はすべて人による審査で無害と判定されたもの
  （追悼、歌ってみた、描画過程など）です。さらに 23 本は再試行の結果、
  ソースで削除済み（リンク切れ）と確認、1 本は審査判断により取得断念
  （ソースのメディア破損）、2 本（v71dzv、or0cpw）は著作権リスクの
  可能性によりサムネイルとともに削除しました
- **音声**: 保存済み 18 本のうち 15 本には元の音声トラックがあります
  （2026-12-19 に v.redd.it の DASH 独立音声ストリームを mp4 へロスレス
  合成、`raw/audio_merge.json` 参照）。残り 3 本（ivluuy、jlz7dc、
  jlz7q4）はソースのアップロード自体に音声トラックがなく無音のまま
- その他の全内容（事件に関する深刻な議論を含む）はそのままアーカイブし、
  追加の内容審査は行っていません

## 既知の制限

1. `raw/.inprogress/` はクロール中間ファイル（最終 JSON と重複）で
   パッケージから除外。`raw/` のその他は最終成果物
2. 224 件のメディアがリンク切れまたは除外（ソース削除 / 人による審査
   で除外 / 著作権リスクで削除）。理由は `raw/dead_links.json` に一件ずつ記録
3. PullPush によるフィールド交叉検査は未実施: api.pullpush.io がクロール
   環境から到達不能（接続リセット）のため。代わりに Arctic Shift 自身の
   集計統計で検証（行数・年次バケットが完全一致）、`raw/stats.json` 参照
4. クロール環境では reddit 系ドメイン（i.redd.it など）への直接接続が
   ネットワーク層で遮断される期間があり、この間の一部画像は公開画像
   プロキシ images.weserv.nl 経由で取得。動画は後にネットワークプロキシ
   環境で取得（除外分を除く）。早期に失敗した項目は後のラウンドで
   再検証・記録済み

## 再現手順

```powershell
# ネットワークプロキシ環境で実行（実際のプロキシを指定）
$env:HTTP_PROXY="http://proxy:port"; $env:HTTPS_PROXY="http://proxy:port"
py tools\fetch_arctic_shift.py    # 段階 1: テキストクロール
py tools\verify_stats.py          # データ検証
py tools\download_media.py        # 段階 2: メディアクロール
                                   # （video_decisions.json を尊重）
py tools\scan_media.py            # 動画/音声スキャン
py tools\build_site.py            # 段階 3: サイト生成
py tools\validate_site.py         # サイト検証
py tools\prepackage_report.py     # パッケージ前レポート
# パッケージ化（Windows 標準 tar）。raw / site / tools 各フォルダの
# 全ファイルはそれぞれ対応する tar.gz に含まれ、md ドキュメントは
# パッケージ外（ディレクトリと一緒に配布）
tar -czf r-rorochan_1999_raw_202611.tar.gz -C C:\DSED\rsa2026nov ^
    --exclude .inprogress raw
tar -czf r-rorochan_1999_site_202611.tar.gz -C C:\DSED\rsa2026nov site
tar -czf r-rorochan_1999_tools_202611.tar.gz -C C:\DSED\rsa2026nov tools
```

## 配布パッケージ

- `r-rorochan_1999_raw_202611.tar.gz`: `raw/` フォルダの**全**ファイル
  （中間ディレクトリ `.inprogress/` を除く）＝完全な原始データ
- `r-rorochan_1999_site_202611.tar.gz`: `site/` フォルダの**全**ファイル
  ＝閲覧可能な静的サイト
- `r-rorochan_1999_tools_202611.tar.gz`: `tools/` フォルダの**全**ファイル
  ＝クロール / ビルド / 検証の全スクリプト
- このディレクトリの `README*.md`・`UPDATE*.md`・`video_review*.md` は
  ドキュメントであり、いかなる tar.gz にも含まれない（ディレクトリと
  一緒に配布）
