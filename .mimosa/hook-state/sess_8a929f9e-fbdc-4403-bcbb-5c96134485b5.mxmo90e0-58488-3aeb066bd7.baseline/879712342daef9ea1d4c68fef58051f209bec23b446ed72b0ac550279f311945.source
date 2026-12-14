# -*- coding: utf-8 -*-
"""71k轮：上下两节去重——下节deck删除与上节相似度≥0.65的重复页（两条线：授课PPT+V2）
下节保留：封面/含图页/完成效果图/THANKS/下次课预告 + 全部独有内容（课前回顾/优化知识/代码）
运行：/opt/anaconda3/envs/pp03/bin/python dedup_down_decks.py
"""
import os
import re
import glob
from pptx import Presentation
from pptx.oxml.ns import qn
from difflib import SequenceMatcher

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASES = [os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "授课PPT"),
         os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "V2授课PPT")]
TH = 0.65


def pages(sl):
    txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
    txt = re.sub(r"\d{1,3}\s*/\s*\d{1,3}", "", txt).strip()
    has_pic = any(sh.shape_type == 13 for sh in sl.shapes)
    return txt, has_pic


def sim(a, b):
    return SequenceMatcher(None, a, b).ratio()


def protected(txt, has_pic, index):
    if has_pic:
        return True, "含图"
    if index == 0:
        return True, "封面"
    if "完成后长这样" in txt:
        return True, "完成效果图"
    if "THANKS" in txt or "感谢" in txt:
        return True, "收尾"
    if "下次课预告" in txt:
        return True, "预告"
    return False, ""


def delete_slide(prs, index):
    id_lst = prs.slides._sldIdLst
    slides = list(id_lst)
    rId = slides[index].get(qn("r:id"))
    prs.part.drop_rel(rId)
    id_lst.remove(slides[index])


def renumber(prs):
    total = len(prs.slides._sldIdLst)
    for new_no, sl in enumerate(prs.slides, 1):
        for sh in sl.shapes:
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text.strip()
            if re.fullmatch(r"\d{1,3}\s*/\s*\d{1,3}", t):
                p0 = sh.text_frame.paragraphs[0]
                if p0.runs:
                    p0.runs[0].text = f"{new_no} / {total}"


def dedup_pair(path_up, path_down):
    A = [pages(sl) for sl in Presentation(path_up).slides]
    prs = Presentation(path_down)
    B = list(prs.slides)
    plan = []
    for i, sl in enumerate(B):
        txt, has_pic = pages(sl)
        prot, why = protected(txt, has_pic, i)
        if prot:
            continue
        best = max((sim(txt, ta) for ta, _ in A), default=0)
        if best >= TH:
            plan.append((i, best, txt[:36]))
    for i, best, preview in sorted(plan, reverse=True):
        delete_slide(prs, i)
    renumber(prs)
    prs.save(path_down)
    return len(plan), len(B) - len(plan)


def main():
    for BASE in BASES:
        print(f"===== {os.path.basename(BASE)} =====")
        tb = ta = td = 0
        for w in range(1, 9):
            fa = glob.glob(os.path.join(BASE, f"*第{w*2-1}次课*.pptx"))
            fb = glob.glob(os.path.join(BASE, f"*第{w*2}次课*.pptx"))
            if not fa or not fb:
                continue
            d, remain = dedup_pair(fa[0], fb[0])
            tb += remain + d
            ta += remain
            td += d
            print(f"  W{w} 第{w*2}次课: {remain+d} → {remain}  (删除{d}重复页)")
        print(f"  [{os.path.basename(BASE)}] 下节合计 {tb} → {ta}  (删{td})\n")


if __name__ == "__main__":
    main()
