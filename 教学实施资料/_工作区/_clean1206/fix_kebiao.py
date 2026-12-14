# -*- coding: utf-8 -*-
"""把 02 任务单里遗留的「课堂表现」统一改成「出勤与表现」。"""
import glob
import os
import sys

ROOT = r"D:\工业互联网应用2026~2027第一学期（前八周）\2026级\《程序设计基础》\《程序设计基础》-任务单"
BK = r"D:\Python编程实战\教学实施资料\_工作区\_clean1206"

from docx import Document  # noqa: E402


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
    apply = "--apply" in sys.argv
    files = sorted(glob.glob(os.path.join(ROOT, "*.docx")))
    total = 0
    for f in files:
        name = os.path.basename(f)
        if name.startswith("~$"):
            continue
        doc = Document(f)
        cnt = 0
        for p in iter_pars(doc):
            if "课堂表现" in p.text:
                cnt += p.text.count("课堂表现")
                if apply:
                    rep_runs(p, "课堂表现", "出勤与表现")
        if cnt:
            total += cnt
            print(("FIX  " if apply else "FOUND") + f" {name} x{cnt}")
            if apply:
                bk = os.path.join(BK, "kebiao_backup_" + name)
                if not os.path.exists(bk):
                    os.replace(f, bk) if False else None
                    import shutil
                    shutil.copy2(f, bk)
                doc.save(f)
    print("总命中:", total, "| 已写盘" if apply else "| 仅扫描")


if __name__ == "__main__":
    main()
