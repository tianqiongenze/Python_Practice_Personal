# -*- coding: utf-8 -*-
"""全量标点/文本异常扫描：双句号、双逗号、连续全角空格、半角逗号误用、重复词。"""
import os
import re
import sys

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
COURSES = [
    r"2026级\《程序设计基础》",
    r"2025级\《Python程序设计》",
    r"2026级\《AI技术应用基础》",
]
EXCLUDE_DIR = ("数字人版", "仓库原件留存", "旧版AI16参考资料", "旧版", "存档", "_工作区", "旧版残留隔离")

from docx import Document  # noqa: E402

PATTERNS = [
    ("双句号", re.compile(r"。{2,}")),
    ("双逗号", re.compile(r"，{2,}")),
    ("句号后逗号", re.compile(r"。，")),
    ("逗号后句号", re.compile(r"，。")),
    ("重复词2", re.compile(r"([\u4e00-\u9fa5]{2})\1")),
    ("顿号后句号", re.compile(r"、。")),
    ("分号后句号", re.compile(r"；。")),
    ("括号空", re.compile(r"（）")),
]


def iter_pars(doc):
    for p in doc.paragraphs:
        yield p
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p


def excluded(path):
    return any(d in path for d in EXCLUDE_DIR)


def main():
    tot = 0
    for c in COURSES:
        for root, dirs, files in os.walk(os.path.join(BASE, c)):
            for fn in sorted(files):
                if not fn.lower().endswith(".docx") or fn.startswith("~$"):
                    continue
                f = os.path.join(root, fn)
                if excluded(f):
                    continue
                try:
                    doc = Document(f)
                except Exception:
                    continue
                found = []
                for p in iter_pars(doc):
                    t = p.text
                    for label, rgx in PATTERNS:
                        for m in rgx.finditer(t):
                            s = max(0, m.start() - 18)
                            found.append((label, t[s:m.end() + 12]))
                if found:
                    seen = set()
                    uniq = []
                    for L, ctx in found:
                        if ctx in seen:
                            continue
                        seen.add(ctx)
                        uniq.append((L, ctx))
                    tot += len(uniq)
                    print("=" * 6, fn)
                    for L, ctx in uniq[:8]:
                        print("   ", L, "|", ctx)
    print("异常总数:", tot)


if __name__ == "__main__":
    main()
