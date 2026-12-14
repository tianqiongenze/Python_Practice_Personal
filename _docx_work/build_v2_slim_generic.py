# -*- coding: utf-8 -*-
"""71j/k 通用化：02/05包 V2精简版生成 + 上下节去重（与03包同规则）
三步：
  1. 九类低信息页删除 → 各包/V2授课PPT/
  2. 页码重编
  3. 下节deck与上节相似度≥0.65去重（保护封面/含图/完成效果图/THANKS/预告）
运行：/opt/anaconda3/bin/python build_v2_slim_generic.py
"""
import os
import re
import glob
import shutil
from difflib import SequenceMatcher
from pptx import Presentation
from pptx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAT = os.path.join(ROOT, "教学实施资料")

PKGS = {
    "02-程序设计基础": "py",
    "05-AI应用基础48课时版": "ai48",
}


def classify(txt, has_pic, index):
    if has_pic:
        return "keep", "含图"
    if index == 0:
        return "keep", "封面"
    if "完成后长这样" in txt:
        return "keep", "完成效果图"
    if "THANKS" in txt or "感谢" in txt:
        return "keep", "收尾"
    if "下次课预告" in txt:
        return "keep", "预告"

    if "基础知识 B0" in txt and len(txt) < 160:
        return "delete", "知识点分隔小页"
    if "课堂即时练习" in txt:
        return "delete", "课堂即时练习"
    if "部分小结" in txt or re.search(r"· 小结", txt):
        return "delete", "章节小结页"
    if re.search(r"工具箱[①②③]", txt):
        return "delete", "工具箱页"
    if "知识详解（讲）" in txt or "深化理解" in txt:
        return "delete", "重复详解页"
    if "本课目录" in txt:
        return "delete", "目录重复页"
    if "课堂节奏（学生自查）" in txt:
        return "delete", "节奏重复页"
    if "知识快闪：60秒复述" in txt:
        return "delete", "快闪复述页"
    if "虚拟产线月度数据" in txt:
        return "delete", "虚拟指标页"
    if len(txt) < 30 and "两江智造" not in txt:
        return "delete", "低信息量页"
    return "keep", ""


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


def slim_deck(src, dst):
    prs = Presentation(src)
    before = len(prs.slides._sldIdLst)
    plan = []
    for i, sl in enumerate(prs.slides):
        txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame).strip()
        has_pic = any(sh.shape_type == 13 for sh in sl.shapes)
        action, reason = classify(txt, has_pic, i)
        if action == "delete":
            plan.append(i)
    for i in sorted(plan, reverse=True):
        delete_slide(prs, i)
    renumber(prs)
    prs.save(dst)
    return before, len(plan)


def session_no(fname):
    m = re.search(r"第(\d+)次课", fname)
    return int(m.group(1)) if m else None


def dedup_pair(path_up, path_down, th=0.65):
    from difflib import SequenceMatcher

    def pages(sl):
        txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
        txt = re.sub(r"\d{1,3}\s*/\s*\d{1,3}", "", txt).strip()
        has_pic = any(sh.shape_type == 13 for sh in sl.shapes)
        return txt, has_pic

    A = [pages(sl) for sl in Presentation(path_up).slides]
    prs = Presentation(path_down)
    B = list(prs.slides)
    plan = []
    for i, sl in enumerate(B):
        txt, has_pic = pages(sl)
        if has_pic or i == 0:
            continue
        if "完成后长这样" in txt or "THANKS" in txt or "感谢" in txt or "下次课预告" in txt:
            continue
        best = max((SequenceMatcher(None, txt, ta).ratio() for ta, _ in A), default=0)
        if best >= th:
            plan.append(i)
    for i in sorted(plan, reverse=True):
        delete_slide(prs, i)
    renumber(prs)
    prs.save(path_down)
    return len(plan)


def main():
    for pkg, code in PKGS.items():
        old = os.path.join(MAT, pkg, "授课PPT")
        v2 = os.path.join(MAT, pkg, "V2授课PPT")
        os.makedirs(v2, exist_ok=True)
        files = [f for f in sorted(glob.glob(os.path.join(old, "*.pptx")))
                 if not os.path.basename(f).startswith((".", "~"))]
        gb = ga = gd = 0
        print(f"===== {pkg} · 精简 =====")
        for f in files:
            dst = os.path.join(v2, os.path.basename(f))
            b, d = slim_deck(f, dst)
            gb += b
            ga += b - d
            gd += d
        print(f"  {len(files)}deck: {gb} → {ga} (删{gd}, -{gd*100//max(gb,1)}%)")

        print(f"===== {pkg} · 上下节去重 =====")
        td = 0
        for w in range(1, 64):
            fa = glob.glob(os.path.join(v2, f"*第{w*2-1}次课*.pptx"))
            fb = glob.glob(os.path.join(v2, f"*第{w*2}次课*.pptx"))
            if not fa or not fb:
                continue
            d = dedup_pair(fa[0], fb[0])
            td += d
            print(f"  W{w} 第{w*2}次课: 删{d}重复页")
        print(f"  去重合计: {td}")


if __name__ == "__main__":
    main()
