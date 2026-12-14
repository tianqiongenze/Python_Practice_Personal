# -*- coding: utf-8 -*-
"""V1 deck 组装器（v1.1 页面充实版）：
对初版"大卡片+一句话"空旷问题的系统性修复——
- fit_pt 支持放大填充（内容少时字号上调，不再留白）
- 每种页面原型注入更厚内容源（教材长句/观察点扩4条/答案提示/周地图/验收清单等）

运行：python v1_build.py py|pp|ai48
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
sys.path.insert(0, _HERE)

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from v1_design import (TOKENS, rgb, PAGE_W, PAGE_H, MARGIN, CONTENT_TOP,
                       CONTENT_BOTTOM, rect, textbox, chip, blank, chrome,
                       title_zone, code_panel, output_panel, img_fit,
                       est_lines, fit_pt, line_h, assert_page, F_CODE)
import v1_content as VC
import v1_charts as CH
import v1_deep as VD
import universe as UNI

MAT = VC.MAT

POSITIONS = {
    "py": [("课程性质", "专业核心基础课：零基础新生的编程第一课（模块0-2贯通）"),
           ("面向岗位", "工业数据采集技术员 / 边缘计算运维 / 平台运维员"),
           ("对接证书", "Python开发（工信部）· AI应用实践 · 企业应用实施工程师"),
           ("课程衔接", "前：计算机文化基础 → 本课12周 → 后：AI应用基础/项目实战")],
    "pp": [("课程性质", "自包含工程应用课：C语言底子直接上工业项目（P1-P7任务链）"),
           ("面向岗位", "数据工程师 / 数据分析 / AI应用 / 采集技术员"),
           ("对接证书", "Python开发 · 数据应用与服务（1+X）· AI应用实践"),
           ("课程衔接", "前置仅需C语言 → 本课8周 → 后：毕业设计/平台实习")],
    "ai48": [("课程性质", "专业核心课扩展版：数据→ML→DL→视觉→大模型→智能体全谱系"),
             ("面向岗位", "AI应用工程师 / 工业视觉开发 / 工业互联网数据分析"),
             ("对接证书", "1+X AI应用实践（初级=M1-M3 / 中级=M4 / 高级=M5）"),
             ("课程衔接", "前：零基础并行开设 → 本课第4-15周12周×4课时 → 后：项目实战")],
}

ILLUS_DIR = {
    "py": os.path.join(MAT, "02-程序设计基础", "授课PPT", "_场景插画"),
    "pp": os.path.join(MAT, "03-Python程序设计-项目实战", "授课PPT", "_场景插画"),
    "ai48": os.path.join(MAT, "05-AI应用基础48课时版", "授课PPT", "_场景插画"),
}


def _fmt_std(v):
    """及格/优秀线：list → ' / ' 连接"""
    if isinstance(v, (list, tuple)):
        return " / ".join(str(x) for x in v)
    return str(v or "")


SHOT_MAP = {
    1: ("shot_w11.png", "P1.1 五题闯关完成态",
        ["五道断言全部 PASS（5/5）", "每题函数有实现与注释", "退出码0", "截图含文件名与输出"]),
    2: ("shot_w12.png", "P1.2 工程模板生成完成态",
        ["industrial_project/ 十文件齐全", "git五步命令逐条执行", "pylint评分≥8.5", "pytest测试通过"]),
    3: ("shot_w21.png", "P2.1 清洗管道完成态",
        ["加载1206行·缺失55（数字可微差）", "质量评分≥85", "打回单/坏行明细已输出", "退出码0"]),
    4: ("shot_w22.png", "P2.2 特征工厂完成态",
        ["特征矩阵(200,13)", "计算耗时<100ms（向量化）", "箱线图已产出", "特征字典五列齐全"]),
    5: ("shot_w31.png", "P3 仪表盘运行态",
        ["streamlit本地启动无报错", "5个KPI卡显示数字", "图表可交互", "浏览器8500端口可访问"]),
    10: ("shot_w32.png", "P3 日报自动化完成态",
        ["PDF日报真实生成", "5 KPI数值在表", "3图表已嵌入", "定时调度就绪"]),
    6: ("shot_w41.png", "P4.1 采集上报完成态",
        ["PLC1五寄存器读取成功", "MQTT上报≥3条", "断线重连生效", "数值÷10还原正确"]),
    7: ("shot_w51.png", "P5 建库与索引完成态",
        ["四表建表成功", "无索引耗时实测", "批量插入完成", "外键约束生效"]),
    14: ("shot_w52.png", "P5 ORM操作完成态",
        ["声明式建表零SQL", "批量add_all两千行", "关系查询毫秒级", "孤儿插入被FK拒绝"]),
    8: ("shot_w61.png", "P6 模型训练完成态",
        ["LR/RF双模型F1≥0.80", "classification_report输出", "model_v1.joblib已保存", "退出码0"]),
    16: ("shot_w62.png", "P6.2 推理服务压测完成态",
        ["服务真实起服8899", "60次压测全部成功", "p95延迟实测数字", "healthz真推理自检"]),
    10: ("shot_w32.png", "P3 日报自动化完成态",
        ["PDF日报真实生成", "5 KPI数值在表", "3图表已嵌入", "定时调度就绪"]),
}


def illus_path(course, week):
    p = os.path.join(ILLUS_DIR[course], f"W{week}_场景.png")
    return p if os.path.exists(p) else None


def _clip(t, n):
    t = str(t or "")
    return t if len(t) <= n else t[:n - 1] + "…"


def _people_names(course):
    """剧情人物名 chips"""
    raw = UNI.DEPTS.get(course, {}).get("people", "")
    out = []
    for seg in raw.split("、"):
        seg = seg.strip()
        if not seg:
            continue
        nm = seg.split("(")[0].split("（")[0]
        if nm:
            out.append(nm)
    return out[:4]


class Deck:
    def __init__(self, course, sess):
        self.T = TOKENS[course]
        self.course = course
        self.S = sess
        self.prs = Presentation()
        self.prs.slide_width = PAGE_W
        self.prs.slide_height = PAGE_H
        self.pages = []

    def plan(self, fn, *args):
        self.pages.append((fn, args))

    def render_all(self, deck_tag):
        total = len(self.pages)
        for i, (fn, args) in enumerate(self.pages, 1):
            sl = blank(self.prs)
            fn(self, sl, i, total, deck_tag, *args)
            assert_page(sl.shapes, deck_tag, i)

    def save(self, path):
        cp = self.prs.core_properties
        cp.title = self.S["title"]
        cp.author = "两江智造教学组"
        cp.comments = "V1.1 · easyslides 规范重制（页面充实版）"
        self.prs.save(path)


# ==================== 页面原型 ====================

def p_cover(D, sl, i, total, tag):
    T = D.T
    S = D.S
    rect(sl, 0, 0, PAGE_W, PAGE_H, fill=T["pdark"], round_=False)
    rect(sl, 0, 0, Inches(0.14), PAGE_H, fill=T["accent"], round_=False)
    ill = illus_path(D.course, S["week"])
    if ill:
        img_fit(sl, ill, Inches(7.3), Inches(1.1), Inches(5.5), Inches(5.3),
                frame=False)
    chip(sl, Inches(0.7), Inches(0.85), f"{T['name']} · {T['tag']}", pt=12,
         fill=T["accent"])
    wk = S["week"]
    textbox(sl, Inches(0.7), Inches(1.62), Inches(6.5), Inches(0.5),
            [(f"W{wk:02d} · 第{S['no']}次课", 15, T["accent"], True, False)])
    tpt = 30 if est_lines(S["title"], 30, Inches(6.3)) <= 2 else 24
    textbox(sl, Inches(0.7), Inches(2.22), Inches(6.4), Inches(1.7),
            [(S["title"], tpt, "FFFFFF", True, False)], spacing=1.1)
    meta = S["meta"]
    cy = Inches(4.30)
    wono = meta.get("wono") or ""
    woname = meta.get("woname") or ""
    if wono:
        w1 = chip(sl, Inches(0.7), cy, f"工单 {wono}", pt=11.5, fill=T["primary"])
        if woname:
            chip(sl, Inches(0.7) + w1 + Inches(0.15), cy, woname[:18], pt=11.5,
                 fill="3A4A63")
        cy = cy + Inches(0.56)
    focus = meta.get("focus")
    ftxt = ("本节（上）：基础实现 · 概念打底 + D/C层保底" if focus == "A"
            else "本节（下）：优化与评价 · 复盘冲刺 + 三层质检")
    chip(sl, Inches(0.7), cy, ftxt, pt=10.5, fill="31415F")
    cy = cy + Inches(0.56)
    textbox(sl, Inches(0.7), cy, Inches(6.2), Inches(1.05),
            [(_clip(S.get("scen") or S["meta"].get("sc") or "", 88), 12.5, "C9D4E4", False, False)],
            spacing=1.25)
    textbox(sl, Inches(0.7), Inches(6.55), Inches(11.9), Inches(0.4),
            [("重庆两江智造集团 · 双创中心302实训室 · V1重制版（easyslides规范）",
              10.5, "8C99B5", False, False)])


def p_position(D, sl, i, total, tag):
    T = D.T
    S = D.S
    chrome(sl, T, "课程定位", i, total, tag)
    title_zone(sl, T, "COURSE MAP", "这门课站在哪：定位与出路",
               "四年后你手里的证书与岗位，都从这门课出发")
    pos = POSITIONS[D.course]
    x0, y0 = MARGIN, Inches(1.50)
    cw = (PAGE_W - MARGIN * 2 - Inches(0.25)) / 2
    ch = Inches(2.10)
    for k, (h, b) in enumerate(pos):
        x = x0 + (k % 2) * (cw + Inches(0.25))
        y = y0 + (k // 2) * (ch + Inches(0.18))
        rect(sl, x, y, cw, ch, fill=T["card"], line="DCE3EB")
        rect(sl, x, y, Inches(0.07), ch, fill=T["primary"] if k % 2 == 0 else T["accent"],
             round_=False)
        textbox(sl, x + Inches(0.28), y + Inches(0.16), cw - Inches(0.5), Inches(0.4),
                [(h, 15, T["primary"], True, False)])
        pt = fit_pt(b, cw - Inches(0.56), ch - Inches(0.80), 12.5, min_pt=10.5, max_pt=14)
        textbox(sl, x + Inches(0.28), y + Inches(0.62), cw - Inches(0.56), ch - Inches(0.80),
                [(b, pt, T["ink"], False, False)], spacing=1.28)
    # 本课程周地图（当前周高亮）
    weeks = VC.PACK[D.course]["module"].WEEKS
    my = Inches(5.98)
    rect(sl, MARGIN, my, PAGE_W - MARGIN * 2, Inches(0.98), fill=T["soft"])
    textbox(sl, MARGIN + Inches(0.24), my + Inches(0.10), Inches(6.0), Inches(0.34),
            [("本课程路线图（当前周高亮）", 12, T["primary"], True, False)])
    n = len(weeks)
    gw = (PAGE_W - MARGIN * 2 - Inches(0.48)) / n
    for wi in range(n):
        gx = MARGIN + Inches(0.24) + wi * gw
        cur = (wi + 1) == S["week_idx"]
        theme = ""
        for c in weeks[wi]["content"]:
            if c.startswith("本周主题") or c.startswith("工单"):
                theme = c.split("：", 1)[-1][:6]
                break
        rect(sl, gx, my + Inches(0.46), gw - Inches(0.04), Inches(0.40),
             fill=T["accent"] if cur else T["primary"], radius=0.18)
        textbox(sl, gx, my + Inches(0.46), gw - Inches(0.04), Inches(0.40),
                [(f"W{wi+1}" if D.course != "ai48" else f"W{wi+4}", 9.5,
                  "FFFFFF", True, False),
                 ("\n" + theme[:4], 8, "F0E6D8" if cur else "D8E1EC", False, False)],
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=0.95)


def p_scenario(D, sl, i, total, tag):
    T = D.T
    S = D.S
    chrome(sl, T, "剧情情境", i, total, tag)
    title_zone(sl, T, "SCENARIO · 两江智造", "车间今天发生了什么",
               "连续剧情 · 你（小郑）的第%d次出场" % S["no"])
    ill = illus_path(D.course, S["week"])
    if ill:
        img_fit(sl, ill, MARGIN, Inches(1.55), Inches(4.6), Inches(4.05))
        tx = MARGIN + Inches(4.85)
        tw = PAGE_W - MARGIN - Inches(4.85) - MARGIN
    else:
        tx, tw = MARGIN, PAGE_W - MARGIN * 2
    rect(sl, tx, Inches(1.55), tw, Inches(2.65), fill=T["card"], line="DCE3EB")
    rect(sl, tx, Inches(1.55), tw, Inches(0.10), fill=T["accent"], round_=False)
    scen = S.get("scen") or UNI.SCEN.get((D.course, S["week"]), "") or ""
    pt = fit_pt(scen, tw - Inches(0.6), Inches(2.1), 13, min_pt=10.5, max_pt=14.5)
    textbox(sl, tx + Inches(0.3), Inches(1.85), tw - Inches(0.6), Inches(2.1),
            [(scen, pt, T["ink"], False, False)], spacing=1.3)
    # 本课任务卡
    meta = S["meta"]
    wono = meta.get("wono") or ""
    sub = meta.get("tasks") or {}
    subtasks = sub.get("steps") if isinstance(sub, dict) else None
    rows = []
    if wono:
        rows.append(("本课工单", f"{wono} · {(meta.get('woname') or '')[:24]}"))
    if subtasks:
        for st in subtasks[:2]:
            rows.append(("交付要点", _clip(st, 44)))
    elif S.get("m3") and S["m3"].get("skills"):
        for sk in S["m3"]["skills"][:2]:
            rows.append(("技能目标", _clip(sk, 44)))
    rect(sl, tx, Inches(4.38), tw, Inches(1.75), fill=T["soft"])
    yy = Inches(4.55)
    for (h, b) in rows[:3]:
        chip(sl, tx + Inches(0.25), yy, h, pt=10, fill=T["primary"],
             w_hint=Inches(1.05))
        textbox(sl, tx + Inches(1.48), yy - Inches(0.03), tw - Inches(1.75), Inches(0.4),
                [(b, 11.5, T["ink"], False, False)])
        yy = yy + Inches(0.52)
    # 人物行
    textbox(sl, tx + Inches(0.25), Inches(5.80), Inches(1.4), Inches(0.3),
            [("出场人物", 10.5, T["sub"], True, False)])
    px = tx + Inches(1.42)
    for nm in _people_names(D.course):
        w = chip(sl, px, Inches(5.76), nm, pt=10, fill="3A4A63")
        px = px + w + Inches(0.12)


def p_recap(D, sl, i, total, tag):
    T = D.T
    S = D.S
    chrome(sl, T, "课前回顾", i, total, tag)
    title_zone(sl, T, "RECAP · 课前五分钟", "上次课你带走了什么",
               "先测后讲：两道口头快答，答不上就翻回上节")
    meta = S["meta"]
    quiz = meta.get("quiz") or ""
    qs = [quiz] if isinstance(quiz, str) and quiz else (list(quiz)[:2] if quiz else [])
    if not qs:
        qs = [f"{meta.get('wono','本课')}的及格线是什么？口头复述一遍",
              "把你最容易写错的一行指给同桌看，说明为什么"]
    y = Inches(1.58)
    for qi, q in enumerate(qs[:2], 1):
        q = str(q)
        ans = ""
        if "（答：" in q:
            q, ans = q.split("（答：", 1)
            ans = ans.rstrip("）")
        rect(sl, MARGIN, y, Inches(6.6), Inches(1.42), fill=T["card"], line="DCE3EB")
        chip(sl, MARGIN + Inches(0.22), y + Inches(0.14), f"快答 {qi}", pt=10,
             fill=T["accent"], w_hint=Inches(0.85))
        pt = fit_pt(q, Inches(6.0), Inches(0.62), 12, min_pt=10, max_pt=13)
        textbox(sl, MARGIN + Inches(0.22), y + Inches(0.46), Inches(6.15), Inches(0.62),
                [(q, pt, T["ink"], True, False)], spacing=1.18)
        if ans:
            textbox(sl, MARGIN + Inches(0.22), y + Inches(1.06), Inches(6.15), Inches(0.34),
                    [("参考答案：" + _clip(ans, 46), 10.5, T["good"], False, False)])
        else:
            textbox(sl, MARGIN + Inches(0.22), y + Inches(1.06), Inches(6.15), Inches(0.34),
                    [("提示：回看上节'四要素详解'页", 10.5, T["sub"], False, False)])
        y = y + Inches(1.60)
    # 右侧：上节要点 + 上节易错
    x = MARGIN + Inches(6.85)
    w = PAGE_W - x - MARGIN
    kps = S["weekdata"].get("keypoints") or []
    rect(sl, x, Inches(1.58), w, Inches(1.55), fill=T["soft"])
    textbox(sl, x + Inches(0.24), Inches(1.70), w - Inches(0.48), Inches(0.36),
            [("本周重点回顾", 13, T["primary"], True, False)])
    yy = Inches(2.10)
    for k in (kps if isinstance(kps, list) else [kps])[:2]:
        textbox(sl, x + Inches(0.24), yy, w - Inches(0.48), Inches(0.42),
                [("· " + _clip(k, 30), 11.5, T["ink"], False, False)])
        yy = yy + Inches(0.48)
    # 上节易错（上周第一条错误）
    prev_err = None
    if S["week_idx"] > 1:
        pm = VC.PACK[D.course]["m3"].get(S["week_idx"] - 1)
        if pm and pm.get("errors"):
            prev_err = pm["errors"][0]
    rect(sl, x, Inches(3.28), w, Inches(1.32), fill="FDF6E9", line="E5C97B")
    textbox(sl, x + Inches(0.24), Inches(3.40), w - Inches(0.48), Inches(0.36),
            [("上节最容易踩的坑", 12.5, "8A6D1D", True, False)])
    if prev_err:
        e, why, fix = prev_err[0], prev_err[1], prev_err[2]
        textbox(sl, x + Inches(0.24), Inches(3.78), w - Inches(0.48), Inches(0.74),
                [(f"{_clip(e, 16)}：{_clip(why, 22)}\n", 11, "8A6D1D", True, False),
                 ("修法：" + _clip(fix, 26), 11, "17855A", False, False)], spacing=1.22)
    else:
        textbox(sl, x + Inches(0.24), Inches(3.78), w - Inches(0.48), Inches(0.74),
                [("首课无历史坑——今天开始给自己建一份《错题本》。",
                  11, "8A6D1D", False, False)], spacing=1.22)
    # 中部横条：本节定位
    rect(sl, MARGIN, Inches(4.86), PAGE_W - MARGIN * 2, Inches(1.20), fill=T["card"],
         line="DCE3EB")
    focus = S["meta"].get("focus")
    ftxt = ("本节（上）：基础实现——概念打底 + D/C层保底交付" if focus == "A"
            else "本节（下）：优化与评价——错误复盘 + B/A层冲刺 + 三层质检")
    textbox(sl, MARGIN + Inches(0.3), Inches(4.99), Inches(11.9), Inches(0.42),
            [(ftxt, 14, T["primary"], True, False)])
    m3 = S.get("m3") or {}
    base = (m3.get("basics") or ["概念→场景→实例→误区 四要素闭环"])
    textbox(sl, MARGIN + Inches(0.3), Inches(5.45), Inches(11.9), Inches(0.52),
            [("本节主线：" + " / ".join(_clip(b, 30) for b in base[:3]),
              11.5, T["sub"], False, False)], spacing=1.2)


def p_agenda(D, sl, i, total, tag):
    T = D.T
    S = D.S
    chrome(sl, T, "学习目标", i, total, tag)
    title_zone(sl, T, "GOALS & FLOW", "这节课结束时，你能做到",
               "目标可测量：及格线/优秀线写在工单上")
    objs = S["weekdata"].get("objectives") or []
    cards = []
    for o in objs[:3]:
        t = o if isinstance(o, str) else str(o)
        if "：" in t:
            h, b = t.split("：", 1)
        else:
            h, b = "目标", t
        cards.append((h.strip("0123456789. "), b.strip()))
    while len(cards) < 3:
        cards.append(("能力目标", "完成本课工单并当堂通过检查"))
    x0 = MARGIN
    cw = (PAGE_W - MARGIN * 2 - Inches(0.44)) / 3
    for k, (h, b) in enumerate(cards[:3]):
        x = x0 + k * (cw + Inches(0.22))
        rect(sl, x, Inches(1.52), cw, Inches(2.42), fill=T["card"], line="DCE3EB")
        rect(sl, x, Inches(1.52), cw, Inches(0.09),
             fill=[T["primary"], T["accent"], "3A4A63"][k], round_=False)
        textbox(sl, x + Inches(0.24), Inches(1.70), cw - Inches(0.48), Inches(0.4),
                [(_clip(h, 12), 14, T["primary"], True, False)])
        pt = fit_pt(b, cw - Inches(0.48), Inches(1.30), 11.5, min_pt=9.5, max_pt=13)
        textbox(sl, x + Inches(0.24), Inches(2.14), cw - Inches(0.48), Inches(1.30),
                [(b, pt, T["ink"], False, False)], spacing=1.24)
        # 检验方式行
        rect(sl, x + Inches(0.18), Inches(3.46), cw - Inches(0.36), Inches(0.40),
             fill=T["soft"], radius=0.22)
        chk = ("口头复述+快答2题" if k == 0 else
               ("工单运行通过+截图" if k == 1 else "同桌互查代码规范"))
        textbox(sl, x + Inches(0.30), Inches(3.46), cw - Inches(0.6), Inches(0.40),
                [("检验：" + chk, 10, T["sub"], False, False)],
                anchor=MSO_ANCHOR.MIDDLE)
    # 课堂节奏
    steps = S["meta"].get("steps") or ["回顾预习", "知识精讲", "演示跟打", "实操工单", "小结预告"]
    rect(sl, MARGIN, Inches(4.32), PAGE_W - MARGIN * 2, Inches(1.74), fill=T["soft"])
    textbox(sl, MARGIN + Inches(0.3), Inches(4.46), Inches(6.0), Inches(0.4),
            [("课堂节奏（80分钟）", 12.5, T["primary"], True, False)])
    n = len(steps)
    sw = (PAGE_W - MARGIN * 2 - Inches(0.6)) / n
    for k, st in enumerate(steps[:8]):
        x = MARGIN + Inches(0.3) + k * sw
        chip(sl, x, Inches(4.96), f"{k+1}.{_clip(st, 10)}", pt=10,
             fill=T["primary"] if k % 2 == 0 else "3A4A63")
    textbox(sl, MARGIN + Inches(0.3), Inches(5.56), PAGE_W - MARGIN * 2 - Inches(0.6),
            Inches(0.42),
            [("节奏纪律：讲10分钟必须动手一次；实操环节教师只答疑不代写——卡住先查《报错翻译对照表》，再举手。",
              11, T["sub"], False, False)])


def p_chapter(D, sl, i, total, tag, num, label, items):
    """items: [(名称, 一行说明)]"""
    T = D.T
    S = D.S
    rect(sl, 0, 0, PAGE_W, PAGE_H, fill=T["pdark"], round_=False)
    rect(sl, 0, Inches(2.55), PAGE_W, Inches(1.30), fill=T["primary"], round_=False)
    textbox(sl, MARGIN, Inches(0.90), Inches(2.6), Inches(1.6),
            [(num, 64, T["accent"], True, False)])
    textbox(sl, Inches(2.9), Inches(2.80), Inches(9.6), Inches(0.8),
            [(label, 30, "FFFFFF", True, False)])
    # 章节导语
    kps = S["weekdata"].get("keypoints") or []
    if kps:
        lead = "本章聚焦：" + " · ".join(_clip(k, 18) for k in
                                        (kps if isinstance(kps, list) else [kps])[:3])
    else:
        lead = "本章按四要素逐点讲透，每个知识点一页详解、一页图解。"
    textbox(sl, Inches(2.9), Inches(1.72), Inches(9.8), Inches(0.6),
            [(lead, 13.5, "C9D4E4", False, False)], spacing=1.25)
    # 条目列表（编号+名称+说明；条目少时垂直居中防下半空旷）
    n_items = min(len(items), 5)
    list_h = n_items * 0.54
    y = Emu(int(Inches(4.20) + max(0, (Inches(2.10) - Emu(int(list_h * 914400))) / 2)))
    y = Inches(y / 914400) if False else Emu(int(Inches(4.20)) + int(max(0.0, (2.10 - list_h) / 2 * 914400)))
    for k, (nm, desc) in enumerate(items[:5], 1):
        rect(sl, Inches(2.9), y, Inches(9.6), Inches(0.44),
             fill="31415F" if k % 2 else "26355A", radius=0.16)
        textbox(sl, Inches(3.05), y, Inches(0.5), Inches(0.44),
                [(f"{k:02d}", 13, T["accent"], True, False)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(sl, Inches(3.55), y, Inches(3.4), Inches(0.44),
                [(nm, 12.5, "FFFFFF", True, False)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(sl, Inches(7.0), y, Inches(5.3), Inches(0.44),
                [(_clip(desc, 34), 10.5, "AAB6D0", False, False)],
                anchor=MSO_ANCHOR.MIDDLE)
        y = y + Inches(0.54)
    # 本章产出行（填底部+信息增量）
    outcome = ("本章产出：四要素详解页×%d · 图解页×%d · 可跟打代码页×%d · 工单与分层工单各1份"
               % (max(n_items, 1), min(n_items, 3), min(2, max(n_items - 1, 1))))
    rect(sl, Inches(2.9), Inches(6.55), Inches(9.6), Inches(0.44),
         fill="31415F", radius=0.16)
    textbox(sl, Inches(3.05), Inches(6.55), Inches(9.3), Inches(0.44),
            [(outcome, 10.5, T["accent"], False, False)], anchor=MSO_ANCHOR.MIDDLE)
    textbox(sl, MARGIN, Inches(7.08), Inches(11.5), Inches(0.34),
            [(f"{T['name']} · V1 · {tag}", 9.5, "8C99B5", False, False)])


def p_kp_detail(D, sl, i, total, tag, B, extra):
    """B = (编号, 名, 定义, 场景, 实例, 扩展)
    extra = (deep四元组或None, 教材句, 错误三元组或None)
    V1.2: deep = (原理, 判断, 逐行解释, 进阶) —— 每格'主句+深度句'两段"""
    T = D.T
    bid, name, dfn, scene, inst, ext = B
    deep, textbook, err = (extra if isinstance(extra, tuple) and len(extra) == 3
                           else (None, None, None))
    deep = deep if (deep and len(deep) == 4) else None
    chrome(sl, T, "知识精讲 · 四要素", i, total, tag)
    title_zone(sl, T, f"KNOWLEDGE {bid}", f"{bid} {name}",
               "定义 → 场景 → 实例 → 误区：一次讲透")
    x0, y0 = MARGIN, Inches(1.50)
    cw = (PAGE_W - MARGIN * 2 - Inches(0.24)) / 2
    chh = Inches(2.62)
    # 四格正文组装：主句(可放大) + 补充段(教材版/现场还原/高频报错)
    def _body(main, sup, sup_label):
        rows = []
        if main:
            rows.append((main, True))
        if sup:
            rows.append((sup_label + "  " + _clip(sup, 92), False))
        return rows or [("（见工单详解）", False)]

    if deep:
        quads = [
            ("定义", [(dfn or B[1], True), ("原理：" + _clip(deep[0], 96), False)],
             T["primary"]),
            ("使用场景", [(scene or "（见工单）", True),
                        ("怎么判断：" + _clip(deep[1], 96), False)], "3A4A63"),
            ("应用实例", [(inst or "（见工单）", True),
                        ("逐行看：" + _clip(deep[2], 96), False)], T["accent"]),
            ("扩展与误区", [(ext or "（见工单）", True),
                          ("进阶：" + _clip(deep[3], 96), False)], "B9770E"),
        ]
    else:
        quads = [
            ("定义", _body(dfn, textbook, "教材版："), T["primary"]),
            ("使用场景", [(scene or "（见工单）", True)], "3A4A63"),
            ("应用实例", [(inst or "（见工单）", True)], T["accent"]),
            ("扩展与误区", _body(ext, (f"{err[0]}：{err[1]} → {err[2]}" if err else None),
                                "高频报错："), "B9770E"),
        ]
        if not scene or len(scene) < 30:
            scen2 = D.S.get("scen") or ""
            quads[1] = ("使用场景",
                        [(scene or "车间实战", True), ("现场还原：" + _clip(scen2, 82), False)],
                        "3A4A63")
    for k, (h, body, col) in enumerate(quads):
        x = x0 + (k % 2) * (cw + Inches(0.24))
        y = y0 + (k // 2) * (chh + Inches(0.18))
        rect(sl, x, y, cw, chh, fill=T["card"], line="DCE3EB")
        rect(sl, x, y, Inches(0.07), chh, fill=col, round_=False)
        chip(sl, x + Inches(0.24), y + Inches(0.16), h, pt=10.5, fill=col,
             w_hint=Inches(1.15))
        availw = cw - Inches(0.52)
        availh = chh - Inches(0.80)
        mono = (h == "应用实例")
        if len(body) == 1:
            # 单句 → 字号放大填充整格
            txt = body[0][0]
            pt = fit_pt(txt, availw, availh, 12.5, min_pt=9.5, max_pt=15.5, ratio=1.30)
            rows = [[(txt, pt, T["ink"], False, mono)]]
        else:
            rows = []
            for txt, is_main in body:
                pt = fit_pt(txt, availw, availh * (0.60 if is_main else 0.40),
                            13 if is_main else 11, min_pt=9.5, ratio=1.26)
                rows.append([(txt, pt, T["ink"] if is_main else T["sub"],
                              is_main, mono)])
        textbox(sl, x + Inches(0.26), y + Inches(0.62), availw, availh,
                rows, spacing=1.24)


def p_kp_visual(D, sl, i, total, tag, B, chart):
    """chart = (png, 观察点list)"""
    T = D.T
    bid, name, dfn, scene = B[0], B[1], B[2], B[3]
    png, obs = chart
    chrome(sl, T, "知识精讲 · 图解", i, total, tag)
    title_zone(sl, T, f"VISUAL · {bid}", f"{name}：一张图看懂",
               "图优先：先看图再回头读代码")
    img_fit(sl, png, MARGIN, Inches(1.52), Inches(7.9), Inches(4.05))
    x = MARGIN + Inches(8.15)
    w = PAGE_W - x - MARGIN
    textbox(sl, x, Inches(1.60), w, Inches(0.45),
            [("四个观察点", 14, T["primary"], True, False)])
    obs4 = list(obs[:3])
    followup = ("追问：如果输入翻倍/样本变少，这张图会怎么变？先口答再验证。"
                if not B[5] else "追问：" + _clip(B[5], 42))
    obs4.append(followup)
    yy = Inches(2.10)
    rh = Emu(int((Inches(3.48) - Inches(0.27)) / 4))   # 4卡+3缝隙=图片可视高
    for oi, o in enumerate(obs4[:4], 1):
        rect(sl, x, yy, w, rh, fill=T["soft"])
        chip(sl, x + Inches(0.16), yy + Inches(0.12), str(oi), pt=10, fill=T["accent"],
             w_hint=Inches(0.34))
        pt = fit_pt(o, w - Inches(0.80), rh - Inches(0.20), 11, min_pt=9, max_pt=12)
        textbox(sl, x + Inches(0.58), yy + Inches(0.10), w - Inches(0.80),
                rh - Inches(0.16),
                [(o, pt, T["ink"], False, False)], spacing=1.16)
        yy = yy + rh + Emu(int(0.09 * 914400))
    # 底部定义回带（两行）
    rect(sl, MARGIN, Inches(5.72), Inches(7.9), Inches(0.98), fill=T["card"],
         line="DCE3EB")
    textbox(sl, MARGIN + Inches(0.22), Inches(5.83), Inches(7.5), Inches(0.80),
            [("一句话：" + _clip(dfn, 46), 12, T["ink"], True, False),
             ("\n何时用：" + _clip(scene, 46), 11, T["sub"], False, False)],
            spacing=1.22)


def p_code_lab(D, sl, i, total, tag, title, code, run, starter=None):
    T = D.T
    status, out = run
    chrome(sl, T, "技能实操 · 可执行代码", i, total, tag)
    ok = status == "ok"
    sub = ("已实跑验证 · 退出码 0" if ok else
           {"excerpt": "代码节选 · 完整上下文见工单与 starter",
            "context": "代码节选 · 依赖工单/starter 上下文（课堂跟打 starter 看完整运行）",
            "shell": "命令行操作 · 在终端执行（非Python）",
            "timeout": "含交互/长循环，课堂请用 starter 跟打",
            "error": "运行报错（正好当排错示范）"}.get(status, "见工单"))
    title_zone(sl, T, "CODE LAB", title, sub)
    cw = (PAGE_W - MARGIN * 2 - Inches(0.24)) * (0.56 if ok else 1.0)
    cap = starter or ("命令行 · 终端执行" if status == "shell" else
                      "示例 · 可跟打" if ok else "代码节选")
    code_panel(sl, T, MARGIN, Inches(1.50), cw, Inches(5.2), code,
               caption=cap)
    if ok:
        x = MARGIN + cw + Inches(0.24)
        w = PAGE_W - x - MARGIN
        output_panel(sl, T, x, Inches(1.50), w, Inches(5.2), out[:1400],
                     caption="真实运行输出")
    else:
        rect(sl, MARGIN, Inches(5.85),
             PAGE_W - MARGIN * 2, Inches(0.85), fill="FDF6E9", line="E5C97B")
        tip = {"excerpt": "本段为函数体/流程节选——完整可运行版本在 starter 与教师参考，课堂按工单步骤跟打。",
               "context": "本段引用工单上下文变量（starter 已备好）——跟打 starter 后取消注释对应行即可复现。",
               "shell": "在终端逐行执行；首次使用先看《课程软件与环境配置完全指南》对应章节。",
               "timeout": "含 input() 或长循环——课堂演示请直接运行 starter（已内置测试数据）。",
               "error": "报错也是教材：先读最后一行，再对照《报错翻译对照表》定位。"}.get(status, "")
        textbox(sl, MARGIN + Inches(0.25), Inches(5.99),
                PAGE_W - MARGIN * 2 - Inches(0.5),
                Inches(0.6), [(tip, 11, "8A6D1D", False, False)], spacing=1.15)


def p_errors(D, sl, i, total, tag, errs):
    T = D.T
    chrome(sl, T, "避坑指南", i, total, tag)
    title_zone(sl, T, "DEBUG · 常见报错", "报错翻译：程序'说'了什么",
               "报错是程序在说话——先读最后一行，再往上找")
    y = Inches(1.52)
    colx = [MARGIN + Inches(0.15), MARGIN + Inches(3.35), MARGIN + Inches(7.6)]
    colw = [Inches(3.05), Inches(4.1), Inches(4.35)]
    rect(sl, MARGIN, y, PAGE_W - MARGIN * 2, Inches(0.5), fill=T["primary"])
    for cx, cw2, h in zip(colx, colw, ["报错/现象", "为什么会这样", "怎么修"]):
        textbox(sl, cx, y + Inches(0.08), cw2, Inches(0.36),
                [(h, 12.5, "FFFFFF", True, False)])
    y = y + Inches(0.5)
    rh = Inches(1.05)
    for k, (e, why, fix) in enumerate(errs[:4]):
        rect(sl, MARGIN, y, PAGE_W - MARGIN * 2, rh,
             fill=T["card"] if k % 2 == 0 else T["bg"], line="E3E8EE")
        texts = [e, why, fix]
        for ci2, (cx, cw2, t) in enumerate(zip(colx, colw, texts)):
            pt = fit_pt(t, cw2 - Inches(0.2), rh - Inches(0.2), 11.5, min_pt=9.5,
                        max_pt=13)
            textbox(sl, cx, y + Inches(0.10), cw2 - Inches(0.1), rh - Inches(0.16),
                    [(t, pt, "C0392B" if ci2 == 0 else T["ink"], False, False)],
                    spacing=1.15)
        y = y + rh + Inches(0.08)
    # 底部：排错三步法
    if y < Inches(5.9):
        rect(sl, MARGIN, y + Inches(0.05), PAGE_W - MARGIN * 2, Inches(0.78), fill=T["soft"])
        steps3 = [("① 读最后一行", "报错类型+行号都在这"),
                  ("② 定位变量", "NameError=没定义/拼错"),
                  ("③ 最小复现", "注释一半再跑，二分找错")]
        sx = MARGIN + Inches(0.25)
        for nm, dd in steps3:
            textbox(sl, sx, y + Inches(0.17), Inches(3.9), Inches(0.55),
                    [(nm + "  ", 12, T["primary"], True, False),
                     (dd, 10.5, T["sub"], False, False)])
            sx = sx + Inches(4.0)


def p_workorder(D, sl, i, total, tag):
    T = D.T
    S = D.S
    meta = S["meta"]
    chrome(sl, T, "工单实战", i, total, tag)
    wono = meta.get("wono") or "—"
    woname = meta.get("woname") or S["title"]
    title_zone(sl, T, "WORK ORDER", f"工单 {wono} · {woname}",
               "按单交付：及格线保底，优秀线冲刺")
    sub = meta.get("tasks")
    steps = sub.get("steps") if isinstance(sub, dict) else None
    # 左：交付步骤 + 验收清单
    rect(sl, MARGIN, Inches(1.50), Inches(7.2), Inches(5.15), fill=T["card"], line="DCE3EB")
    textbox(sl, MARGIN + Inches(0.3), Inches(1.64), Inches(6.6), Inches(0.4),
            [("交付清单", 14, T["primary"], True, False)])
    yy = Inches(2.10)
    items = steps or [_clip(b, 40) for b in (S.get("m3") or {}).get("skills", [])] or \
        ["见工单任务书正文"]
    for k, it in enumerate(items[:5], 1):
        chip(sl, MARGIN + Inches(0.3), yy, f"{k}", pt=10, fill=T["accent"],
             w_hint=Inches(0.34))
        pt = fit_pt(str(it), Inches(6.2), Inches(0.58), 12, min_pt=10, max_pt=13)
        textbox(sl, MARGIN + Inches(0.82), yy - Inches(0.02), Inches(6.2), Inches(0.58),
                [(str(it), pt, T["ink"], False, False)], spacing=1.18)
        yy = yy + Inches(0.64)
    # 验收清单（复选三件）
    vy = Inches(4.95)
    rect(sl, MARGIN + Inches(0.3), vy, Inches(6.6), Inches(1.52), fill=T["soft"])
    textbox(sl, MARGIN + Inches(0.52), vy + Inches(0.10), Inches(6.2), Inches(0.36),
            [("验收清单（教师按此打分）", 12, T["primary"], True, False)])
    checks = ["程序运行无报错，输出与示例一致",
              "截图含完整运行结果与文件名",
              "变量命名规范率达标（snake_case）"]
    cy2 = vy + Inches(0.48)
    for c in checks:
        bx = MARGIN + Inches(0.52)
        b = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, bx, cy2 + Inches(0.03),
                                Inches(0.16), Inches(0.16))
        b.fill.background()
        b.line.color.rgb = rgb(T["primary"])
        b.line.width = Pt(1.2)
        b.shadow.inherit = False
        textbox(sl, bx + Inches(0.26), cy2 - Inches(0.04), Inches(6.0), Inches(0.32),
                [(c, 10.5, T["ink"], False, False)])
        cy2 = cy2 + Inches(0.34)
    # 右：及格/优秀 + 提交物
    x = MARGIN + Inches(7.45)
    w = PAGE_W - x - MARGIN
    sp, sg = _fmt_std(meta.get("sp")), _fmt_std(meta.get("sg"))
    for k, (h, b, col) in enumerate([("及格线 · D/C层", sp, "3A4A63"),
                                     ("优秀线 · B/A层", sg, T["accent"])]):
        y = Inches(1.50) + k * Inches(2.05)
        rect(sl, x, y, w, Inches(1.85), fill=T["soft"])
        textbox(sl, x + Inches(0.26), y + Inches(0.14), w - Inches(0.5), Inches(0.4),
                [(h, 13.5, col, True, False)])
        pt = fit_pt(str(b), w - Inches(0.55), Inches(1.05), 12, min_pt=9.5, max_pt=13.5)
        textbox(sl, x + Inches(0.26), y + Inches(0.54), w - Inches(0.55), Inches(1.05),
                [(str(b), pt, T["ink"], False, False)], spacing=1.22)
        textbox(sl, x + Inches(0.26), y + Inches(1.54), w - Inches(0.5), Inches(0.3),
                [("检查方式：" + ("运行+截图" if k == 0 else "运行+规范+答辩追问"),
                  10, T["sub"], False, False)])
    rect(sl, x, Inches(5.62), w, Inches(1.03), fill=T["pdark"])
    textbox(sl, x + Inches(0.26), Inches(5.75), w - Inches(0.5), Inches(0.8),
            [("提交物", 12, T["accent"], True, False),
             ("\n代码文件+运行截图+工单决策记录（上传学习平台）", 10.5, "D8E1EC", False, False)],
            spacing=1.25)


def p_abcd(D, sl, i, total, tag, abcd):
    T = D.T
    chrome(sl, T, "分层任务", i, total, tag)
    title_zone(sl, T, "A/B/C/D LAYERS", "同一工单，四条爬梯",
               "按当前水平选起点，D层保底人人可交付，A层给足挑战")
    labels = [("A", "挑战层", "C0392B"), ("B", "进阶层", T["accent"]),
              ("C", "基础层", T["primary"]), ("D", "保底层", "3A4A63")]
    x0, y0 = MARGIN, Inches(1.52)
    cw = (PAGE_W - MARGIN * 2 - Inches(0.54)) / 4
    for k, key in enumerate(["A", "B", "C", "D"]):
        rec = abcd.get(key) or {}
        L, zh, col = labels[["A", "B", "C", "D"].index(key)]
        x = x0 + k * (cw + Inches(0.18))
        rect(sl, x, y0, cw, Inches(5.1), fill=T["card"], line="DCE3EB")
        rect(sl, x, y0, cw, Inches(0.85), fill=col, round_=False)
        textbox(sl, x + Inches(0.2), y0 + Inches(0.10), cw - Inches(0.4), Inches(0.4),
                [(f"{L} 层 · {zh}", 14, "FFFFFF", True, False)])
        goal = rec.get("goal", "")
        std = rec.get("std", "")
        steps = rec.get("steps", [])
        pt = fit_pt(goal, cw - Inches(0.4), Inches(0.92), 11.5, min_pt=9.5, max_pt=13)
        textbox(sl, x + Inches(0.2), y0 + Inches(1.00), cw - Inches(0.4), Inches(0.92),
                [(goal, pt, T["ink"], True, False)], spacing=1.2)
        chip(sl, x + Inches(0.2), y0 + Inches(2.02), f"达标：{_clip(std, 16)}", pt=9.5,
             fill=T["soft"], fg=T["ink"])
        yy = y0 + Inches(2.56)
        for st in steps[:4]:
            pt = fit_pt("· " + str(st), cw - Inches(0.4), Inches(0.52), 10.5, min_pt=9)
            textbox(sl, x + Inches(0.2), yy, cw - Inches(0.4), Inches(0.55),
                    [("· " + str(st), pt, T["sub"], False, False)], spacing=1.15)
            yy = yy + Inches(0.62)
        # 选层建议
        tip = {"A": "卡壳>10分钟→降B层，先拿过程分",
               "B": "完成C层后冲刺：先跑通再优化",
               "C": "照示例改参数，跑通即得分",
               "D": "逐行跟打示例，跑通就是胜利"}[key]
        textbox(sl, x + Inches(0.2), y0 + Inches(4.58), cw - Inches(0.4), Inches(0.5),
                [(tip, 9.5, col, False, False)], spacing=1.12)


def p_decision(D, sl, i, total, tag, dec):
    T = D.T
    chrome(sl, T, "方案决策", i, total, tag)
    title_zone(sl, T, "DECISION MATRIX", dec.get("title", "方案对比与选型"),
               "工程不是选最好的，是选当前约束下最划算的")
    header = dec.get("header", [])
    rows = dec.get("rows", [])
    y = Inches(1.55)
    colw = (PAGE_W - MARGIN * 2) / max(len(header), 1)
    rect(sl, MARGIN, y, PAGE_W - MARGIN * 2, Inches(0.52), fill=T["primary"])
    for j, h in enumerate(header):
        textbox(sl, MARGIN + j * colw + Inches(0.12), y + Inches(0.10),
                colw - Inches(0.2), Inches(0.36), [(h, 12, "FFFFFF", True, False)])
    y = y + Inches(0.52)
    note = dec.get("note", "")
    zone_bottom = Inches(6.96)
    note_h = Inches(0.80) if note else Inches(0.05)
    rows_zone = zone_bottom - note_h - y
    rh = Emu(int(min(Inches(1.15),
                      (rows_zone - Inches(0.07) * len(rows)) / max(len(rows), 1))))
    if rh < Inches(0.55):
        rh = Inches(0.55)
    for k, row in enumerate(rows):
        rect(sl, MARGIN, y, PAGE_W - MARGIN * 2, rh,
             fill=T["card"] if k % 2 == 0 else T["bg"], line="E3E8EE")
        for j, v in enumerate(row):
            pt = fit_pt(str(v), colw - Inches(0.3), rh - Inches(0.14), 11.5,
                        min_pt=9.5, max_pt=13.5)
            textbox(sl, MARGIN + j * colw + Inches(0.14), y + Inches(0.06),
                    colw - Inches(0.24), rh - Inches(0.12),
                    [(str(v), pt, T["accent"] if j == len(row) - 1 else T["ink"],
                      j == 0, False)], spacing=1.15, anchor=MSO_ANCHOR.MIDDLE)
        y = y + rh + Inches(0.07)
    if note:
        nh = min(Inches(0.75), zone_bottom - y - Inches(0.05))
        if nh > Inches(0.45):
            rect(sl, MARGIN, y + Inches(0.05), PAGE_W - MARGIN * 2, nh, fill=T["soft"])
            textbox(sl, MARGIN + Inches(0.25), y + Inches(0.16),
                    PAGE_W - MARGIN * 2 - Inches(0.5),
                    nh - Inches(0.2), [("决策纪律：" + _clip(note, 60), 11.5,
                                        T["primary"], False, False)], spacing=1.2)


def p_check(D, sl, i, total, tag):
    T = D.T
    S = D.S
    meta = S["meta"]
    chrome(sl, T, "课堂检查", i, total, tag)
    title_zone(sl, T, "CHECK · 当堂验收", "做完不算完，验过才算数",
               "教师抽查 + 同桌互查 + 运行截图三选二")
    quiz = meta.get("quiz")
    qs = [quiz] if isinstance(quiz, str) and quiz else (list(quiz)[:2] if quiz else [])
    if not qs:
        qs = [f"{meta.get('wono','本课')}的及格线是什么？口头复述一遍",
              "把你最容易写错的一行指给同桌看，说明为什么"]
    y = Inches(1.55)
    for qi, q in enumerate(qs[:2], 1):
        rect(sl, MARGIN, y, Inches(6.9), Inches(1.42), fill=T["card"], line="DCE3EB")
        chip(sl, MARGIN + Inches(0.24), y + Inches(0.14), f"检查点 {qi}", pt=10.5,
             fill=T["accent"], w_hint=Inches(1.15))
        pt = fit_pt(str(q), Inches(6.3), Inches(0.66), 12, min_pt=10, max_pt=12.5)
        textbox(sl, MARGIN + Inches(0.24), y + Inches(0.48), Inches(6.4), Inches(0.6),
                [(str(q), pt, T["ink"], False, False)], spacing=1.2)
        textbox(sl, MARGIN + Inches(0.24), y + Inches(1.10), Inches(6.4), Inches(0.3),
                [("提示：答案都在本节'四要素详解'页——翻回去指给同桌看",
                  9.5, T["sub"], False, False)])
        y = y + Inches(1.58)
    # 右侧：评分构成
    x = MARGIN + Inches(7.2)
    w = PAGE_W - x - MARGIN
    rect(sl, x, Inches(1.55), w, Inches(2.86), fill=T["soft"])
    textbox(sl, x + Inches(0.26), Inches(1.68), w - Inches(0.5), Inches(0.4),
            [("当堂评分构成", 13.5, T["primary"], True, False)])
    comp = [("运行通过", 40), ("规范与注释", 20), ("决策记录", 20), ("互查反馈", 20)]
    yy = Inches(2.18)
    for nm, v in comp:
        rect(sl, x + Inches(0.26), yy, Inches(2.1), Inches(0.3), fill="D8E1EC", round_=False)
        rect(sl, x + Inches(0.26), yy, Emu(int(Inches(2.1) * v / 100)), Inches(0.3),
             fill=T["primary"], round_=False)
        textbox(sl, x + Inches(2.5), yy - Inches(0.05), w - Inches(2.8), Inches(0.4),
                [(f"{nm} {v}%", 11, T["ink"], False, False)])
        yy = yy + Inches(0.5)
    textbox(sl, x + Inches(0.26), yy + Inches(0.02), w - Inches(0.5), Inches(0.4),
            [("未过怎么办：当堂改→教师复核→记录到错题本", 10, T["sub"], False, False)])
    # 中部：评分线
    rect(sl, MARGIN, Inches(4.78), PAGE_W - MARGIN * 2, Inches(1.05), fill=T["pdark"])
    sp = _fmt_std(meta.get("sp")) or "—"
    sg = _fmt_std(meta.get("sg")) or "—"
    textbox(sl, MARGIN + Inches(0.3), Inches(4.92), Inches(11.9), Inches(0.78),
            [("及格线：", 12.5, "D8E1EC", True, False),
             (_clip(sp, 52), 12.5, "FFFFFF", False, False),
             ("\n优秀线：", 12.5, "D8E1EC", True, False),
             (_clip(sg, 52), 12.5, "F5C08A", False, False)],
            spacing=1.3)


def p_summary(D, sl, i, total, tag, png, takeaways, action):
    T = D.T
    chrome(sl, T, "本课小结", i, total, tag)
    title_zone(sl, T, "SUMMARY", "一张图带走本课", "讲给自己听一遍，才算真的学会")
    img_fit(sl, png, MARGIN, Inches(1.55), Inches(8.3), Inches(4.3))
    x = MARGIN + Inches(8.55)
    w = PAGE_W - x - MARGIN
    textbox(sl, x, Inches(1.62), w, Inches(0.45),
            [("三句话总结", 14, T["primary"], True, False)])
    yy = Inches(2.10)
    for k, t in enumerate(takeaways[:3], 1):
        rect(sl, x, yy, w, Inches(0.98), fill=T["soft"])
        chip(sl, x + Inches(0.16), yy + Inches(0.12), str(k), pt=10, fill=T["accent"],
             w_hint=Inches(0.34))
        pt = fit_pt(t, w - Inches(0.78), Inches(0.66), 11, min_pt=9, max_pt=12)
        textbox(sl, x + Inches(0.58), yy + Inches(0.10), w - Inches(0.78), Inches(0.7),
                [(t, pt, T["ink"], False, False)], spacing=1.16)
        yy = yy + Inches(1.08)
    # 下一步行动卡（第4卡）
    rect(sl, x, yy, w, Inches(1.10), fill=T["pdark"])
    textbox(sl, x + Inches(0.2), yy + Inches(0.10), w - Inches(0.4), Inches(0.34),
            [("下一步行动", 12, T["accent"], True, False)])
    textbox(sl, x + Inches(0.2), yy + Inches(0.44), w - Inches(0.4), Inches(0.6),
            [(_clip(action, 64), 10.5, "D8E1EC", False, False)], spacing=1.18)


def p_preview(D, sl, i, total, tag, nxt, why, hw):
    T = D.T
    S = D.S
    chrome(sl, T, "课后与预告", i, total, tag)
    title_zone(sl, T, "NEXT & HOMEWORK", "下课之后，上课之前",
               "作业当堂布置当堂记：写进工单本，别靠脑子")
    # 左：作业 + 提交物
    rect(sl, MARGIN, Inches(1.52), Inches(6.4), Inches(4.35), fill=T["card"], line="DCE3EB")
    textbox(sl, MARGIN + Inches(0.28), Inches(1.66), Inches(5.8), Inches(0.4),
            [("今日作业", 14, T["primary"], True, False)])
    yy = Inches(2.14)
    for k, h in enumerate(hw[:4], 1):
        t = str(h)
        pt = fit_pt(t, Inches(5.6), Inches(0.55), 11.5, min_pt=9.5, max_pt=13)
        chip(sl, MARGIN + Inches(0.28), yy, str(k), pt=10, fill=T["accent"],
             w_hint=Inches(0.32))
        textbox(sl, MARGIN + Inches(0.75), yy - Inches(0.02), Inches(5.4), Inches(0.58),
                [(t, pt, T["ink"], False, False)], spacing=1.18)
        yy = yy + Inches(0.62)
    dy = Inches(4.95)
    if yy + Inches(0.9) > dy:
        dy = yy + Inches(0.05)
    rect(sl, MARGIN + Inches(0.28), dy, Inches(5.85), Inches(0.82), fill=T["soft"])
    textbox(sl, MARGIN + Inches(0.48), dy + Inches(0.10), Inches(5.5), Inches(0.62),
            [("提交物：", 11, T["primary"], True, False),
             (f"学号_姓名_W{S['week']:02d}.py + 运行截图（含文件名）+ 工单决策记录",
              10.5, T["ink"], False, False)], spacing=1.25)
    # 右：下次预告 + 为什么学
    x = MARGIN + Inches(6.65)
    w = PAGE_W - x - MARGIN
    rect(sl, x, Inches(1.52), w, Inches(4.35), fill=T["pdark"])
    textbox(sl, x + Inches(0.3), Inches(1.68), w - Inches(0.6), Inches(0.4),
            [("下次课", 13, T["accent"], True, False)])
    npt = 18 if est_lines(nxt, 18, w - Inches(0.6)) <= 2 else 15
    textbox(sl, x + Inches(0.3), Inches(2.14), w - Inches(0.6), Inches(1.0),
            [(nxt, npt, "FFFFFF", True, False)], spacing=1.25)
    textbox(sl, x + Inches(0.3), Inches(3.30), w - Inches(0.6), Inches(0.34),
            [("为什么接下来学它", 12, T["accent"], True, False)])
    ptw = fit_pt(why, w - Inches(0.6), Inches(1.35), 12, min_pt=10, max_pt=13)
    textbox(sl, x + Inches(0.3), Inches(3.68), w - Inches(0.6), Inches(1.35),
            [(why, ptw, "D8E1EC", False, False)], spacing=1.28)
    textbox(sl, x + Inches(0.3), Inches(5.10), w - Inches(0.6), Inches(0.66),
            [("预习动作：微课视频 + 导学单先行；带着一个问题上考场。",
              11.5, "C9D4E4", False, False)], spacing=1.25)
    # 底部工具条
    rect(sl, MARGIN, Inches(6.12), PAGE_W - MARGIN * 2, Inches(0.85), fill=T["soft"])
    textbox(sl, MARGIN + Inches(0.3), Inches(6.24), Inches(11.9), Inches(0.62),
            [("工具链：PyCharm CE（主编辑器） · Jupyter（实训） · Git/GitHub（每周提交） · conda环境",
              12, T["primary"], False, False),
             ("\n报错了？先查《报错翻译对照表》，再看微课'排错三步法'。", 11, T["sub"], False, False)],
            spacing=1.3)




def p_kp_window(D, sl, i, total, tag, W):
    """知识窗页：业界12讲有而主线无直接实操的知识点（原理/场景/逐行/进阶四句）"""
    T = D.T
    bid, name = W[0], W[1]
    dfn, scene, inst, ext = W[2], W[3], W[4], W[5]
    chrome(sl, T, "知识窗 · 考点拓展", i, total, tag)
    title_zone(sl, T, f"WINDOW · {bid}", f"{name}",
               "1+X考点对照知识窗：原理入门 + 自学路径（主线之外的一扇窗）")
    x0, y0 = MARGIN, Inches(1.50)
    cw = (PAGE_W - MARGIN * 2 - Inches(0.24)) / 2
    chh = Inches(2.62)
    quads = [
        ("是什么", dfn, T["primary"]),
        ("何时用", scene, "3A4A63"),
        ("最小示例", inst, T["accent"]),
        ("进阶方向", ext, "B9770E"),
    ]
    for k, (h, b, col) in enumerate(quads):
        x = x0 + (k % 2) * (cw + Inches(0.24))
        y = y0 + (k // 2) * (chh + Inches(0.18))
        rect(sl, x, y, cw, chh, fill=T["card"], line="DCE3EB")
        rect(sl, x, y, Inches(0.07), chh, fill=col, round_=False)
        chip(sl, x + Inches(0.24), y + Inches(0.16), h, pt=10.5, fill=col,
             w_hint=Inches(1.15))
        pt = fit_pt(b, cw - Inches(0.52), chh - Inches(0.80), 12.5, min_pt=9.5,
                    max_pt=13.5)
        textbox(sl, x + Inches(0.26), y + Inches(0.62), cw - Inches(0.52),
                chh - Inches(0.80), [(b, pt, T["ink"], False, False)], spacing=1.26)




def p_result_shot(D, sl, i, total, tag, png, title, checks):
    """工单完成效果图页：真实运行截图 + '你应该看到'检查点"""
    T = D.T
    chrome(sl, T, "工单实战 · 完成效果图", i, total, tag)
    title_zone(sl, T, "TARGET · 完成后长这样", title,
               "工单交付的'标准照'——做到与图中一致即达标（数字可因随机种子略有差异）")
    img_fit(sl, png, MARGIN, Inches(1.52), Inches(8.6), Inches(3.6))
    x = MARGIN + Inches(8.85)
    w = PAGE_W - x - MARGIN
    textbox(sl, x, Inches(1.60), w, Inches(0.45),
            [("四个自检点", 14, T["primary"], True, False)])
    yy = Inches(2.10)
    rh = Emu(int((Inches(3.02) - Inches(0.24)) / 4))
    for oi, c in enumerate(checks[:4], 1):
        rect(sl, x, yy, w, rh, fill=T["soft"])
        chip(sl, x + Inches(0.16), yy + Inches(0.10), "✓" if False else str(oi),
             pt=10, fill=T["accent"], w_hint=Inches(0.34))
        pt = fit_pt(c, w - Inches(0.80), rh - Inches(0.18), 11, min_pt=9, max_pt=12)
        textbox(sl, x + Inches(0.58), yy + Inches(0.09), w - Inches(0.80),
                rh - Inches(0.14),
                [(c, pt, T["ink"], False, False)], spacing=1.16)
        yy = yy + rh + Emu(int(0.08 * 914400))
    # 底部提示条
    rect(sl, MARGIN, Inches(5.72), Inches(8.6), Inches(0.98), fill=T["card"],
         line="DCE3EB")
    textbox(sl, MARGIN + Inches(0.22), Inches(5.83), Inches(8.2), Inches(0.80),
            [("怎么看：终端退出码0+关键数字在及格线以上", 12, T["ink"], True, False),
             ("\n截图提交：运行窗口含文件名与输出，截全屏交工单", 11, T["sub"], False, False)],
            spacing=1.22)


def p_ending(D, sl, i, total, tag, nxt, todos3):
    T = D.T
    rect(sl, 0, 0, PAGE_W, PAGE_H, fill=T["pdark"], round_=False)
    rect(sl, Inches(4.42), Inches(2.10), Inches(4.5), Inches(0.09), fill=T["accent"],
         round_=False)
    textbox(sl, Inches(1.6), Inches(2.45), Inches(10.1), Inches(1.1),
            [("感谢垂听 · 动手出真知", 34, "FFFFFF", True, False)], align=PP_ALIGN.CENTER)
    textbox(sl, Inches(1.6), Inches(3.62), Inches(10.1), Inches(0.5),
            [("把今天的工单跑绿，就是给下周的自己铺路。", 14, "C9D4E4", False, False)],
            align=PP_ALIGN.CENTER)
    # 课后三件事卡
    rect(sl, Inches(2.9), Inches(4.55), Inches(7.5), Inches(1.55), fill="31415F")
    textbox(sl, Inches(3.15), Inches(4.68), Inches(7.0), Inches(0.36),
            [("课后三件事", 13, T["accent"], True, False)])
    yy = Inches(5.06)
    for k, td in enumerate(todos3, 1):
        textbox(sl, Inches(3.15), yy, Inches(7.0), Inches(0.34),
                [(f"{k}. {td}", 11.5, "D8E1EC", False, False)])
        yy = yy + Inches(0.36)
    # 下讲预告行
    textbox(sl, Inches(2.9), Inches(6.32), Inches(7.5), Inches(0.4),
            [("下次课 → " + nxt, 12, T["accent"], True, False)])
    textbox(sl, MARGIN, Inches(7.02), Inches(11.5), Inches(0.34),
            [(f"{T['name']} · V1 · {tag}", 9.5, "8C99B5", False, False)],
            align=PP_ALIGN.CENTER)


# ==================== 装配 ====================

def next_title(course, no):
    decks = {n: fn.replace(".pptx", "") for n, fn in VC.deck_files(course)}
    nxt = decks.get(no + 1)
    if nxt:
        return nxt.split("-", 2)[-1]
    return "综合项目答辩 · 把12周装进一个故事"


def next_why(course, week_idx):
    """下次课的学习动机（下周剧情/主题）"""
    M = VC.PACK[course]["module"]
    key = "ai48" if course == "ai48" else course
    wk = week_idx + 1 if course != "ai48" else week_idx + 4
    scen = UNI.SCEN.get((key, wk), "")
    if scen:
        return _clip(scen, 96)
    if week_idx < len(M.WEEKS):
        for c in M.WEEKS[week_idx]["content"]:
            if c.startswith("工单") or c.startswith("本周主题"):
                return "下一站：" + c[:88]
    return "课程收官：把所学串成完整交付物，答辩见真章。"


def basics_pair(course, week_idx, details, focus):
    """details 与 meta3 basics 按位对齐 → {B编号: (deep四元组, 教材句, err三元组)}"""
    m3 = VC.PACK[course]["m3"].get(week_idx) or {}
    basics = m3.get("basics") or []
    errs = m3.get("errors") or []
    half = (len(details) + 1) // 2
    sl = details[:half] if focus == "A" else (details[half:] or details[:half])
    bs = basics[:half] if focus == "A" else (basics[half:] or basics[:half])
    out = {}
    for bi, B in enumerate(details):
        try:
            pos = [x[0] for x in sl].index(B[0])
            tb = bs[pos] if pos < len(bs) else ""
        except ValueError:
            tb = basics[bi] if bi < len(basics) else ""
        err = errs[bi % len(errs)] if errs else None
        dp = VD.DEEP.get((course, week_idx), {}).get(B[0])
        out[B[0]] = (dp, tb, err)
    return out


def build_deck(course, sess, exec_cache):
    T = TOKENS[course]
    D = Deck(course, sess)
    S = sess
    meta = S["meta"]
    focus = meta.get("focus", "A")
    tag = f"W{S['week']:02d}-{S['no']:02d}"

    # ---- 封面/定位/情境 ----
    D.plan(p_cover)
    if S["no"] % 2 == 1:
        D.plan(p_position)
        D.plan(p_scenario)
    else:
        D.plan(p_recap)
    D.plan(p_agenda)

    # ---- 知识精讲 ----
    details = VC.split_details(S["details"], focus)
    bmap = basics_pair(course, S["week_idx"], S["details"], focus)
    items = []
    for bi, B in enumerate(details):
        tb = bmap.get(B[0], ("", None))[0]
        items.append((B[1][:12], _clip(tb, 40) if tb else _clip(B[2], 40)))
    D.plan(p_chapter, "01", "知识精讲 · 讲透每个概念",
           items[:5] or [("本课要点", "见四要素详解")])
    n_vis = 0
    for bi, B in enumerate(details):
        D.plan(p_kp_detail, B, bmap.get(B[0], (None, "", None)))
        chart = VC.chart_for(T, course, S["week"], B[1], bi,
                             hint=(B[2] or "") + (B[3] or ""))
        if chart and n_vis < 3:
            D.plan(p_kp_visual, B, chart)
            n_vis += 1

    # ---- 技能实操（真实执行） ----
    m3 = S.get("m3") or {}
    allcodes = m3.get("code") or []
    codes = allcodes[:2]
    code_items = [(_clip(c[0], 16),
                   _clip(c[1].splitlines()[0] if c[1].splitlines() else "", 30))
                  for c in codes]
    # 条目不足5条 → 用本周技能点补满（技能实操章节页不空旷）
    if len(code_items) < 5:
        for sk in (m3.get("skills") or []):
            if len(code_items) >= 5:
                break
            code_items.append(("技能 · " + _clip(sk.split("——")[0], 12),
                               _clip(sk, 34)))
    if not code_items:
        code_items = [("跟打 starter", "对照工单步骤逐行实现")]
    D.plan(p_chapter, "02", "技能实操 · 代码跑起来", code_items)
    prev = []
    prelude = VC.load_prelude(course)
    if prelude:
        prev.append(prelude)
    for wi in range(1, S["week_idx"]):
        wm = VC.PACK[course]["m3"].get(wi)
        if wm:
            prev += [c[1] for c in wm.get("code", [])]
    for ci, (ct, ccode) in enumerate(codes):
        prefix = prev + [c[1] for k2, c in enumerate(allcodes) if k2 != ci]
        key = hash((ccode, tuple(prefix[-8:])))
        if key not in exec_cache:
            exec_cache[key] = VC.run_snippet(ccode, prefix_codes=prefix)
        D.plan(p_code_lab, ct[:20], ccode, exec_cache[key])

    # ---- 避坑 ----
    errs = (m3.get("errors") or [])[:4]
    if errs:
        D.plan(p_errors, errs)
    # ---- 知识窗（1+X考点对照·ai48对应周，首课即上下两节都带）----
    if course == "ai48":
        wins = VD.DEEP_WINDOW.get(("ai48", S["week_idx"])) or {}
        for bid, w4 in wins.items():
            nm = {"W-KM": "K-Means与无监督聚类", "W-MN": "MNIST基准",
                  "W-RPI": "树莓派/工业网关边缘部署", "W-SP": "语音识别与合成"}[bid]
            D.plan(p_kp_window, (bid, nm) + tuple(w4))

    # ---- 工单与分层 ----
    D.plan(p_chapter, "03", "工单实战 · 按单交付",
           [("交付清单", "按工单步骤逐项打勾"),
            ("及格/优秀线", "D/C保底 · B/A冲刺"),
            ("A/B/C/D分层", "按当前水平选起点")])
    D.plan(p_workorder)
    # 完成效果图（71d轮）：真实运行截图，让学生看到工单完成的样子
    if course == "pp":
        # 上节(奇)取周键；下节(偶)的第10/14/16次课用独立完成态
        key = (S["no"] if S["no"] in (10, 14, 16) else S["week_idx"])
        if key in SHOT_MAP:
            png_name, ttl, checks = SHOT_MAP[key]
        elif S["week_idx"] in SHOT_MAP:
            png_name, ttl, checks = SHOT_MAP[S["week_idx"]]
        else:
            png_name = None
        if png_name:
            png = os.path.join(MAT, VC.PACK[course]["folder"], "V1授课PPT", "_效果图", png_name)
            png = os.path.normpath(png)
            if os.path.exists(png):
                D.plan(p_result_shot, png, ttl, checks)
    abcd = m3.get("abcd") or {}
    if abcd:
        D.plan(p_abcd, abcd)
    dec = meta.get("dec")
    if dec and isinstance(dec, dict) and dec.get("rows"):
        D.plan(p_decision, dec)

    # ---- 检查/小结/预告 ----
    D.plan(p_check)
    branches = [(d[1][:8], [d[2][:14]]) for d in details[:5]] or \
        [("工单交付", ["跑通", "截图", "上传"])]
    try:
        mm = VC.summary_mindmap(T, course, S["week"], branches)
        takeaways = [f"{d[1]}：{_clip(d[2], 24)}" for d in details[:3]] or \
            ["四要素闭环：定义→场景→实例→误区"]
        wono = meta.get("wono") or "本课工单"
        action = f"①工单{wono}收尾跑绿并上传 ②错题本记1条 ③预习微课+导学单"
        D.plan(p_summary, mm, takeaways, action)
    except Exception:
        pass
    hw_final = S["weekdata"].get("homework") or meta.get("hw") or ["完成本课工单并截图上传"]
    D.plan(p_preview, next_title(course, S["no"]), next_why(course, S["week_idx"]), hw_final)
    wono2 = meta.get("wono") or "本课"
    todos3 = [f"工单{wono2}跑绿并上传学习平台", "错题本记1条今天踩的坑", "预习微课+导学单"]
    D.plan(p_ending, next_title(course, S["no"]), todos3)

    outdir = os.path.join(MAT, VC.PACK[course]["folder"], "V1授课PPT")
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, S["filename"])
    D.render_all(tag)
    D.save(out)
    return len(D.pages)


def main(course):
    exec_cache = {}
    total = 0
    decks = 0
    for sess in VC.sessions(course):
        n = build_deck(course, sess, exec_cache)
        total += n
        decks += 1
        print(f"  [{course}] {sess['filename'][:40]}  {n}p")
    print(f"[{course}] decks={decks} pages={total}")
    return decks, total


if __name__ == "__main__":
    for c in (sys.argv[1:] or ["py"]):
        main(c)
