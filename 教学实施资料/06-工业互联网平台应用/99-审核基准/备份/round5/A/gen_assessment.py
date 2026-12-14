# -*- coding: utf-8 -*-
"""生成 04-考核评价：期末机试试题与评分细则 docx + 过程考核评分表 xlsx"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(BASE, "04-考核评价")
os.makedirs(OUTDIR, exist_ok=True)


def font(run, size=10.5, bold=False, cn="宋体", color=None):
    run.font.name = "Calibri"; run.font.size = Pt(size); run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    if color:
        run.font.color.rgb = RGBColor(*color)


def h1(doc, text, size=16):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); font(r, size, True, "黑体", (0x1E, 0x3A, 0x8A))


def h2(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text); font(r, 13, True, "黑体", (0x1E, 0x3A, 0x8A))


def para(doc, text, size=10.5, bold=False, cn="宋体", color=None):
    p = doc.add_paragraph(); r = p.add_run(text); font(r, size, bold, cn, color)
    return p

# ================= 0. 试卷源数据区（A/B 卷同构不同参数；评分点与分值结构 20/20/25/25/10 两卷一致） =================
EXAM_META = "课程编码：B46031017 ｜ 考试形式：上机实操（闭卷·独立完成·全程录屏） ｜ 时长：40 分钟 ｜ 满分 100 分（占课程总评 35%）"
EXAM_NOTICE = "考生注意：①平台环境已预启动，模拟器代码位于桌面 workshop/simulator；②所有配置与操作必须在本机完成；③发现作弊该科记零分；④提前完成可申请检查加分。"

PAPERS = [
    {
        "title": "《工业互联网平台应用》期末机试试题（A 卷）",
        "brief": "新进一台磨齿机 CNC-TEST，要求你作为平台实施工程师，在 40 分钟内完成该设备从接入到监控的最小可用链路交付，共 5 项任务：",
        "tasks": [
            ("任务 1（20 分）设备创建与接入",
             "① 创建设备 CNC-TEST，机型 VMG300 磨齿机；② 配置 Access Token 接入；③ 用 MQTTX 或模拟器推送 3 条遥测（spindle_speed=4800, vibration=1.85, bearing_temp=61.5；第 3 条 vibration=3.1 触发超限）。要求：平台最新遥测可见 3 个点位。"),
            ("任务 2（20 分）物模型与属性规范",
             "① 为 CNC-TEST 绑定 Device Profile「磨齿机」；② 按《物模型设计表》规范录入 6 个动态属性（单位/量程/阈值注明出处）；③ 静态属性 machine_type=VMG300、rated_current=15.0。要求：属性与遥测键一一对应。"),
            ("任务 3（25 分）告警规则配置",
             "① 配置告警规则：bearing_temp ≥ 70 持续 60s，级别 CRITICAL，类型 spindle_overheat；② 配置清除条件 <65 持续 5min（迟滞）；③ 现场演示触发：把任务 1 第 3 条数据调整为持续超限载荷，验证告警 Active。要求：防抖与迟滞参数截图留证。"),
            ("任务 4（25 分）可视化曲线",
             "① 在大屏新建曲线组件显示 CNC-TEST 振动遥测；② 叠加 2.8mm/s 恒值线（阈值参考）；③ 组件命名规范（设备名_点位_单位）。要求：曲线实时刷新且阈值线可见。"),
            ("任务 5（10 分）工程规范与记录",
             "① 全程命令行/界面操作记录在《机试操作日志》（时间+动作+结果三列）；② 完成后按 6S 恢复工位；③ 提交录屏与日志。"),
        ],
    },
]
# ---- B 卷（备用卷，同构不同参数）：五轴加工中心 CNC-B02 / VMX420 ----
PAPERS.append({
    "title": "《工业互联网平台应用》期末机试试题（B 卷）",
    "brief": "新进一台五轴加工中心 CNC-B02，要求你作为平台实施工程师，在 40 分钟内完成该设备从接入到监控的最小可用链路交付，共 5 项任务：",
    "tasks": [
        ("任务 1（20 分）设备创建与接入",
         "① 创建设备 CNC-B02，机型 VMX420 五轴加工中心；② 配置 Access Token 接入；③ 用 MQTTX 或模拟器推送 3 条遥测（spindle_speed=8200, vibration=2.30, bearing_temp=58.6；第 3 条 vibration=4.2 触发超限）。要求：平台最新遥测可见 3 个点位。"),
        ("任务 2（20 分）物模型与属性规范",
         "① 为 CNC-B02 绑定 Device Profile「五轴加工中心」；② 按《物模型设计表》规范录入 6 个动态属性（单位/量程/阈值注明出处）；③ 静态属性 machine_type=VMX420、rated_current=22.0。要求：属性与遥测键一一对应。"),
        ("任务 3（25 分）告警规则配置",
         "① 配置告警规则：bearing_temp ≥ 75 持续 90s，级别 CRITICAL，类型 spindle_overheat；② 配置清除条件 <70 持续 5min（迟滞）；③ 现场演示触发：把任务 1 第 3 条数据调整为持续超限载荷，验证告警 Active。要求：防抖与迟滞参数截图留证。"),
        ("任务 4（25 分）可视化曲线",
         "① 在大屏新建曲线组件显示 CNC-B02 振动遥测；② 叠加 2.8mm/s 恒值线（阈值参考）；③ 组件命名规范（设备名_点位_单位）。要求：曲线实时刷新且阈值线可见。"),
        ("任务 5（10 分）工程规范与记录",
         "① 全程命令行/界面操作记录在《机试操作日志》（时间+动作+结果三列）；② 完成后按 6S 恢复工位；③ 提交录屏与日志。"),
    ],
})

# ================= 1. 期末机试 docx =================
doc = Document()
for s in doc.sections:
    s.top_margin = s.bottom_margin = Cm(2.0); s.left_margin = s.right_margin = Cm(2.2)
style = doc.styles["Normal"]; style.font.name = "Calibri"; style.font.size = Pt(10.5)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

for paper in PAPERS:
    h1(doc, paper["title"], 16)
    para(doc, EXAM_META, 10.5, True, "楷体", (0x92, 0x40, 0x0E))
    para(doc, EXAM_NOTICE, 10)
    h2(doc, "任务书（甲方：启明智造设备有限公司）")
    para(doc, paper["brief"])
    for t, c in paper["tasks"]:
        para(doc, t, 11, True, "黑体", (0x0F, 0x17, 0x2A))
        para(doc, c, 10.5)
        para(doc, "", 6)

h2(doc, "评分细则（百分制，A/B 卷通用）")
tbl = doc.add_table(rows=1, cols=4); tbl.style = "Table Grid"
hdr = ["评分项", "分值", "评分点", "扣分规则"]
for j, htxt in enumerate(hdr):
    c = tbl.rows[0].cells[j]; c.paragraphs[0].text = ""
    r = c.paragraphs[0].add_run(htxt); font(r, 10, True)
    tcPr = c._element.get_or_add_tcPr(); el = OxmlElement("w:shd"); el.set(qn("w:fill"), "DBEAFE"); tcPr.append(el)
rows = [
    ("功能达成", 60, "任务 1~4 各验收点", "每失败一项扣该项分值的 50%；核心链路（接入+告警）失败直接不及格"),
    ("工程规范", 25, "命名规范/属性出处/操作日志", "命名不规范每处扣 2；无出处阈值每处扣 3；无日志扣 10"),
    ("效率与时间", 15, "30min 完成加 5；25min 内加 8；超时每 2min 扣 2", "上限 15 分"),
    ("红线", 0, "数据造假/抄袭/误操作他组环境", "任一触发本科目记零分"),
]
for a, b, c_, d in rows:
    row = tbl.add_row()
    for j, v in enumerate([a, b, c_, d]):
        cell = row.cells[j]; cell.paragraphs[0].text = ""
        r = cell.paragraphs[0].add_run(str(v)); font(r, 9.5)
para(doc, "注释（分值映射说明）：任务 1~4 分值合计 90 分（20+20+25+25），评分细则表『功能达成 60 分』按比例折算计入：功能达成得分 = 任务 1~4 实得分 ÷ 90 × 60（四舍五入取整）；即卷面 90 分制映射到百分制中 60 分的功能达成项，另 40 分由工程规范 25 分 + 效率与时间 15 分构成。", 9, False, "楷体", (0x47, 0x55, 0x69))
h2(doc, "答辩评分细则（占课程总评 15%，细则见下表）")
tbl2 = doc.add_table(rows=1, cols=3); tbl2.style = "Table Grid"
hdr2 = ["维度", "分值", "评分要点"]
for j, htxt in enumerate(hdr2):
    c = tbl2.rows[0].cells[j]; c.paragraphs[0].text = ""
    r = c.paragraphs[0].add_run(htxt); font(r, 10, True)
    tcPr = c._element.get_or_add_tcPr(); el = OxmlElement("w:shd"); el.set(qn("w:fill"), "DCFCE7"); tcPr.append(el)
rows2 = [
    ("技术正确性", 40, "架构讲述无硬伤；数据结论与交付物一致；追问回答技术依据充分"),
    ("完成度", 25, "三流全通证据完整；演示现场可复现；交付物齐全"),
    ("表达与协作", 20, "8 分钟三段式结构清晰；分工讲述真实；PPT 数据页可溯源"),
    ("应变与诚实", 15, "未知问题诚实应对并给改进方向；现场排错表现"),
]
for a, b, c_ in rows2:
    row = tbl2.add_row()
    for j, v in enumerate([a, b, c_]):
        cell = row.cells[j]; cell.paragraphs[0].text = ""
        r = cell.paragraphs[0].add_run(str(v)); font(r, 9.5)
doc.save(os.path.join(OUTDIR, "期末机试试题与评分细则.docx"))
print("机试试题 docx 完成")

# ================= 2. 过程考核评分表 xlsx =================
wb = Workbook()
thin = Side(style="thin", color="94A3B8")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
hdr_fill = PatternFill("solid", fgColor="1D4ED8")
hdr_font = Font(name="PingFang SC", size=10, bold=True, color="FFFFFF")
body_font = Font(name="PingFang SC", size=10)

ws = wb.active; ws.title = "过程考核评分表"
ws["A1"] = "《工业互联网平台应用》过程考核评分表（占课程总评 50%）"
ws["A1"].font = Font(name="PingFang SC", size=13, bold=True)
ws.merge_cells("A1:W1")
ws["A2"] = "班级：______ 学期：______ 教师：______   说明：任务单 16 次，每次 100 分制登记；过程合计＝任务单均分×30%＋考勤规范(10分)＋随堂测评(10分)，满分 50 分折算占课程总评 50%；评分维度见本表「评分维度量表」"
ws["A2"].font = Font(name="PingFang SC", size=9, color="475569")
ws.merge_cells("A2:W2")

headers = ["学号", "姓名", "组号"] + [f"W{i:02d}任务单" for i in range(1, 17)] + ["任务单均分(30%)", "考勤规范(10%)", "随堂测评(10%)", "过程合计(50%)"]
row = 3
for j, h in enumerate(headers, start=1):
    c = ws.cell(row=row, column=j, value=h)
    c.font = hdr_font; c.fill = hdr_fill; c.border = border
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
for i in range(8):
    r = row + 1 + i
    ws.cell(row=r, column=1, value=f"2025{i+1:04d}")
    ws.cell(row=r, column=2, value=f"学生{i+1}")
    ws.cell(row=r, column=3, value=(i // 2) + 1)
    for j in range(4, 20):
        ws.cell(row=r, column=j, value=None)
    ws.cell(row=r, column=20, value=f"=ROUND(AVERAGE(D{r}:S{r}),1)")
    ws.cell(row=r, column=23, value=f"=ROUND(T{r}*0.3+U{r}+V{r},1)")
    for j in range(1, 24):
        c = ws.cell(row=r, column=j); c.border = border; c.font = body_font
        c.alignment = Alignment(horizontal="center")
widths = [10, 9, 6] + [9.5] * 16 + [13, 12, 12, 12]
for j, w in enumerate(widths, start=1):
    ws.column_dimensions[chr(64 + j)].width = w
ws.freeze_panes = "D4"
ws["A12"] = "填写说明：D~S 列填 0~100 分；U（考勤规范）与 V（随堂测评）按 10 分制填写；W 列公式自动计算，请勿手工覆盖。"
ws["A12"].font = Font(size=9, italic=True, color="666666")
dv1 = DataValidation(type="whole", operator="between", formula1="0", formula2="100")
dv1.add("D4:S11")
ws.add_data_validation(dv1)
dv2 = DataValidation(type="whole", operator="between", formula1="0", formula2="10")
dv2.add("U4:V11")
ws.add_data_validation(dv2)

ws2 = wb.create_sheet("评分维度量表")
data2 = [
    ["维度", "A 优", "B 良", "C 合格", "D 不合格"],
    ["功能达成", "全部验收项通过且一次联调成功", "验收项通过但需二次调试", "主体功能通过", "关键项失败"],
    ["工程规范", "命名/注释/日志完全规范", "个别不规范", "多处不规范但可运行", "无规范意识"],
    ["排错能力", "独立定位并记录排错过程", "提示下定位", "协助下解决", "全程依赖教师"],
    ["协作贡献", "角色履职且有技术输出", "履职完整", "基本参与", "搭车"],
]
for r_i, row_vals in enumerate(data2, start=1):
    for c_i, v in enumerate(row_vals, start=1):
        c = ws2.cell(row=r_i, column=c_i, value=v)
        c.border = border; c.alignment = Alignment(wrap_text=True, vertical="center")
        c.font = Font(name="PingFang SC", size=10, bold=(r_i == 1), color="FFFFFF" if r_i == 1 else "0F172A")
        if r_i == 1:
            c.fill = hdr_fill
for col, w in zip("ABCDE", [12, 30, 28, 26, 24]):
    ws2.column_dimensions[col].width = w

wb.save(os.path.join(OUTDIR, "过程考核评分表.xlsx"))
print("过程考核评分表 xlsx 完成")
