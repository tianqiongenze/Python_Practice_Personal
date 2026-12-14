# -*- coding: utf-8 -*-
"""把课程标准目录条目行距从 594 exact(29.7pt) 收紧到 520 exact(26pt)，
使 23 条目录回到单页，避免溢出到第二页。"""
import os
import re
import shutil
import subprocess
import sys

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

LINE = "520"


def convert(path):
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_tx",
                    "--headless", "--norestore", "--convert-to", "pdf",
                    "--outdir", OUT, path], capture_output=True, timeout=300)
    return os.path.join(OUT, os.path.splitext(os.path.basename(path))[0] + ".pdf")


def toc_page_count(pdf):
    import pymupdf
    d = pymupdf.open(pdf)
    n = 0
    for i, pg in enumerate(d):
        if "...." in pg.get_text():
            n += 1
        elif n:
            break
    total = d.page_count
    d.close()
    return n, total


def main():
    apply = "--apply" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    for k, path in FILES.items():
        doc = Document(path)
        cnt = 0
        for p in doc.paragraphs:
            t = p.text.strip()
            if "\t" in t and re.search(r"\t\d+$", t):
                sp = p._element.find(".//" + W + "spacing")
                if sp is not None:
                    sp.set(W + "line", LINE)
                    sp.set(W + "lineRule", "exact")
                    cnt += 1
        test = path.replace(".docx", ".t.docx")
        shutil.copy2(path, test)
        doc.save(test)
        pdf = convert(test)
        tp, total = toc_page_count(pdf) if os.path.exists(pdf) else (-1, -1)
        print(f"{k}: 调整 {cnt} 条, 目录占 {tp} 页, 总页 {total}")
        if apply and tp == 1:
            bk = os.path.join(BK, "tocline_backup_" + k + ".docx")
            if not os.path.exists(bk):
                shutil.copy2(path, bk)
            shutil.copy2(test, path)
            print("   已写回")
        os.remove(test)


if __name__ == "__main__":
    main()
