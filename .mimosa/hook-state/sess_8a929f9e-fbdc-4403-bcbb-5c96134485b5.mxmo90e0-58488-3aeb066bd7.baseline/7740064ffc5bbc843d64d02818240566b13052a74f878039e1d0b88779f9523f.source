# -*- coding: utf-8 -*-
"""修正：
1) 02 任务单里被误替换的「出勤与出勤与表现」→「出勤与表现」
2) 03/05 授课计划表里「课堂10%」→「出勤与表现10%」
"""
import glob
import os
import shutil

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
BK = r"D:\Python编程实战\教学实施资料\_工作区\_clean1206"

from docx import Document  # noqa: E402

TARGETS = [
    # (glob 目录, 文件名匹配, 旧串, 新串)
    (os.path.join(BASE, r"2026级\《程序设计基础》\《程序设计基础》-任务单"), "*.docx",
     "出勤与出勤与表现", "出勤与表现"),
    (os.path.join(BASE, r"2025级\《Python程序设计》\《Python程序设计》-授课计划"), "*.docx",
     "课堂10%", "出勤与表现10%"),
    (os.path.join(BASE, r"2026级\《AI技术应用基础》\《AI技术应用基础》-授课计划"), "*.docx",
     "课堂10%", "出勤与表现10%"),
]


def rep_runs(par, old, new):
    if old not in par.text:
        return False
    for r in par.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return True
    full = par.text.replace(old, new)
    if par.runs:
        par.runs[0].text = full
        for r in par.runs[1:]:
            r._element.getparent().remove(r._element)
    return True


def iter_pars(doc):
    for p in doc.paragraphs:
        yield p
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p


def main():
    import sys
    apply = "--apply" in sys.argv
    total = 0
    for d, pat, old, new in TARGETS:
        for f in sorted(glob.glob(os.path.join(d, pat))):
            fn = os.path.basename(f)
            if fn.startswith("~$"):
                continue
            doc = Document(f)
            n = 0
            for p in iter_pars(doc):
                if old in p.text:
                    n += p.text.count(old)
                    if apply:
                        rep_runs(p, old, new)
            if n:
                total += n
                print(("FIX  " if apply else "FOUND"), fn, f"{old}->{new} x{n}")
                if apply:
                    bk = os.path.join(BK, "kebiao2_backup_" + fn)
                    if not os.path.exists(bk):
                        shutil.copy2(f, bk)
                    doc.save(f)
    print("总命中:", total)


if __name__ == "__main__":
    main()
