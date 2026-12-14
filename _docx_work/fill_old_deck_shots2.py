# -*- coding: utf-8 -*-
"""03包旧版授课PPT（第9-16次课·无占位页版本）：新插效果图页到"任务实施·小结"之后
版式与V1效果图页一致（工程青配色）。运行：python fill_old_deck_shots2.py
"""
import os
import re
import copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "授课PPT")
SHOTS = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战",
                     "V1授课PPT", "_效果图")

# 工程青配色（03包V1令牌一致）
INK, SUB = "1B2B28", "5C6E6A"
PRIMARY, PDARK, ACCENT = "0B5E54", "063B34", "C9A227"
SOFT, CARD = "E4F1EE", "FFFFFF"

MAP = {
    9: ("shot_w31.png", "P3 仪表盘运行态",
        ["streamlit 本地启动无报错", "5 个 KPI 卡显示数字", "图表可交互", "浏览器 8500 端口可访问"]),
    10: ("shot_w31.png", "P3 日报生成完成态",
        ["KPI 计算正确（5 指标）", "PDF 日报四段式产出", "图表嵌入无乱码", "退出码 0"]),
    11: ("shot_w41.png", "P4.1 采集上报完成态",
        ["PLC1 五寄存器读取成功", "MQTT 上报 ≥ 3 条", "断线重连生效", "数值 ÷10 还原正确"]),
    12: ("shot_w41.png", "P4.1 采集中枢完成态",
        ["三源并发采集正常", "对账公式恒等", "断线重连+退避生效", "SQLite 落库无缺口"]),
    13: ("shot_w51.png", "P5 数据仓库完成态",
        ["四表建表成功", "索引生效（EXPLAIN 走索引）", "批量插入万行 < 5 秒", "血缘查询可用"]),
    14: ("shot_w51.png", "P5 ORM 完成态",
        ["ORM 声明式建表", "关系查询可用", "批量插入生效", "EXPLAIN 走索引"]),
    15: ("shot_w61.png", "P6 模型训练完成态",
        ["F1 ≥ 0.80（训练日志可见）", "model_v1.joblib 已保存", "评估报告产出", "退出码 0"]),
    16: ("shot_w61.png", "P6 边缘服务完成态",
        ["推理接口可调", "healthz 返回 ok", "p95 < 200ms（本机）", "warmup 已执行"]),
}


def session_no(fname):
    m = re.search(r"第(\d+)次课", fname)
    return int(m.group(1)) if m else None


