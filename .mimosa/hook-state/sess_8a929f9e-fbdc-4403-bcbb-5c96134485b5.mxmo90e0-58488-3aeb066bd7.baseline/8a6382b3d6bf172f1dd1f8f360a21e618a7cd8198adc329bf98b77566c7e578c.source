# -*- coding: utf-8 -*-
"""提交审核标准统一修复：
1) 03 课程标准通过标准：综合成绩70分及以上 → 60分及以上；
   等级带 D/E（不通过）<70 → 与 ≥60 通过口径对齐（C中 70-79 / D及格 60-69 / E不通过 <60）。
2) 03(8份)+05(14份) 任务单达标线公式补全（原生成时为空：「达标线：。六步中…」），
   补全为统一口径：综合成绩＝10%×出勤与表现＋30%×小组项目＋40%×工单任务＋20%×终结性考核；≥60 分且无安全红线否决。
"""
import glob
import os
import shutil
import sys

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
BK = r"D:\Python编程实战\教学实施资料\_工作区\_clean1206"

from docx import Document  # noqa: E402

KC03 = os.path.join(BASE, r"2025级\《Python程序设计》\《Python程序设计》-课程标准\工业互联网应用专业《Python程序设计》课程标准.docx")
TASKS = [
    os.path.join(BASE, r"2025级\《Python程序设计》\《Python程序设计》-任务单"),
    os.path.join(BASE, r"2026级\《AI技术应用基础》\《AI技术应用基础》-任务单"),
]

OLD_PASS = "2.综合成绩70分及以上；缺课不超过10%。"
NEW_PASS = "2.综合成绩60分及以上；缺课不超过10%。"
OLD_BAND = "等级：A（优秀）90-100；B（良好）80-89；C（及格）70-79；D/E（不通过）<70，建议补考或重修。"
NEW_BAND = "等级：A（优秀）90-100；B（良好）80-89；C（中）70-79；D（及格）60-69；E（不通过）<60，建议补考或重修。"
OLD_DL = "达标线：。六步中任一环节"
NEW_DL = ("达标线：综合成绩＝10%×出勤与表现＋30%×小组项目＋40%×工单任务＋20%×终结性考核；"
          "综合成绩≥60分且无任何安全红线一票否决记录即为通过。六步中任一环节")


def rep_runs(par, old, new):
    if old not in par.text:
        return 0
    n = par.text.count(old)
    if all(old not in r.text for r in par.runs):
        full = par.text.replace(old, new)
        par.runs[0].text = full
        for r in par.runs[1:]:
            r._element.getparent().remove(r._element)
        return n
    done = 0
    for r in par.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            done += r.text.count(new)
            if done >= n:
                break
    return n


def iter_pars(doc):
    for p in doc.paragraphs:
        yield p
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p


def fix(path, pairs, bk_prefix):
    fn = os.path.basename(path)
    doc = Document(path)
    total = 0
    for old, new in pairs:
        for p in iter_pars(doc):
            if old in p.text:
                total += rep_runs(p, old, new)
    if total:
        bk = os.path.join(BK, bk_prefix + "_" + fn)
        if not os.path.exists(bk):
            shutil.copy2(path, bk)
        doc.save(path)
    return total


def main():
    apply = "--apply" in sys.argv
    if not apply:
        # 干跑：只统计
        def dry(path, pairs):
            doc = Document(path)
            n = 0
            for old, _ in pairs:
                for p in iter_pars(doc):
                    if old in p.text:
                        n += p.text.count(old)
            return n
        print("[干跑] 03课标 通过标准:", dry(KC03, [(OLD_PASS, NEW_PASS)]))
        print("[干跑] 03课标 等级带:", dry(KC03, [(OLD_BAND, NEW_BAND)]))
        n = 0
        files = 0
        for d in TASKS:
            for f in glob.glob(os.path.join(d, "*.docx")):
                if os.path.basename(f).startswith("~$"):
                    continue
                k = dry(f, [(OLD_DL, NEW_DL)])
                if k:
                    files += 1
                    n += k
        print(f"[干跑] 任务单达标线空公式: {files} 份, 命中 {n}")
        return

    n1 = fix(KC03, [(OLD_PASS, NEW_PASS), (OLD_BAND, NEW_BAND)], "threshold_backup")
    print("03课程标准: 替换", n1, "处")

    total = 0
    files = 0
    for d in TASKS:
        for f in sorted(glob.glob(os.path.join(d, "*.docx"))):
            fn = os.path.basename(f)
            if fn.startswith("~$") or "仓库原件留存" in f:
                continue
            k = fix(f, [(OLD_DL, NEW_DL)], "threshold_backup")
            if k:
                files += 1
                total += k
                print("  达标线补全:", fn)
    print(f"任务单达标线补全: {files} 份, 共 {total} 处")


if __name__ == "__main__":
    main()
