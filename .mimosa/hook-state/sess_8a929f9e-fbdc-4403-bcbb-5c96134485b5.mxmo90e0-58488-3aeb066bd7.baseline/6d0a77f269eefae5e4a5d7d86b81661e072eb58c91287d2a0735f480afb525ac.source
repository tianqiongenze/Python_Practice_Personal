# -*- coding: utf-8 -*-
"""扫描内部话语残留（非正式/过程性标注）。"""
import os
import re

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
COURSES = [
    r"2026级\《程序设计基础》",
    r"2025级\《Python程序设计》",
    r"2026级\《AI技术应用基础》",
]
EXCLUDE_DIR = ("数字人版", "仓库原件留存", "旧版AI16参考资料", "旧版", "存档", "_工作区", "旧版残留隔离")

from docx import Document  # noqa: E402

PATTERNS = [
    "版本状态", "法定件", "口径声明", "patch_docx", "应然", "自动统计",
    "学时差异披露", "待任课", "补充：", "内部修订", "草稿", "DRAFT", "FIXME", "TODO",
    "CodeBuddy", "WorkBuddy", "上课前需", "未用于课堂",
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
    total = 0
    files = 0
    for c in COURSES:
        for root, dirs, files_l in os.walk(os.path.join(BASE, c)):
            for fn in sorted(files_l):
                if not fn.lower().endswith(".docx") or fn.startswith("~$"):
                    continue
                f = os.path.join(root, fn)
                if excluded(f):
                    continue
                try:
                    doc = Document(f)
                except Exception:
                    continue
                files += 1
                hits = {}
                for p in iter_pars(doc):
                    t = p.text
                    for pat in PATTERNS:
                        if pat in t:
                            hits[pat] = hits.get(pat, 0) + t.count(pat)
                if hits:
                    total += sum(hits.values())
                    print(os.path.basename(f), hits)
    print(f"检查文件数: {files}, 内部话语残留: {total}")


if __name__ == "__main__":
    main()