def add_shot_slide(prs, png, title, checks):
    """新画一页效果图（工程青），返回slide对象（仍在末尾）"""
    blank = None
    for layout in prs.slide_layouts:
        if not layout.placeholders or len(layout.placeholders) == 0:
            blank = layout
            break
    if blank is None:
        blank = prs.slide_layouts[6]
    sl = prs.slides.add_slide(blank)
    W, H = prs.slide_width, prs.slide_height
    MARGIN = Inches(0.52)

    def rect(x, y, w, h, fill=None, radius=0.05):
        shp = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
        if fill:
            shp.fill.solid()
            shp.fill.fore_color.rgb = RGBColor.from_string(fill)
        else:
            shp.fill.background()
        shp.line.fill.background()
        shp.shadow.inherit = False
        return shp

    def tbox(x, y, w, h, text, size, color, bold=False, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP):
        tb = sl.shapes.add_textbox(x, y, w, h)
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        p0 = tf.paragraphs[0]
        p0.alignment = align
        r = p0.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = RGBColor.from_string(color)
        return tb

    # 顶部条 + 标题
    rect(0, 0, W, Inches(0.075), PRIMARY)
    tbox(MARGIN, Inches(0.16), Inches(8), Inches(0.32),
         "工单实战 · 完成效果图", 11, PRIMARY, bold=True)
    rect(MARGIN, Inches(0.52), Inches(3.4), Inches(0.34), ACCENT, radius=0.5)
    tbox(MARGIN, Inches(0.52), Inches(3.4), Inches(0.34),
         "TARGET · 完成后长这样", 10.5, "FFFFFF", bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tbox(MARGIN, Inches(0.94), W - MARGIN * 2, Inches(0.55), title, 22, INK, bold=True)
    rect(MARGIN, Inches(1.52), Inches(1.35), Emu(30000), ACCENT)

    # 效果图（等比contain 8.6x3.6）
    with Image.open(png) as im:
        iw, ih = im.size
    bw, bh = Inches(8.6), Inches(3.6)
    ar = iw / ih
    if ar > bw / bh:
        dw, dh = bw, int(bw / ar)
    else:
        dh, dw = bh, int(bh * ar)
    px = MARGIN + int((bw - dw) / 2)
    py = Inches(1.72) + int((bh - dh) / 2)
    sl.shapes.add_picture(png, px, py, dw, dh)

    # 右侧自检点
    x = MARGIN + Inches(8.85)
    w = W - x - MARGIN
    tbox(x, Inches(1.78), w, Inches(0.4), "四个自检点", 13, PRIMARY, bold=True)
    yy = Inches(2.26)
    rh = Inches(0.72)
    for oi, c in enumerate(checks[:4], 1):
        rect(x, yy, w, rh, SOFT, radius=0.1)
        rect(x + Inches(0.14), yy + Inches(0.10), Inches(0.3), Inches(0.3),
             ACCENT, radius=0.5)
        tbox(x + Inches(0.14), yy + Inches(0.10), Inches(0.3), Inches(0.3),
             str(oi), 10, "FFFFFF", bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE)
        tbox(x + Inches(0.56), yy + Inches(0.07), w - Inches(0.74), rh - Inches(0.12),
             c, 10.5, INK, anchor=MSO_ANCHOR.MIDDLE)
        yy = yy + rh + Inches(0.09)

    # 底部规范条
    rect(MARGIN, Inches(5.62), Inches(8.6), Inches(0.95), CARD, radius=0.06)
    rect(MARGIN, Inches(5.62), Inches(0.06), Inches(0.95), PRIMARY)
    tbox(MARGIN + Inches(0.2), Inches(5.70), Inches(8.2), Inches(0.4),
         "怎么看：终端退出码 0 + 关键数字在及格线以上", 11.5, INK, bold=True)
    tbox(MARGIN + Inches(0.2), Inches(6.06), Inches(8.2), Inches(0.4),
         "截图提交：运行窗口含文件名与输出，截全屏交工单", 10.5, SUB)
    # 页脚
    rect(MARGIN, Inches(7.02), W - MARGIN * 2, Emu(9000), SOFT)
    tbox(MARGIN, Inches(7.06), Inches(8), Inches(0.32),
         "两江智造集团 · Python程序设计（项目实战）", 9, SUB)
    return sl


def move_after(prs, slide_obj, anchor_index):
    """把slide_obj（当前在末尾）移动到 anchor_index（0-based）之后"""
    idlst = prs.slides._sldIdLst
    ids = list(idlst)
    moving = ids[-1]                     # 刚加的在末尾
    idlst.remove(moving)
    idlst.insert(anchor_index + 1, moving)


def fill_deck(path):
    sno = session_no(os.path.basename(path))
    if sno not in MAP:
        return "no-map"
    shot_name, title, checks = MAP[sno]
    png = os.path.normpath(os.path.join(SHOTS, shot_name))
    prs = Presentation(path)
    # 若已有"完成后长这样"页则跳过（幂等）
    for sl in prs.slides:
        if "完成后长这样" in " ".join(sh.text_frame.text for sh in sl.shapes
                                    if sh.has_text_frame):
            return "already"
    # 锚点：含"任务实施 · 小结"的页（0-based）；兜底=提交前最后一查/检查与评价章节前
    anchor = None
    for i, sl in enumerate(prs.slides):
        txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
        if "任务实施 · 小结" in txt:
            anchor = i
            break
    if anchor is None:
        for i, sl in enumerate(prs.slides):
            txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
            if "提交前最后一查" in txt:
                anchor = i
                break
    if anchor is None:
        return "no-anchor"
    sl = add_shot_slide(prs, png, title, checks)
    move_after(prs, sl, anchor)
    prs.save(path)
    return "inserted"


def main():
    from collections import Counter
    stat = Counter()
    for f in sorted(os.listdir(OLD)):
        if not f.endswith(".pptx") or f.startswith((".", "~")):
            continue
        sno = session_no(f)
        if sno is None or sno < 9:
            continue                     # 第1-8次课已用占位页方案填充
        res = fill_deck(os.path.join(OLD, f))
        stat[res] += 1
        print(f"  {res:9s} {f[:44]}")
    print(dict(stat))


if __name__ == "__main__":
    main()
