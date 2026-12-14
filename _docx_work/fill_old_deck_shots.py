# -*- coding: utf-8 -*-
"""03包旧版授课PPT：把"课堂实况与运行截图"占位页填充为真实效果图+自检点
效果图为 make_result_shots.py 生成的真实运行截图（shot_w11..w61）。
运行：/opt/anaconda3/envs/pp03/bin/python fill_old_deck_shots.py
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # 项目根
OLD = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "授课PPT")
SHOTS = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战",
                     "V1授课PPT", "_效果图")

NAVY = "0B5E54"
ORANGE = "C9A227"
INK = "1B2B28"
SUB = "5C6E6A"

# 周次（按文件名第N次课推）→ shot与自检点（与V1 SHOT_MAP一致）
MAP = {
    1: ("shot_w11.png", "P1.1 五题闯关完成态",
        ["五道断言全部 PASS（5/5）", "每题函数有实现与注释", "退出码 0", "截图含文件名与输出"]),
    2: ("shot_w12.png", "P1.2 工程模板生成完成态",
        ["industrial_project/ 十文件齐全", "git 五步命令逐条执行", "pylint 评分 ≥ 8.5", "pytest 测试通过"]),
    3: ("shot_w21.png", "P2.1 清洗管道完成态",
        ["加载 1206 行 · 缺失 55（种子微差）", "质量评分 ≥ 85", "打回单/坏行明细已输出", "退出码 0"]),
    4: ("shot_w22.png", "P2.2 特征工厂完成态",
        ["特征矩阵 (200, 13)", "计算耗时 < 100ms（向量化）", "箱线图已产出", "特征字典五列齐全"]),
    5: ("shot_w31.png", "P3 仪表盘运行态",
        ["streamlit 本地启动无报错", "5 个 KPI 卡显示数字", "图表可交互", "浏览器 8500 端口可访问"]),
    6: ("shot_w41.png", "P4.1 采集上报完成态",
        ["PLC1 五寄存器读取成功", "MQTT 上报 ≥ 3 条", "断线重连生效", "数值 ÷10 还原正确"]),
    7: ("shot_w51.png", "P5 数据仓库完成态",
        ["四表建表成功", "索引生效（EXPLAIN 走索引）", "批量插入万行 < 5 秒", "血缘查询可用"]),
    8: ("shot_w61.png", "P6 模型服务完成态",
        ["F1 ≥ 0.80（训练日志可见）", "model_v1.joblib 已保存", "serve 模式接口可调", "healthz 返回 ok"]),
}


def session_no(fname):
    import re
    m = re.search(r"第(\d+)次课", fname)
    return int(m.group(1)) if m else None


def contain_add(sl, png, x, y, w, h):
    """等比放图 contain 到框内"""
    with Image.open(png) as im:
        iw, ih = im.size
    box_ar = w / h
    img_ar = iw / ih
    if img_ar > box_ar:
        dw, dh = w, int(w / img_ar)
    else:
        dh, dw = h, int(h * img_ar)
    px = x + int((w - dw) / 2)
    py = y + int((h - dh) / 2)
    sl.shapes.add_picture(png, px, py, dw, dh)


def fill_deck(path):
    sno = session_no(os.path.basename(path))
    if sno not in MAP:
        return False
    shot_name, title, checks = MAP[sno]
    png = os.path.normpath(os.path.join(SHOTS, shot_name))
    if not os.path.exists(png):
        return False

    prs = Presentation(path)
    target = None
    for sl in prs.slides:
        txt = " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)
        if "课堂实况与运行截图" in txt:
            target = sl
            break
    if target is None:
        return False

    # 1) 主标题去"（教师课后替换）"并加效果标注
    for sh in target.shapes:
        if sh.has_text_frame and "课堂实况与运行截图" in sh.text_frame.text:
            sh.text_frame.text = title + " · 真实运行效果（参考实现）"
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(20)
            break

    # 2) 四个占位框：框1放图，框2-4放自检点
    boxes = [(sh.left, sh.top, sh.width, sh.height) for sh in target.shapes
             if sh.has_text_frame and "插入运行截图" in sh.text_frame.text]
    # 占位框本体是 TextBox；其下的 Rectangle 是底框。取 TextBox 位置（内容区略缩进）
    if len(boxes) < 4:
        return False
    boxes.sort(key=lambda b: (b[1], b[0]))

    def set_box_text(sh, text, size=11, color=INK, bold=False):
        tf = sh.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p0 = tf.paragraphs[0]
        p0.text = ""
        r = p0.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = RGBColor.from_string(color)

    # 框1：贴图（覆盖占位文本）
    shot_shapes = [sh for sh in target.shapes
                   if sh.has_text_frame and "插入运行截图" in sh.text_frame.text]
    shot_shapes.sort(key=lambda sh: (sh.top, sh.left))
    first = shot_shapes[0]
    first.text_frame.text = ""
    contain_add(target, png, first.left, first.top, first.width, first.height)

    # 框2-4：自检点 1-3（第4点并入框3显示，避免溢出）
    for i, sh in enumerate(shot_shapes[1:4], 1):
        set_box_text(sh, f"{i+1}. {checks[i]}", size=11)
    # 第4自检点：并到框4？只有3个剩余框——把checks[3]并入框3文本
    if len(shot_shapes) >= 4 and len(checks) == 4:
        set_box_text(shot_shapes[3], f"4. {checks[3]}", size=11)

    prs.save(path)
    return True


def main():
    ok = skip = 0
    for f in sorted(os.listdir(OLD)):
        if not f.endswith(".pptx") or f.startswith((".", "~")):
            continue
        path = os.path.join(OLD, f)
        if fill_deck(path):
            ok += 1
            print("  filled:", f[:44])
        else:
            skip += 1
            print("  skip:  ", f[:44])
    print(f"old decks filled: {ok} / skip: {skip}")


if __name__ == "__main__":
    main()
