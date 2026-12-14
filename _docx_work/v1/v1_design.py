# -*- coding: utf-8 -*-
"""V1 设计系统：设计令牌 + 版式基元 + 文本适配引擎（easyslides规范：60-30-10/层级/间距/禁止溢出）

画布 13.333x7.5in；所有基元自带高度预算，溢出即压缩字号/行距，
最终以 assert_bottom 保证不越界。
"""
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import copy

# ============ 画布 ============
PAGE_W = Inches(13.333)
PAGE_H = Inches(7.5)
MARGIN = Inches(0.52)
CONTENT_TOP = Inches(1.30)
CONTENT_BOTTOM = Inches(7.02)
FOOTER_Y = Inches(7.08)

F_TITLE = "Microsoft YaHei"
F_BODY = "Microsoft YaHei"
F_CODE = "Consolas"

# ============ 三包设计令牌（60-30-10） ============
TOKENS = {
    "py": dict(            # 02包 工业蓝
        name="Python编程基础", primary="14477D", pdark="0D2E55", accent="E8611A",
        soft="E8EFF8", bg="F4F7FB", card="FFFFFF", ink="1C2833", sub="5D6D7E",
        code_bg="0F1826", code_fg="D8E1EC", good="1E8449", warn="B9770E",
        tag="12周·48课时"),
    "pp": dict(            # 03包 工程青
        name="Python程序设计（项目实战）", primary="0B5E54", pdark="063B34", accent="C9A227",
        soft="E4F1EE", bg="F3F8F6", card="FFFFFF", ink="1B2B28", sub="5C6E6A",
        code_bg="0C1B18", code_fg="D6E6E1", good="1E8449", warn="A9761B",
        tag="8周·32课时"),
    "ai48": dict(          # 05包 智造紫
        name="AI应用基础（48课时版）", primary="3D2E8C", pdark="241A5C", accent="00A6A6",
        soft="EAE7F8", bg="F5F4FB", card="FFFFFF", ink="231D3D", sub="5F5A7D",
        code_bg="141026", code_fg="DDD9F0", good="17855A", warn="B9770E",
        tag="12周·48课时"),
}


def rgb(hexstr):
    return RGBColor.from_string(hexstr)


# ============ 文本测量（CJK=1.0pt宽 / ASCII≈0.54pt宽；行高1.32） ============
def _char_w(ch, pt):
    o = ord(ch)
    if o > 0x2E80:            # CJK 全角
        return pt * 1.0
    if ch in "iljfrt.,:;'|!()[]{}":
        return pt * 0.30
    if ch == " ":
        return pt * 0.30
    if ch.isupper() or ch.isdigit():
        return pt * 0.62
    return pt * 0.54


def est_lines(text, pt, width_emu):
    """估算文本行数：width_emu 为可用宽度（EMU）"""
    if not text:
        return 1
    avail_pt = width_emu / 12700.0
    lines = 0
    for raw in str(text).split("\n"):
        w, n = 0.0, 1
        for ch in raw:
            cw = _char_w(ch, pt)
            if w + cw > avail_pt:
                n += 1
                w = cw
            else:
                w += cw
        lines += n
    return lines


def line_h(pt, ratio=1.32):
    return Emu(int(pt * ratio * 12700))


def fit_pt(text, width_emu, height_emu, base_pt, min_pt=10.0, ratio=1.32, max_pt=None):
    """在给定框内自适应字号：默认从 base_pt 向下试到 min_pt；
    传 max_pt>base_pt 时先向上放大填充（内容少时不再空旷）。"""
    hi = max_pt or base_pt
    pt = hi
    while pt > min_pt:
        need = est_lines(text, pt, width_emu) * pt * ratio * 12700
        if need <= height_emu:
            return pt
        pt -= 0.5
    return min_pt


# ============ 形状基元 ============
def _set_font(run, size, color, bold=False, name=F_BODY, mono=False):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = color
    f.name = "Consolas" if mono else name
    # 东亚字体
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {})
        rPr.append(ea)
    ea.set('typeface', "Microsoft YaHei")


def rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75, shadow=False,
         round_=True, radius=0.055):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE,
        x, y, w, h)
    if round_:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def textbox(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
            spacing=1.0, wrap=True):
    """runs: [(text, pt, hexcolor, bold, mono)] 单段；或多段 list-of-list"""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(18288)   # 0.02in
    tf.margin_top = tf.margin_bottom = Emu(9144)
    if runs and isinstance(runs[0], tuple):
        runs = [runs]
    first = True
    for para_runs in runs:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.line_spacing = spacing
        for (t, pt, col, bold, mono) in para_runs:
            r = p.add_run()
            r.text = t
            _set_font(r, pt, rgb(col), bold, mono=mono)
    return tb


def chip(slide, x, y, text, pt=10.5, fill=None, fg="FFFFFF", w_hint=None,
         accent_line=None):
    """小标签胶囊；返回 (shape, width_emu)"""
    t = str(text)
    w = w_hint or Emu(int((sum(_char_w(c, pt) for c in t) * 12700) * 1.06 + 0.34 * 914400))
    h = Emu(int(pt * 1.9 * 12700))
    rect(slide, x, y, w, h, fill=fill or "5D6D7E",
         line=accent_line, radius=0.5)
    textbox(slide, x, y, w, h, [(t, pt, fg, True, False)],
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return w


# ============ 页面骨架 ============
def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def chrome(slide, T, label, page_no, total, deck_tag=""):
    """页眉小节标签 + 页脚。T=tokens"""
    # 顶部细条
    rect(slide, 0, 0, PAGE_W, Inches(0.075), fill=T["primary"], round_=False)
    # 左上节标签
    if label:
        textbox(slide, MARGIN, Inches(0.13), Inches(7.4), Inches(0.30),
                [(label, 11, T["primary"], True, False)])
    # 页脚
    rect(slide, MARGIN, FOOTER_Y, PAGE_W - MARGIN * 2, Emu(9525), fill=T["soft"], round_=False)
    left = f"{T['name']} · V1" + (f" · {deck_tag}" if deck_tag else "")
    textbox(slide, MARGIN, Inches(7.06), Inches(9.0), Inches(0.34),
            [(left, 9.5, T["sub"], False, False)])
    textbox(slide, PAGE_W - MARGIN - Inches(1.5), Inches(7.06), Inches(1.5), Inches(0.34),
            [(f"{page_no:02d} / {total:02d}", 9.5, T["sub"], False, False)],
            align=PP_ALIGN.RIGHT)


def title_zone(slide, T, kicker, title, sub=None):
    """标题区（CONTENT_TOP 之上）：kicker小标签 + 标题 + 副题"""
    y = Inches(0.30)
    if kicker:
        chip(slide, MARGIN, y, kicker, pt=10.5, fill=T["accent"])
        y = y + Inches(0.34)
    tpt = 25 if est_lines(title, 25, PAGE_W - MARGIN * 2 - Inches(0.2)) == 1 else 21
    textbox(slide, MARGIN, y, PAGE_W - MARGIN * 2, Inches(0.55),
            [(title, tpt, T["ink"], True, False)])
    y = y + (Inches(0.52) if tpt == 25 else Inches(0.80))
    if sub:
        textbox(slide, MARGIN, y, PAGE_W - MARGIN * 2, Inches(0.30),
                [(sub, 12, T["sub"], False, False)])
    # 标题下强调线
    rect(slide, MARGIN, Inches(1.20), Inches(1.35), Emu(int(2.4 * 12700)),
         fill=T["accent"], round_=False)


def code_panel(slide, T, x, y, w, h, code, caption=None, lang="Python"):
    """深色代码面板 + 可选标题条。code 为纯文本；自适应字号。"""
    rect(slide, x, y, w, h, fill=T["code_bg"], radius=0.045)
    cy = y + Emu(int(0.09 * 914400))
    if caption:
        rect(slide, x + Emu(int(0.14 * 914400)), cy, Inches(2.3), Inches(0.26),
             fill=T["primary"], radius=0.5)
        textbox(slide, x + Emu(int(0.14 * 914400)), cy, Inches(2.3), Inches(0.26),
                [(f" {caption} ", 9.5, "FFFFFF", True, False)],
                anchor=MSO_ANCHOR.MIDDLE)
        cy = cy + Inches(0.34)
    pad = Emu(int(0.16 * 914400))
    avail_w = w - pad * 2
    avail_h = (y + h) - cy - Emu(int(0.10 * 914400))
    pt = fit_pt(code, avail_w, avail_h, 12.0, min_pt=8.5, ratio=1.28)
    lines = []
    for ln in code.rstrip("\n").split("\n"):
        runs = []
        # 简易高亮：注释行绿色、其余前缀白色
        stripped = ln.lstrip()
        if stripped.startswith("#"):
            runs.append((ln, pt, "7FB685", False, True))
        else:
            runs.append((ln, pt, T["code_fg"], False, True))
        lines.append(runs)
    textbox(slide, x + pad, cy, avail_w, avail_h, lines, spacing=1.06)


def output_panel(slide, T, x, y, w, h, text, caption="运行输出", ok=True):
    """终端风输出面板（真实执行输出）"""
    rect(slide, x, y, w, h, fill="101418", radius=0.045)
    dot_colors = ["E06C75", "E5C07B", "98C379"]
    dx = x + Emu(int(0.14 * 914400))
    for i, c in enumerate(dot_colors):
        d = slide.shapes.add_shape(MSO_SHAPE.OVAL, dx, y + Emu(int(0.10 * 914400)),
                                   Emu(int(0.09 * 914400)), Emu(int(0.09 * 914400)))
        d.fill.solid(); d.fill.fore_color.rgb = rgb(c); d.line.fill.background()
        d.shadow.inherit = False
        dx = dx + Emu(int(0.14 * 914400))
    tagcol = "98C379" if ok else "E5C07B"
    textbox(slide, dx + Emu(int(0.06 * 914400)), y + Emu(int(0.06 * 914400)),
            w - Emu(int(1.6 * 914400)), Inches(0.26),
            [(f"terminal — {caption}", 9.5, tagcol, True, True)])
    pad = Emu(int(0.16 * 914400))
    avail_w = w - pad * 2
    avail_h = h - Inches(0.42)
    pt = fit_pt(text, avail_w, avail_h, 11.0, min_pt=8.0, ratio=1.26)
    rows = [[(ln if ln else " ", pt, "A8D4B7" if ok else "E0C084", False, True)]
            for ln in text.rstrip("\n").split("\n")]
    textbox(slide, x + pad, y + Inches(0.42), avail_w, avail_h, rows, spacing=1.05)


def img_fit(slide, path, x, y, w, h, frame=True, frame_col=None):
    """等比放入框内（contain），居中。返回实际占用矩形"""
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    box_ar = w / h
    img_ar = iw / ih
    if img_ar > box_ar:
        dw = w; dh = Emu(int(w / img_ar))
    else:
        dh = h; dw = Emu(int(h * img_ar))
    px = x + Emu(int((w - dw) / 2))
    py = y + Emu(int((h - dh) / 2))
    if frame:
        rect(slide, px - Emu(27432), py - Emu(27432), dw + Emu(54864), dh + Emu(54864),
             fill="FFFFFF", line=frame_col or "D5DBE3", line_w=1.0, radius=0.02)
    slide.shapes.add_picture(path, px, py, dw, dh)
    return (px, py, dw, dh)


def assert_page(shapes, name, page_no, tol=27432):
    """溢出断言：任何形状 bottom/right 不得越界（容差 0.03in）"""
    bad = []
    for sh in shapes:
        try:
            b = sh.top + sh.height
            r = sh.left + sh.width
        except Exception:
            continue
        if b > PAGE_H + tol or r > PAGE_W + tol or sh.top < -tol or sh.left < -tol:
            bad.append(sh.shape_type)
    if bad:
        raise RuntimeError(f"[V1-overflow] {name} p{page_no}: {len(bad)} shapes out of canvas")
