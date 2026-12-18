#!/usr/bin/env python3
"""Round 8 docs: tools package, README line-width restoration."""
import io
import os

ROOT = r"C:\DSED\rsa2026nov"

UPDATES = {
    "UPDATE_CN.md": """

## 第 8 轮（2026-11-11）：tools 独立打包、README 行宽恢复

### 完成

- **新增 tools 交付包**：`r-rorochan_1999_tools_202611.tar.gz`（约 0.1 MB，
  25 个文件），包含 `tools/` 全部脚本与运行日志（仅排除 Python 缓存
  `__pycache__`）。至此 raw / site / tools 三个文件夹各有独立 tar.gz，
  每个文件夹的全部文件都在对应包内；md 文档不打包、随目录分发
- **README 新增"交付包说明"章节**（三语），逐一说明各 tar.gz 的内容范围
  与排除项；复现方法的打包命令加入 tools 行
- **README_CN.md 行宽恢复为标准宽度**：之前多处长段未换行（最宽达 306
  显示列），统一重排为不超过 88 显示列（与英文版一致）；目录树过长行
  的注释精简，树的注释列对齐不变。README_JA.md 同步修正残余宽行
""",
    "UPDATE.md": """

## Round 8 (2026-11-11): separate tools package, README line-width restoration

### Done

- **New tools distribution package**: `r-rorochan_1999_tools_202611.tar.gz`
  (about 0.1 MB, 25 files) containing every script and run log of `tools/`
  (only the Python cache `__pycache__` is excluded). Each of the raw / site /
  tools folders now has its own tar.gz containing all of its files; the md
  documentation is not packaged and ships with the directory
- **README gained a "Distribution packages" section** (trilingual) listing
  what each tar.gz contains and its exclusions; the packaging commands in
  the reproduction section gained a tools line
- **README_CN.md line width restored to the standard width**: several long
  paragraphs were unwrapped (up to 306 display columns); all are now
  re-wrapped to at most 88 display columns (matching the English version).
  Overlong comments in the directory tree were shortened without changing
  the tree's comment alignment. Residual wide lines in README_JA.md fixed
""",
    "UPDATE_JA.md": """

## 第 8 ラウンド（2026-11-11）: tools パッケージ独立化、README 行幅の修正

### 完了

- **tools 配布パッケージを新設**: `r-rorochan_1999_tools_202611.tar.gz`
  （約 0.1 MB、25 ファイル）。`tools/` の全スクリプトと実行ログを
  含む（Python キャッシュ `__pycache__` のみ除外）。これにより raw /
  site / tools 各フォルダに独立した tar.gz が揃い、各フォルダの全
  ファイルが対応するパッケージに入った。md ドキュメントはパッケージ
  化せずディレクトリと一緒に配布
- **README に「配布パッケージ」節を追加**（三言語）。各 tar.gz の内容
  と除外項目を明記。再現手順のパッケージ化コマンドに tools 行を追加
- **README_CN.md の行幅を標準に復元**: 以前は長い段落が折り返されて
  おらず（最大 306 表示カラム）、全て 88 表示カラム以下（英語版と
  同基準）に再折り返し。ディレクトリツリーの过长注释を短縮し、
  ツリーの注释列の整列は維持。README_JA.md の残る長行も修正
""",
}

for fn, text in UPDATES.items():
    p = os.path.join(ROOT, fn)
    t = io.open(p, encoding="utf-8").read()
    marker = {"UPDATE_CN.md": "第 8 轮", "UPDATE.md": "Round 8",
              "UPDATE_JA.md": "第 8 ラウンド"}[fn]
    if marker in t:
        print(f"UPDATE {fn}: already present, skipped")
        continue
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(t.rstrip("\n") + text)
    print(f"UPDATE {fn}: appended")
