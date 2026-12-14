# -*- coding: utf-8 -*-
"""71h：旧版第10/14/16次课差异化贴图 + 三对deck哈希校验（V1与旧版）"""
import os
import re
import glob
import hashlib
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "授课PPT")
V1 = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "V1授课PPT")
SHOTS = os.path.join(V1, "_效果图")
E = 914400

NEWMAP = {
    10: ("shot_w32.png", "P3 日报自动化完成态"),
    14: ("shot_w52.png", "P5 ORM操作完成态"),
    16: ("shot_w62.png", "P6.2 推理服务压测完成态"),
}
TITLE_KEYS = {10: "日报", 14: "ORM", 16: "服务"}


def contain_add(sl, png, x, y, w, h):
    with Image.open(png) as im:
        iw, ih = im.size
    ar = iw / ih
    if ar > w / h:
        dw, dh = w, int(w / ar)
    else:
        dh, dw = h, int(h * ar)
    sl.shapes.add_picture(png, x + int((w - dw) / 2), y + int((h - dh) / 2), dw, dh)


def first_pic_hash(path):
    prs = Presentation(path)
    for sl in prs.slides:
        txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
        if "完成后长这样" in txt:
            for sh in sl.shapes:
                if sh.shape_type == 13:
                    return hashlib.md5(sh.image.blob).hexdigest()[:8]
    return None


def retitles():
    n = 0
    for f in sorted(glob.glob(os.path.join(OLD, "*.pptx"))):
        m = re.search(r"第(\d+)次课", os.path.basename(f))
        if not m or int(m.group(1)) not in NEWMAP:
            continue
        sno = int(m.group(1))
        shot, title = NEWMAP[sno]
        key = TITLE_KEYS[sno]
        png = os.path.normpath(os.path.join(SHOTS, shot))
        prs = Presentation(f)
        changed = False
        for sl in prs.slides:
            for sh in list(sl.shapes):
                if sh.shape_type == 13:
                    sl.shapes._spTree.remove(sh._element)
                    changed = True
            txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
            if "完成后长这样" not in txt:
                continue
            for sh in sl.shapes:
                if not sh.has_text_frame:
                    continue
                t = sh.text_frame.text
                if key in t and ("完成态" in t or "训练" in t or "P" in t) and len(t) < 40:
                    tf = sh.text_frame
                    p0 = tf.paragraphs[0]
                    for r in list(p0.runs):
                        r._r.getparent().remove(r._r)
                    r = p0.add_run()
                    r.text = title
                    r.font.size = Pt(20)
                    r.font.bold = True
                    r.font.color.rgb = RGBColor.from_string("1B2B28")
                    changed = True
            if sno <= 8:
                contain_add(sl, png, 700000, 1900000, 4600000, 1600000)
            else:
                contain_add(sl, png, int(0.52 * E), int(1.72 * E), int(8.6 * E), int(3.6 * E))
            n += 1
        if changed:
            prs.save(f)
    print("old retitled+refilled:", n)


def verify():
    print("=== 三对deck图片哈希校验（上下两节必须不同） ===")
    bad = 0
    for a, b in [(9, 10), (13, 14), (15, 16)]:
        for base, tag in ((OLD, "旧版"), (V1, "V1")):
            fa = glob.glob(os.path.join(base, f"*第{a}次课*.pptx"))
            fb = glob.glob(os.path.join(base, f"*第{b}次课*.pptx"))
            if not fa or not fb:
                print(f"  [{tag}] 第{a}/{b} deck缺失")
                bad += 1
                continue
            ha, hb = first_pic_hash(fa[0]), first_pic_hash(fb[0])
            same = ha == hb
            bad += same
            print(f"  [{tag}] 第{a} vs 第{b}: {'❌相同' if same else '✅不同'} ({ha} vs {hb})")
    print("ALL DIFFERENT ✅" if bad == 0 else f"STILL SAME: {bad}")


if __name__ == "__main__":
    retitles()
    verify()
