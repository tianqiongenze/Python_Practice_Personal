# -*- coding: utf-8 -*-
"""压缩 WPS 重存在封面插入的大行距空段（line>=400 exact / beforeLines），
使「重庆现代制造职业学院 编印」回到第 1 页。保留 logo 段与标题段的设计间距。"""
import os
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


def compress_cover(doc):
    idx = -1
    pars = doc.paragraphs[:30]
    for i, p in enumerate(pars):
        if p.text.strip() == "重庆现代制造职业学院 编印":
            idx = i
            break
    if idx < 0:
        return -1, 0
    n = 0
    for i in range(1, idx):  # 跳过 P0（logo 段）
        p = pars[i]
        if p.text.strip():
            continue  # 标题段不动
        if "<w:drawing" in p._element.xml or "<w:pict" in p._element.xml:
            continue
        pPr = p._element.find(W + "pPr")
        if pPr is None:
            continue
        sp = pPr.find(W + "spacing")
        if sp is None:
            continue
        line = sp.get(W + "line")
        rule = sp.get(W + "lineRule")
        bl = sp.get(W + "beforeLines")
        if (rule == "exact" and line and int(line) >= 400) or bl:
            sp.set(W + "line", "240")
            sp.set(W + "lineRule", "auto")
            sp.set(W + "before", "0")
            sp.set(W + "after", "0")
            for a in (W + "beforeLines", W + "beforeChars"):
                if sp.get(a) is not None:
                    del sp.attrib[a]
            n += 1
    return idx, n


def convert(path):
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_cvr",
                    "--headless", "--norestore", "--convert-to", "pdf",
                    "--outdir", OUT, path], capture_output=True, timeout=300)
    return os.path.join(OUT, os.path.splitext(os.path.basename(path))[0] + ".pdf")


def check(pdf):
    import pymupdf
    d = pymupdf.open(pdf)
    pages = d.page_count
    links = sum(1 for pg in d for l in pg.get_links() if l.get("kind") == pymupdf.LINK_GOTO)
    cover = d[0].get_text().replace(" ", "").replace("\n", "")
    d.close()
    return pages, links, ("编印" in cover)


def main():
    apply = "--apply" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    for k, path in FILES.items():
        doc = Document(path)
        idx, n = compress_cover(doc)
        test = os.path.join(OUT, f"cvr_{k}.docx")
        shutil.copy2(path, test)
        doc.save(test)
        pdf = convert(test)
        if os.path.exists(pdf):
            pages, links, ok = check(pdf)
            print(f"{k}: 压缩空段 {n} 个 → {pages} 页, 链接 {links}, 编印{'可见' if ok else '不可见'}")
            if apply and ok and pages <= 20 and links == 23:
                bk = os.path.join(BK, f"coverwps_backup_{k}.docx")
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
