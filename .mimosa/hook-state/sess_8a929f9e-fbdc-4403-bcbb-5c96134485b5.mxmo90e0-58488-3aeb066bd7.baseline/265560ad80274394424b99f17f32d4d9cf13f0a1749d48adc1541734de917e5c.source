# -*- coding: utf-8 -*-
"""从健康备份整段回填封面头部（P0..标题段），恢复内联图片+标题的原始结构。
- rId 重映射：备份中存在的图片关系 → 当前文件图片关系；
- 备份中悬空的图片引用（健康版本就不渲染）连同其 run 一并移除；
- 先插入后删除，避免游离节点问题。"""
import copy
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
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

TITLE_KEYS = {"02": "程序设计基础", "03": "Python程序设计", "05": "AI技术应用基础"}


def find_title_idx(pars):
    for i, p in enumerate(pars[:15]):
        t = p.text.strip()
        if t.startswith("《") and t.endswith("》"):
            return i
    return -1


def main():
    apply = "--apply" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    for k, path in FILES.items():
        bak = Document(os.path.join(BK, f"tocnum_backup_{k}.docx"))
        cur = Document(path)
        bk_ti = find_title_idx(bak.paragraphs)
        cur_ti = find_title_idx(cur.paragraphs)
        if bk_ti < 0 or cur_ti < 0:
            print(k, "未定位标题段")
            continue

        cur_img_rid = next((rid for rid, rel in cur.part.rels.items() if "image" in rel.reltype), None)
        bak_img_rids = {rid for rid, rel in bak.part.rels.items() if "image" in rel.reltype}
        rid_map = {rid: cur_img_rid for rid in bak_img_rids if cur_img_rid}

        new_els = []
        for p in bak.paragraphs[:bk_ti + 1]:
            el = copy.deepcopy(p._element)
            for blip in list(el.iter(A + "blip")):
                old = blip.get(R + "embed")
                if old in rid_map:
                    blip.set(R + "embed", rid_map[old])
            # 移除仍引用无效 rId 的图片 run
            for r_el in list(el.iter(W + "r")):
                blips = list(r_el.iter(A + "blip"))
                if blips:
                    rid = blips[0].get(R + "embed")
                    if not rid or rid not in cur.part.rels:
                        r_el.getparent().remove(r_el)
            new_els.append(el)

        old_els = [p._element for p in cur.paragraphs[:cur_ti + 1]]
        parent = old_els[0].getparent()
        for el in new_els:
            old_els[0].addprevious(el)
        for el in old_els:
            parent.remove(el)

        test = os.path.join(OUT, f"rst_{k}.docx")
        shutil.copy2(path, test)
        cur.save(test)
        subprocess.run([SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_rst2",
                        "--headless", "--norestore", "--convert-to", "pdf",
                        "--outdir", OUT, test], capture_output=True, timeout=300)
        pdf = os.path.join(OUT, f"rst_{k}.pdf")
        if os.path.exists(pdf):
            import pymupdf
            d = pymupdf.open(pdf)
            pages = d.page_count
            links = sum(1 for pg in d for l in pg.get_links() if l.get("kind") == pymupdf.LINK_GOTO)
            cover = d[0].get_text().replace(" ", "").replace("\n", "")
            imgs = len(d[0].get_images(full=True))
            ok = "编印" in cover
            t_ok = TITLE_KEYS[k] in cover
            print(f"{k}: 删{len(old_els)}回填{len(new_els)} → {pages} 页, 链接 {links}, 图 {imgs}, 编印{'✓' if ok else '✗'}, 标题{'✓' if t_ok else '✗'}")
            if apply and ok and t_ok and pages <= 20 and links == 23 and imgs >= 1:
                bk2 = os.path.join(BK, f"titlerst_backup_{k}.docx")
                if not os.path.exists(bk2):
                    shutil.copy2(path, bk2)
                shutil.copy2(test, path)
                print("    已写回")
            d.close()
        else:
            print(k, "转换失败")
        if os.path.exists(test):
            os.remove(test)


if __name__ == "__main__":
    main()
