# -*- coding: utf-8 -*-
"""全量扫描 02/03/05 资料中的考核表述一致性（排除数字人版与存档目录）。"""
import glob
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

OLD_PAT = ["课中任务", "课堂表现", "工单任务（50%）", "工单50%", "50%×工单", "20%×课中", "出勤与课堂表现（10%）+"]
NEW_PAT = ["小组项目", "出勤与表现", "工单任务（40%）", "工单40%"]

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
    low = path
    return any(d in low for d in EXCLUDE_DIR)


def main():
    verbose = "--v" in sys.argv
    old_total = 0
    files_checked = 0
    for c in COURSES:
        for root, dirs, files in os.walk(os.path.join(BASE, c)):
            for fn in files:
                if not fn.lower().endswith(".docx") or fn.startswith("~$"):
                    continue
                f = os.path.join(root, fn)
                if excluded(f):
                    continue
                try:
                    doc = Document(f)
                except Exception as e:
                    print("!! 打不开", f, e)
                    continue
                files_checked += 1
                hits = {}
                for p in iter_pars(doc):
                    txt = p.text
                    for pat in OLD_PAT:
                        if pat in txt:
                            hits[pat] = hits.get(pat, 0) + txt.count(pat)
                if hits:
                    old_total += sum(hits.values())
                    print("残留", fn, hits)
    print(f"检查文件数: {files_checked}")
    print(f"旧考核表述总残留: {old_total}")


if __name__ == "__main__":
    main()
