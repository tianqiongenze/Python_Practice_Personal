# -*- coding: utf-8 -*-
"""修正任务单里「安全准入。。六步」的双句号。"""
import glob
import os
import shutil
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
    total = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "*.docx"))):
        fn = os.path.basename(f)
        if fn.startswith("~$"):
            continue
        doc = Document(f)
        n = 0
        for p in iter_pars(doc):
            if "。。六步" in p.text:
                n += p.text.count("。。六步")
                if apply:
                    rep_runs(p, "。。六步", "。六步")
            if "。。" in p.text and "。。六步" not in p.text:
                for seg in p.text.split("。。")[:-1]:
                    print("  其他双句号:", fn, repr(seg[-25:] + "。。"))
        if n:
            total += n
            print(("FIX  " if apply else "FOUND"), fn, f"x{n}")
            if apply:
                bk = os.path.join(BK, "kebiao2_backup_" + fn)
                if not os.path.exists(bk):
                    shutil.copy2(f, bk)
                doc.save(f)
    print("总命中:", total)


if __name__ == "__main__":
    main()
