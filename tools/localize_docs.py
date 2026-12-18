import io
import os

ROOT = r"C:\DSED\rsa2026nov"

LANG_LINE = {
    "README": "[中文](README_CN.md) | [English](README.md) | [日本語](README_JA.md)",
    "UPDATE": "[中文](UPDATE_CN.md) | [English](UPDATE.md) | [日本語](UPDATE_JA.md)",
}


def read(p):
    with io.open(p, "r", encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(s)


def insert_after_title(text, line):
    """Insert the language line right after the first H1 title."""
    lines = text.split("\n")
    for i, l in enumerate(lines):
        if l.startswith("# "):
            lines.insert(i + 1, "")
            lines.insert(i + 2, line)
            return "\n".join(lines)
    return line + "\n\n" + text


files = {
    "README.md": "README",
    "README_CN.md": "README",
    "README_JA.md": "README",
    "UPDATE.md": "UPDATE",
    "UPDATE_CN.md": "UPDATE",
    "UPDATE_JA.md": "UPDATE",
}

for fn, family in files.items():
    p = os.path.join(ROOT, fn)
    t = read(p)
    # fix internal file references (EN is now the default README.md / UPDATE.md)
    t = t.replace("README_CN.md / README_EN.md / README_JA.md",
                  "README.md / README_CN.md / README_JA.md")
    t = t.replace("UPDATE_CN.md / UPDATE_EN.md / UPDATE_JA.md",
                  "UPDATE.md / UPDATE_CN.md / UPDATE_JA.md")
    t = t.replace("README_EN.md", "README.md").replace("UPDATE_EN.md", "UPDATE.md")
    # insert language links after the title (idempotent guard)
    if LANG_LINE[family] not in t:
        t = insert_after_title(t, LANG_LINE[family])
    write(p, t)
    print("processed", fn)

# verify
for fn in files:
    t = read(os.path.join(ROOT, fn))
    assert ("README_EN" not in t) and ("UPDATE_EN" not in t), fn
print("all EN.md references replaced; language links inserted")
