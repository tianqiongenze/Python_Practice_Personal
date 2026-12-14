# -*- coding: utf-8 -*-
"""按 PDF 实测页码同步三个课程标准目录的缓存页码。
页码口径 = PDF 物理页码（与页脚「- N -」一致）。"""
import os
import re
import shutil
import subprocess
import sys

import pymupdf
from docx import Document

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
BK = r"D:\Python编程实战\教学实施资料\_工作区\_clean1206"
SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
OUT = "pdfcheck"

FILES = {
    "02": os.path.join(BASE, r"2026级\《程序设计基础》\《程序设计基础》-课程标准\工业互联网应用专业《程序设计基础》课程标准.docx"),
    "03": os.path.join(BASE, r"2025级\《Python程序设计》\《Python程序设计》-课程标准\工业互联网应用专业《Python程序设计》课程标准.docx"),
    "05": os.path.join(BASE, r"2026级\《AI技术应用基础》\《AI技术应用基础》-课程标准\工业互联网应用专业《AI技术应用基础》课程标准.docx"),
}


def convert(path):
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_rs",
                    "--headless", "--norestore", "--convert-to", "pdf",
                    "--outdir", OUT, path], capture_output=True, timeout=300)
    return os.path.join(OUT, os.path.splitext(os.path.basename(path))[0] + ".pdf")


def page_texts(pdf):
    d = pymupdf.open(pdf)
    texts = [re.sub(r"^-\d+-", "", re.sub(r"\s+", "", p.get_text())) for p in d]
    d.close()
    return texts


def main():
    apply = "--apply" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    for k, path in FILES.items():
        doc = Document(path)
        pdf = convert(path)
        if not os.path.exists(pdf):
            print(k, "转换失败")
            continue
        texts = page_texts(pdf)

        # 目录页索引（含 .... 的页）
        toc_idx = [i for i, t in enumerate(texts) if "...." in t]
        body_start = (max(toc_idx) + 1) if toc_idx else 1

        entries = []
        for p in doc.paragraphs:
            t = p.text.strip()
            m = re.match(r"^(.*)\t(\d+)$", t)
            if m:
                entries.append((p, m.group(1).strip(), int(m.group(2))))

        changed = 0
        report = []
        for p, title, old in entries:
            key = re.sub(r"\s+", "", title)
            found = None
            for i in range(body_start, len(texts)):
                if key in texts[i]:
                    found = i + 1  # 1-based 物理页码
                    break
            if found is None:
                report.append((title, old, None))
                continue
            if found != old:
                changed += 1
                report.append((title, old, found))
                if apply:
                    runs = p.runs
                    # 定位含末尾页码的 run
                    for r in reversed(runs):
                        if re.search(r"\d+$", r.text):
                            r.text = re.sub(r"\d+$", str(found), r.text)
                            break
                    # 同步 PAGEREF 域的缓存结果 run（域结果紧随 separate 之后）
                    for it in p._element.iter(W + "instrText"):
                        if "PAGEREF" in (it.text or ""):
                            sib = it.getnext()
                            # 简化：域结果已在可 runs 内，无需另改
                            break
            else:
                report.append((title, found, found))

        print(f"{k}: 条目 {len(entries)}, 需改 {changed}, 目录页 {len(toc_idx)}, 总页 {len(texts)}")
        for title, old, new in report:
            if old != new:
                print(f"    {title}: {old} -> {new}")
        if apply and changed:
            bk = os.path.join(BK, "tocnum_backup_" + k + ".docx")
            if not os.path.exists(bk):
                shutil.copy2(path, bk)
            doc.save(path)
            print("   已写回")


if __name__ == "__main__":
    main()
