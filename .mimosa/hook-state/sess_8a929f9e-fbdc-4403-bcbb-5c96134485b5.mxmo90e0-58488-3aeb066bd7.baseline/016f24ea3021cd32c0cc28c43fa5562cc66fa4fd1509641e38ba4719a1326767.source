# -*- coding: utf-8 -*-
"""核对考核口径：打印每份含考核表述的上下文行。"""
import glob
import os

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
COURSES = [
    r"2026级\《程序设计基础》",
    r"2025级\《Python程序设计》",
    r"2026级\《AI技术应用基础》",
]
EXCLUDE_DIR = ("数字人版", "仓库原件留存", "旧版AI16参考资料", "旧版", "存档", "_工作区", "旧版残留隔离")
KEYS = ["综合成绩", "平时成绩", "过程性评价", "达标线", "终结性考核"]

from docx import Document  # noqa: E402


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
    only = None
    for a in ["--f"]:
        pass
    import sys
    if "--f" in sys.argv:
        only = sys.argv[sys.argv.index("--f") + 1]

    for c in COURSES:
        for root, dirs, files in os.walk(os.path.join(BASE, c)):
            for fn in sorted(files):
                if not fn.lower().endswith(".docx") or fn.startswith("~$"):
                    continue
                f = os.path.join(root, fn)
                if excluded(f):
                    continue
                if only and only not in fn:
                    continue
                doc = Document(f)
                lines = []
                for p in iter_pars(doc):
                    t = p.text.strip()
                    if any(k in t for k in KEYS) and ("%" in t):
                        lines.append(t)
                if lines:
                    print("=" * 8, fn)
                    seen = set()
                    for L in lines:
                        if L in seen:
                            continue
                        seen.add(L)
                        print("   ", L[:230])


if __name__ == "__main__":
    main()
