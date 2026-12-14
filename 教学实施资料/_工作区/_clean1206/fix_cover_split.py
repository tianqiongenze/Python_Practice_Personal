# -*- coding: utf-8 -*-
"""删除封面标题段落前被 WPS 拆分出的空段（P1-P3），恢复健康封面结构，
使「重庆现代制造职业学院 编印」回到第 1 页。"""
import os
import shutil
import subprocess
import sys

from docx import Document

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
BK = r"D:\Python编程实战\教学实施资料\_工作区\_clean1206"
SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
OUT = "pdfcheck"

FILES = {
    "02": os.path.join(BASE, r"2026级\《程序设计基础》\《程序设计基础》-课程标准\工业互联网应用专业《程序设计基础》课程标准.docx"),
    "03": os.path.join(BASE, r"2025级\《Python程序设计》\《Python程序设计》-课程标准\工业互联网应用专业《Python程序设计》课程标准.docx"),
    "05": os.path.join(BASE, r"2026级\《AI技术应用基础》\《AI技术应用基础》-课程标准\工业互联网应用专业《AI技术应用基础》课程标准.docx"),
}


def fix_cover(doc):
    ti = None
    for i, p in enumerate(doc.paragraphs[:12]):
        t = p.text.strip()
        if t.startswith("《") and t.endswith("》"):
            ti = i
            break
    if ti is None:
        return -1, 0
    to_del = []
    for p in doc.paragraphs[:ti]:  # 先收集再删，避免索引位移
        xml = p._element.xml
        if p.text.strip() == "" and "<w:drawing" not in xml and "<w:pict" not in xml:
            to_del.append(p)
    for p in to_del[:8]:
        p._element.getparent().remove(p._element)
    return ti, len(to_del[:8])


def convert(path):
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_mrg",
                    "--headless", "--norestore", "--convert-to", "pdf",
                    "--outdir", OUT, path], capture_output=True, timeout=300)
    return os.path.join(OUT, os.path.splitext(os.path.basename(path))[0] + ".pdf")


def check(pdf):
    import pymupdf
    d = pymupdf.open(pdf)
    pages = d.page_count
    links = sum(1 for pg in d for l in pg.get_links() if l.get("kind") == pymupdf.LINK_GOTO)
    cover = d[0].get_text().replace(" ", "").replace("\n", "")
    imgs = len(d[0].get_images(full=True))
    d.close()
    return pages, links, ("编印" in cover), imgs


def main():
    apply = "--apply" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    for k, path in FILES.items():
        doc = Document(path)
        ti, n = fix_cover(doc)
        test = os.path.join(OUT, f"mrg_{k}.docx")
        shutil.copy2(path, test)
        doc.save(test)
        pdf = convert(test)
        if os.path.exists(pdf):
            pages, links, ok, imgs = check(pdf)
            print(f"{k}: 标题段位 {ti}, 删空段 {n} → {pages} 页, 链接 {links}, 封面图 {imgs}, 编印{'可见' if ok else '不可见'}")
            if apply and ok and pages <= 20 and links == 23 and imgs >= 1:
                bk = os.path.join(BK, f"covermrg_backup_{k}.docx")
                if not os.path.exists(bk):
                    shutil.copy2(path, bk)
                shutil.copy2(test, path)
                print(f"   已写回 {k}")
        else:
            print(f"{k}: 转换失败")
        if os.path.exists(test):
            os.remove(test)


if __name__ == "__main__":
    main()
