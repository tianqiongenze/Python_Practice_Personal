# -*- coding: utf-8 -*-
"""生成《六步法任务单 16 周合订本》docx：每课一节，六步表格 + 学生填写区"""
import os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lessons_data import LESSONS

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "03-六步法任务单", "六步法任务单-16周合订本.docx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)


def font(run, size=10.5, bold=False, cn="宋体", color=None):
    run.font.name = "Calibri"; run.font.size = Pt(size); run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    if color:
        run.font.color.rgb = RGBColor(*color)


def shade(cell, hexcolor):
    tcPr = cell._element.get_or_add_tcPr()
    el = OxmlElement("w:shd"); el.set(qn("w:fill"), hexcolor); tcPr.append(el)


def cell_text(cell, text, size=10, bold=False, cn="宋体", color=None):
    cell.paragraphs[0].text = ""
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        r = p.add_run(ln); font(r, size, bold, cn, color)


doc = Document()
for s in doc.sections:
    s.top_margin = s.bottom_margin = Cm(1.8)
    s.left_margin = s.right_margin = Cm(1.9)
style = doc.styles["Normal"]
style.font.name = "Calibri"; style.font.size = Pt(10.5)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

# ================= 封面 =================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("《工业互联网平台应用》\n德国双元制六步法任务单\n16 周合订本"); font(r, 24, True, "黑体", (0x1E, 0x3A, 0x8A))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("贯穿项目：启明智造·数控机加车间预测性维护\n课程编码 B46031017 ｜ 80 学时 ｜ 第 4 学期\n班级：__________  组号：__________  组长：__________")
font(r, 12)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("使用说明：每次课一节。白色区课前/课中填写，浅黄区课后补充。任务单即过程考核 30% 的直接证据，缺一次扣实训分。")
font(r, 10, False, "楷体", (0x92, 0x40, 0x0E))
doc.add_page_break()

# ================= 每课一节 =================
for L in LESSONS:
    t = L["task"]
    # 标题行
    p = doc.add_paragraph()
    r = p.add_run(f"第 {L['week']:02d} 周任务单　{t['name']}")
    font(r, 15, True, "黑体", (0x1E, 0x3A, 0x8A))
    p = doc.add_paragraph()
    r = p.add_run(f"里程碑：{L['milestone']}　｜　组号：______　｜　日期：______　｜　轮值角色：组长____ 接入____ 建模____ 分析____")
    font(r, 9.5, False, "楷体", (0x47, 0x55, 0x69))

    tb = doc.add_table(rows=0, cols=2)
    tb.style = "Table Grid"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = (Cm(2.6), Cm(14.2))

    def add_row(step, content, fill_header=True, header_color="DBEAFE"):
        row = tb.add_row()
        c0, c1 = row.cells
        cell_text(c0, step, 10.5, True, "黑体", (0x1E, 0x3A, 0x8A))
        shade(c0, header_color)
        cell_text(c1, content, 9.5)
        return c1

    # ① 资讯
    info_titles = "；".join(x[0] for x in L["info"])
    add_row("① 资讯\n(25min)",
            f"任务情境：{L['cover_sub']}\n"
            f"核心材料：{info_titles}\n"
            f"资讯问题链（课前/课中填写）：\n"
            f"Q1 本任务要交付的核心成果是什么？\n答：________________________________________\n"
            f"Q2 依赖上一次课的哪些交付物？\n答：________________________________________\n"
            f"Q3 本组预判的最大技术风险是什么？信息源在哪？\n答：________________________________________")

    # ② 计划
    plans = "\n".join(f"{chr(65+i)}：{x.splitlines()[0]}" for i, x in enumerate(L["plan"]))
    add_row("② 计划\n(25min)",
            f"候选技术路线：\n{plans}\n\n"
            f"本组计划表（五要素）：\n"
            f"分工（谁）：____________________________________________\n"
            f"任务（做什么）：________________________________________\n"
            f"顺序（先做什么）：______________________________________\n"
            f"工时（多少分钟）：______________________________________\n"
            f"资料（卡住找什么）：____________________________________")

    # ③ 决策
    add_row("③ 决策\n(20min)",
            "选定路线：________（A/B/C）\n"
            "三条决策理由：①____________ ②____________ ③____________\n"
            "被否决路线及否决理由：____________________________________\n"
            "风险预判与对策：________________________________________\n"
            "组长签字：________　时间：________")

    # ④ 实施
    steps = "\n".join(f"{i+1}. {s}" for i, s in enumerate(t["steps"]))
    add_row("④ 实施\n(90min)",
            f"实施步骤（按序执行，完成打勾）：\n{steps}\n\n"
            f"执行记录（命令/配置要点/遇到的问题）：\n____________________________________________________________\n"
            f"____________________________________________________________")

    # ⑤ 检查
    acc = "\n".join(f"☐ {a}" for a in t["accept"])
    add_row("⑤ 检查\n(25min)",
            f"验收标准（逐项自检 + 组间互检）：\n{acc}\n\n"
            f"自检结论：____________________　互检组：______　互检结论：________________\n"
            f"双签字：自检________　互检________\n\n"
            f"安全规范重申（逐项打勾，一票否决项）：\n"
            f"☐ 断电挂牌操作　☐ 防静电腕带　☐ 设备接地确认　☐ 参数修改前数据备份　☐ 急停按钮在位\n"
            f"安全签字：________\n\n"
            f"企业元验收（师傅/甲方代表·启明智造设备科 签认处，企业元验收计入过程考核）：\n"
            f"功能可用□　参数留痕□　数据可信□　签认：________　日期：________")

    # ⑥ 评估
    add_row("⑥ 评估\n(15min)",
            "评价量表（4 维勾选）：\n"
            "功能达成：□A 一次成功　□B 二次调试　□C 主体通过　□D 关键失败\n"
            "工程规范：□A 完全规范　□B 个别不规范　□C 多处不规范　□D 无规范\n"
            "排错能力：□A 独立定位　□B 提示下定位　□C 协助解决　□D 全靠教师\n"
            "协作贡献：□A 履职+输出　□B 履职完整　□C 基本参与　□D 搭车\n\n"
            "学习反思三问：\n"
            "Q1 本周最卡的一步与你的解法：________________________________\n"
            "Q2 与企业现场做法的差距在哪：________________________________\n"
            "Q3 下周开工前要提前准备什么：________________________________\n\n"
            "本组一条「下次改进」：______________________________________\n"
            "个人收获一句话：____________________________________________")
    p = doc.add_paragraph()
    r = p.add_run(f"交付物：{t['deliver']}　｜　教师评分：______　评阅人：______")
    font(r, 9.5, True, "楷体", (0x92, 0x40, 0x0E))
    doc.add_page_break()

# ================= 尾页：使用统计 =================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("任务单提交与评分记录表（教师用）"); font(r, 14, True, "黑体", (0x1E, 0x3A, 0x8A))
tb = doc.add_table(rows=1, cols=5); tb.style = "Table Grid"
hdr = ["周次", "任务单提交", "质量评分(100)", "互检签字", "备注"]
for j, h in enumerate(hdr):
    cell_text(tb.rows[0].cells[j], h, 10, True); shade(tb.rows[0].cells[j], "DBEAFE")
for L in LESSONS:
    row = tb.add_row()
    cell_text(row.cells[0], f"W{L['week']:02d}", 9.5, True)
    for j in range(1, 5):
        cell_text(row.cells[j], "", 9.5)

doc.save(OUT)
print("任务单合订本：", OUT)
