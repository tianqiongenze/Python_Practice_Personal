# -*- coding: utf-8 -*-
"""剥离课程标准中的 w:framePr（WPS 重存带回，LibreOffice 下导致封面空白/页数爆炸）。
保留 WPS 新增的字体嵌入。"""
import os
import shutil
import subprocess
import sys

from docx import Document
from docx.oxml.ns import qn

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
BK = r"D:\Python编程实战\教学实施资料\_工作区\_clean1206"
SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
OUT = "pdfcheck"

FILES = {
    "02": os.path.join(BASE, r"2026级\《程序设计基础》\《程序设计基础》-课程标准\工业互联网应用专业《程序设计基础》课程标准.docx"),
    "03": os.path.join(BASE, r"2025级\《Python程序设计》\《Python程序设计》-课程标准\工业互联网应用专业《Python程序设计》课程标准.docx"),
    "05": os.path.join(BASE, r"2026级\《AI技术应用基础》\《AI技术应用基础》-课程标准\工业互联网应用专业《AI技术应用基础》课程标准.docx"),
}


def strip_framepr(path):
    doc = Document(path)
    n = 0
    for p in doc.paragraphs:
        pPr = p._element.find(qn("w:pPr"))
        if pPr is None:
            continue
        for fr in pPr.findall(qn("w:framePr")):
            pPr.remove(fr)
            n += 1
    # 表格内段落
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    pPr = p._element.find(qn("w:pPr"))
                    if pPr is None:
                        continue
                    for fr in pPr.findall(qn("w:framePr")):
                        pPr.remove(fr)
                        n += 1
    return doc, n


def convert(path):
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_strip",
                    "--headless", "--norestore", "--convert-to", "pdf",
                    "--outdir", OUT, path], capture_output=True, timeout=300)
    return os.path.join(OUT, os.path.splitext(os.path.basename(path))[0] + ".pdf")


def check(pdf):
    import pymupdf
    d = pymupdf.open(pdf)
    pages = d.page_count
    links = sum(1 for pg in d for l in pg.get_links() if l.get("kind") == pymupdf.LINK_GOTO)
    cover = d[0].get_text().replace(" ", "").replace("\n", "")
    imprint = "编印" in cover
    d.close()
    return pages, links, imprint


def main():
    apply = "--apply" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    for k, path in FILES.items():
        doc, n = strip_framepr(path)
        test = os.path.join(OUT, f"strip_{k}.docx")
        shutil.copy2(path, test)
        doc.save(test)
        pdf = convert(test)
        if os.path.exists(pdf):
            pages, links, imprint = check(pdf)
            print(f"{k}: 剥离 framePr {n} 处 → 渲染 {pages} 页, 链接 {links}, 编印行{'可见' if imprint else '不可见'}")
            if apply and pages <= 20 and links == 23:
                bk = os.path.join(BK, f"framepr_backup_{k}.docx")
                if not os.path.exists(bk):
                    shutil.copy2(path, bk)
                shutil.copy2(test, path)
                print(f"   已写回 {k}")
        else:
            print(f"{k}: 转换失败")
        os.remove(test)


if __name__ == "__main__":
    main()
