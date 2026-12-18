import io
import os

ROOT = r"C:\DSED\rsa2026nov"

EDITS = {
    "README.md": [
        ("README.md / README_CN.md / README_JA.md    this file (zh / en / ja)",
         "README.md / README_CN.md / README_JA.md    this README (en) + Chinese and Japanese"),
        ("UPDATE.md / UPDATE_CN.md / UPDATE_JA.md     changelog (zh / en / ja)",
         "UPDATE.md / UPDATE_CN.md / UPDATE_JA.md     changelog (en) + Chinese and Japanese"),
    ],
    "README_CN.md": [
        # CJK variants handled by substring replace below
    ],
    "README_JA.md": [],
    "UPDATE.md": [],
}

# The CN tree line ends with "本文件（中/英/日）"; JA with "本ファイル（中/英/日）".
def generic_fix(t, fn):
    t = t.replace("README.md / README_CN.md / README_JA.md    this file (zh / en / ja)",
                  "README.md / README_CN.md / README_JA.md    this README (en) + zh / ja")
    # tree comment trailing text in CN / JA files
    t = t.replace("本文件（中/英/日）", "本文件 = 英文版（README.md）；中文版 README_CN.md；日文版 README_JA.md")
    t = t.replace("本ファイル（中/英/日）", "本ファイル = 英語版（README.md）；中国語版 README_CN.md；日本語版 README_JA.md")
    # update files: line in CN "变更日志（中/英/日）" and JA "変更ログ（中/英/日）"
    t = t.replace("变更日志（中/英/日）", "变更日志 = 英文版（UPDATE.md）；中文版 UPDATE_CN.md；日文版 UPDATE_JA.md")
    t = t.replace("変更ログ（中/英/日）", "変更ログ = 英語版（UPDATE.md）；中国語版 UPDATE_CN.md；日本語版 UPDATE_JA.md")
    # EN tree lines in README.md and UPDATE.md
    t = t.replace("UPDATE.md / UPDATE_CN.md / UPDATE_JA.md     changelog (zh / en / ja)",
                  "UPDATE.md / UPDATE_CN.md / UPDATE_JA.md     changelog (en) + zh / ja")
    # UPDATE_EN section wording in UPDATE.md (EN changelog "Other languages" line is fine)
    return t


for fn in ("README.md", "README_CN.md", "README_JA.md",
           "UPDATE.md", "UPDATE_CN.md", "UPDATE_JA.md"):
    p = os.path.join(ROOT, fn)
    with io.open(p, "r", encoding="utf-8") as f:
        t = f.read()
    for a, b in EDITS.get(fn, []):
        t = t.replace(a, b)
    t = generic_fix(t, fn)
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(t)
    print("fixed", fn)
