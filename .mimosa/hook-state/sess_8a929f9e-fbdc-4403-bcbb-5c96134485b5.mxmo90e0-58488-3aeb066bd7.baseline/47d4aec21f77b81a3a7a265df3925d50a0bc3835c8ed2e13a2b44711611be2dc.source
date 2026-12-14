# -*- coding: utf-8 -*-
"""03包 V2精简版授课PPT生成器（71j轮）：
对旧版16deck逐页审计，删除九类低信息量页，页码重编，输出 V2授课PPT/
运行：/opt/anaconda3/envs/pp03/bin/python build_v2_slim.py
"""
import os
import re
import glob
import shutil
from pptx import Presentation
from pptx.util import Pt
from pptx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "授课PPT")
V2 = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "V2授课PPT")


def classify(txt, has_pic, index):
    """返回 (动作, 原因)。动作: keep/delete"""
    if has_pic:
        return "keep", "含图片(效果图/插画)"
    if index == 0:
        return "keep", "封面"
    if "完成后长这样" in txt:
        return "keep", "完成效果图页"
    if "THANKS" in txt or "感谢" in txt:
        return "keep", "收尾页"
    if "下次课预告" in txt:
        return "keep", "预告页"

    # --- 删除规则 ---
    if "基础知识 B0" in txt and len(txt) < 160:
        return "delete", "知识点分隔小页(与详解页融合)"
    if "课堂即时练习" in txt:
        return "delete", "课堂即时练习(与课前测/自测重复)"
    if "部分小结" in txt or re.search(r"· 小结\s*$", txt):
        return "delete", "章节小结页(纯回顾)"
    if re.search(r"工具箱[①②③]", txt):
        return "delete", "工具箱页(已并入软件指南)"
    if "知识详解（讲）" in txt or "深化理解：逐条讲透" in txt:
        return "delete", "重复详解页(与B0x详解重复)"
    if "本课目录" in txt:
        return "delete", "目录页(与议程页重复)"
    if "课堂节奏（学生自查）" in txt:
        return "delete", "节奏页(与时间盒分配页重复)"
    if "知识快闪：60秒复述" in txt:
        return "delete", "快闪复述页(与知识图谱回顾重复)"
    if "虚拟产线月度数据" in txt:
        return "delete", "虚拟指标页(与课程目标无关)"

    # 兜底：信息量极少的非章节页
    if len(txt) < 30 and "两江智造" not in txt:
        return "delete", "低信息量页(<30字符)"

    return "keep", ""


def renumber_pages(prs, total):
    """页脚页码文本框（N / M格式）重写"""
    n = len(prs.slides._sldIdLst)
    for sl in prs.slides:
        for sh in sl.shapes:
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text.strip()
            if re.fullmatch(r"\d{1,3}\s*/\s*\d{1,3}", t):
                for p in sh.text_frame.paragraphs:
                    runs = p.runs
                    if runs:
                        runs[0].text = f"{total and ''}"
                        # 找到该页真实序号：用shapes顺序无法直接得，改由调用方传入
    return


def renumber(prs):
    """按 sldIdLst 顺序重写页码"""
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
                    for extra in p0.runs[1:]:
                        extra.text = ""


def delete_slide(prs, index):
    id_lst = prs.slides._sldIdLst
    slides = list(id_lst)
    rId = slides[index].get(qn("r:id"))
    prs.part.drop_rel(rId)
    id_lst.remove(slides[index])


def slim_deck(src, dst):
    prs = Presentation(src)
    total_before = len(prs.slides._sldIdLst)
    log = []
    # 先分类（用原始索引）
    plan = []
    for i, sl in enumerate(prs.slides):
        txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame).strip()
        has_pic = any(sh.shape_type == 13 for sh in sl.shapes)
        action, reason = classify(txt, has_pic, i)
        if action == "delete":
            plan.append((i, reason, txt[:40]))
    # 倒序删除
    for i, reason, preview in sorted(plan, reverse=True):
        delete_slide(prs, i)
        log.append((i + 1, reason, preview))
    renumber(prs)
    prs.save(dst)
    return total_before, len(plan), log


def main():
    os.makedirs(V2, exist_ok=True)
    files = [f for f in sorted(glob.glob(os.path.join(OLD, "*.pptx")))
             if not os.path.basename(f).startswith((".", "~"))]
    grand_b = grand_a = grand_d = 0
    for f in files:
        dst = os.path.join(V2, os.path.basename(f))
        b, d, log = slim_deck(f, dst)
        a = b - d
        grand_b += b
        grand_a += a
        grand_d += d
        print(f"  {os.path.basename(f)[:36]:38s} {b:4d} → {a:4d}  (-{d})")
    print(f"\n合计: {grand_b} → {grand_a} 页 (删除{grand_d}页, -{grand_d*100//grand_b}%)")
    # 落删除清单
    return


if __name__ == "__main__":
    main()
