# -*- coding: utf-8 -*-
"""修复三个课程标准封面「编印」行被挤出页面的问题：
封面首段使用 line=2900 exact（145pt 固定行）作占位，加上「编印」前的 line=594 exact，
使「重庆现代制造职业学院 编印」落到页脚区之外。改为合理数值。
"""
import os
import shutil
import subprocess
import sys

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


def find_par(doc, text):
    for i, p in enumerate(doc.paragraphs[:30]):
        if p.text.strip() == text:
            return i
    return -1


def set_spacing(par, line=None, rule=None, before=None, after=None, first_line=None, first_chars=None):
    pPr = par._element.find(W + "pPr")
    sp = pPr.find(W + "spacing") if pPr is not None else None
    if sp is None:
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
        sp = OxmlElement("w:spacing")
        pPr.append(sp)
    if line is not None:
        sp.set(W + "line", str(line))
    if rule is not None:
        sp.set(W + "lineRule", rule)
    if before is not None:
        sp.set(W + "before", str(before))
    if after is not None:
        sp.set(W + "after", str(after))
    if first_line is not None:
        ind = pPr.find(W + "ind")
        if ind is not None:
            ind.set(W + "firstLine", str(first_line))
            if first_chars is not None:
                ind.set(W + "firstLineChars", str(first_chars))


def convert(path):
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_cv2",
                    "--headless", "--norestore", "--convert-to", "pdf",
                    "--outdir", OUT, path], capture_output=True, timeout=300)
    return os.path.join(OUT, os.path.splitext(os.path.basename(path))[0] + ".pdf")


def cover_has_imprint(pdf):
    import pymupdf
    d = pymupdf.open(pdf)
    t = d[0].get_text().replace(" ", "").replace("\n", "")
    n = d.page_count
    d.close()
    return ("编印" in t), n


def main():
    apply = "--apply" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    from docx import Document
    for k, path in FILES.items():
        doc = Document(path)
        i0 = 0  # 首段占位
        p0 = doc.paragraphs[i0]
        set_spacing(p0, line=400, rule="exact", before=0, after=0)

        idx = find_par(doc, "重庆现代制造职业学院 编印")
        if idx >= 0:
            # 前一段的空行恢复常规行距
            set_spacing(doc.paragraphs[idx - 1], line=240, rule="auto", before=0, after=0,
                        first_line=0, first_chars=None)
            set_spacing(doc.paragraphs[idx], before=0, after=0, first_line=640, first_chars=None)

        test = path.replace(".docx", ".test.docx")
        shutil.copy2(path, test)
        doc.save(test)
        pdf = convert(test)
        ok, pages = cover_has_imprint(pdf) if os.path.exists(pdf) else (False, -1)
        print(f"{k}: 编印行可见={ok} 页数={pages}")
        if apply and ok:
            bk = os.path.join(BK, "imprint_backup_" + str(k) + ".docx")
            if not os.path.exists(bk):
                shutil.copy2(path, bk)
            shutil.copy2(test, path)
            print(f"   已写回 {k}")
        if os.path.exists(test):
            os.remove(test)


if __name__ == "__main__":
    main()
