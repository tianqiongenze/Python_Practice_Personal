from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.section import WD_SECTION_START
from lessons_data import LESSONS

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "02.工业互联网应用专业《电气制图与CAD》课程标准.docx"
OUTPUT = ROOT / "00-课程设计方案/工业互联网应用专业《工业互联网平台应用》课程标准.docx"
src = Document(TEMPLATE)
doc = Document()
a = doc.sections[0]
b = src.sections[0]
a.page_width, a.page_height = b.page_width, b.page_height
a.top_margin, a.bottom_margin = b.top_margin, b.bottom_margin
a.left_margin, a.right_margin = b.left_margin, b.right_margin
a.header_distance, a.footer_distance = b.header_distance, b.footer_distance
a.different_first_page_header_footer = True
footer_p = a.footer.paragraphs[0]
footer_p.alignment = 1
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer_p._p.append(field)

styles = doc.styles
for name in ("Normal", "Title", "Heading 1", "Heading 2"):
    s = styles[name]
    s.font.name = "Arial"
    s.font.size = Pt(
        {"Normal": 16, "Title": 30, "Heading 1": 16, "Heading 2": 16}[name]
    )
    s.paragraph_format.line_spacing = src.paragraphs[44].paragraph_format.line_spacing
    if name == "Normal":
        s.paragraph_format.space_after = src.styles[
            "Normal"
        ].paragraph_format.space_after
    if name.startswith("Heading"):
        from docx.shared import RGBColor

        s.font.color.rgb = RGBColor(0, 0, 0)
    s.element.get_or_add_rPr().get_or_add_rFonts().set(
        qn("w:eastAsia"), "Noto Sans CJK SC"
    )
for name, size, indent in (("toc 1", 14, 0), ("toc 2", 12, 0.65)):
    s = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    s.base_style = styles["Normal"]
    s.font.name = "Arial"
    s.font.size = Pt(size)
    s.element.get_or_add_rPr().get_or_add_rFonts().set(
        qn("w:eastAsia"), "Noto Sans CJK SC"
    )
    s.paragraph_format.left_indent = Cm(indent)
    s.paragraph_format.space_after = Pt(0)


def para(text="", style=None):
    p = doc.add_paragraph(style=style)
    r = p.add_run(text)
    r.font.name = "Arial"
    r._element.get_or_add_rPr().get_or_add_rFonts().set(
        qn("w:eastAsia"), "Noto Sans CJK SC"
    )
    if style in ("Heading 1", "Heading 2"):
        bookmark_id = len(doc.paragraphs) + 100
        start = OxmlElement("w:bookmarkStart")
        start.set(qn("w:id"), str(bookmark_id))
        start.set(qn("w:name"), "h_" + str(bookmark_id))
        end = OxmlElement("w:bookmarkEnd")
        end.set(qn("w:id"), str(bookmark_id))
        p._p.insert(0, start)
        p._p.append(end)
    return p


def table(headers, rows, font_size=10):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, x in enumerate(headers):
        t.rows[0].cells[i].text = x
    for row in rows:
        c = t.add_row().cells
        for i, x in enumerate(row):
            c[i].text = str(x)
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = Pt(max(font_size + 3, 12))
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                for r in p.runs:
                    r.font.name = "Arial"
                    r.font.size = Pt(font_size)
                    r._element.get_or_add_rPr().get_or_add_rFonts().set(
                        qn("w:eastAsia"), "Noto Sans CJK SC"
                    )
    for cell in t.rows[0].cells:
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
    for row in t.rows:
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
    return t


with ZipFile(TEMPLATE) as z:
    logo = BytesIO(z.read("word/media/image1.png"))
p = doc.add_paragraph()
p.alignment = 1
p.space_after = Pt(125)
p.add_run().add_picture(logo, width=Cm(16.0))
p = para("《工业互联网平台应用》")
p.alignment = 1
p.runs[0].font.size = Pt(30)
p.paragraph_format.space_before = Pt(11)
p = para("课程标准")
p.alignment = 1
p.runs[0].font.size = Pt(30)
p.paragraph_format.space_before = Pt(11)
for line in (
    "部    门： 智能控制学院",
    "制    订： 工业互联网应用专业教学团队",
    "课程负责人： 待学院审定",
    "二级学院院长： 待学院审定",
    "制订时间： 2026 年 12 月",
):
    p = para(line)
    p.paragraph_format.space_before = Pt(11)
    p.runs[0].font.size = Pt(18)
p = para("重庆现代制造职业学院 编印")
p.space_before = Pt(70)
p.alignment = 1
p.runs[0].font.size = Pt(16)
doc.add_page_break()
para("\u200b")  # 模板封面与目录之间保留一页空白页
body_section = doc.add_section(WD_SECTION_START.NEW_PAGE)
template_body_section = src.sections[1]
body_section.page_width = template_body_section.page_width
body_section.page_height = template_body_section.page_height
body_section.top_margin = template_body_section.top_margin
body_section.bottom_margin = template_body_section.bottom_margin
body_section.left_margin = template_body_section.left_margin
body_section.right_margin = template_body_section.right_margin
body_section.header_distance = template_body_section.header_distance
body_section.footer_distance = template_body_section.footer_distance
body_section.different_first_page_header_footer = True
for footer in (body_section.first_page_footer, body_section.footer):
    footer.is_linked_to_previous = False
    footer.paragraphs[0].alignment = 1
    page_field = OxmlElement("w:fldSimple")
    page_field.set(qn("w:instr"), "PAGE")
    footer.paragraphs[0]._p.append(page_field)
toc_title = para("目 录")
toc_title.alignment = 1
toc_title.runs[0].font.size = Pt(16)
toc_pages = {
    "一、课程概述": 5,
    "（一）课程基本信息": 5,
    "（二）课程性质与定位": 6,
    "（三）课程基本教学理念": 6,
    "（四）对接岗课赛证创": 6,
    "二、教学目标": 7,
    "（一）知识目标": 7,
    "（二）能力目标": 7,
    "（三）素质目标": 7,
    "（四）研究与创新": 7,
    "（五）可持续发展": 7,
    "三、教学内容": 8,
    "（一）教学方式": 8,
    "（二）教学任务与工作内容": 8,
    "四、课程实施保障条件": 12,
    "（一）实训（实习）条件": 12,
    "（二）教学团队": 12,
    "（三）学习资源": 12,
    "五、学习评价": 12,
    "（一）课程评价": 12,
    "（二）通过标准": 13,
    "（三）质量保障与持续改进": 13,
}
for heading in (
    "一、课程概述",
    "（一）课程基本信息",
    "（二）课程性质与定位",
    "（三）课程基本教学理念",
    "（四）对接岗课赛证创",
    "二、教学目标",
    "（一）知识目标",
    "（二）能力目标",
    "（三）素质目标",
    "（四）研究与创新",
    "（五）可持续发展",
    "三、教学内容",
    "（一）教学方式",
    "（二）教学任务与工作内容",
    "四、课程实施保障条件",
    "（一）实训（实习）条件",
    "（二）教学团队",
    "（三）学习资源",
    "五、学习评价",
    "（一）课程评价",
    "（二）通过标准",
    "（三）质量保障与持续改进",
):
    p = doc.add_paragraph(style="toc 1" if heading[0] in "一二三四五" else "toc 2")
    p.paragraph_format.tab_stops.add_tab_stop(
        Cm(15), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    p.add_run(heading + "\t- " + str(toc_pages[heading]) + " -")
doc.add_page_break()
para("一、课程概述", "Heading 1")
para(
    "编制依据：工业互联网应用专业人才培养方案；教育部《工业互联网应用专业教学标准（高等职业教育专科）》（2025年修订）；本课程项目制教学方案。"
)
para("（一）课程基本信息", "Heading 2")
info_table = table(
    ["课程代码", "", "B46031017", "开课学院", "智能控制学院"],
    [
        ("课程名称", "", "工业互联网平台应用", "", ""),
        ("面向的职业及岗位", "", "平台实施与运维、设备接入、工业数据应用", "", ""),
        ("学分", "", "5", "总学时", "80"),
        ("理论学时", "", "40", "实习（训）学时", "40"),
        ("本课程与其它课程的关系", "", "", "", ""),
        ("序号", "前续课程", "衔接的知识点、技能点、工具", "", ""),
        ("1", "程序设计基础", "Python与数据处理基础", "", ""),
        (
            "2",
            "工业数据采集技术、网络与通信技术基础",
            "MQTT、Modbus及现场网络基础",
            "",
            "",
        ),
        ("序号", "后续课程", "衔接的知识点、技能点、工具", "", ""),
        ("1", "工业边缘计算应用技术", "网关、边缘设备接入与服务治理", "", ""),
        ("2", "工业控制系统安全、毕业设计", "反控安全、系统集成与工程交付", "", ""),
    ],
    font_size=12,
)
for i in range(5):
    info_table.rows[i].cells[0].merge(info_table.rows[i].cells[1])
for i in (1, 2):
    info_table.rows[i].cells[2].merge(info_table.rows[i].cells[4])
info_table.rows[5].cells[0].merge(info_table.rows[5].cells[4])
for i in range(6, len(info_table.rows)):
    info_table.rows[i].cells[2].merge(info_table.rows[i].cells[4])
para(
    "教材：王翠凤、刘浪、朱晓红主编《工业互联网平台应用》，高等教育出版社，2024-08，ISBN 978-7-04-061951-5；杜雪飞《工业互联网预测性维护》作延伸参考。课程按贯穿项目实施，不按教材目录逐章讲授。"
)
para("（二）课程性质与定位", "Heading 2")
para(
    "以“启明智造·数控机加车间预测性维护”为贯穿项目，完成平台部署、设备接入、物模型、规则链、时序分析、健康评估、可视化与工单闭环。教学环境采用 ThingsBoard 与 TDengine 的固定版本，模拟设备数据用于教学验证；真实设备接入须经现场安全审批。"
)
para("（三）课程基本教学理念", "Heading 2")
para(
    "按资讯、计划、决策、实施、检查、评估六步组织每周任务；学校元负责知识与过程指导，企业元依据可运行成果、数据可信性和安全记录参与验收。每周5学时按25/25/20/90/25/15分钟安排，合计200分钟；理论与实践按全课程40/40学时核算。"
)
para("（四）对接岗课赛证创", "Heading 2")
table(
    ["维度", "对应内容", "可核验成果"],
    [
        ("岗", "平台实施与运维、设备数据应用", "部署记录与运维日志"),
        ("课", "16周贯穿任务", "任务单与版本化工程"),
        ("赛", "工业互联网应用类赛项任务形态", "联调、排错与答辩记录"),
        ("证", "工业互联网实施与运维、预测性维护相关证书能力", "能力点映射与实操证据"),
        ("创", "设备健康服务原型", "价值说明与演示"),
    ],
)
para("二、教学目标", "Heading 1")
for title, body in [
    (
        "（一）知识目标",
        "理解边缘、网络、平台、应用部署层次与 IaaS/PaaS/SaaS 服务层次；掌握 MQTT/Modbus、物模型、规则链、时序数据、健康评分与异常检测的适用边界。",
    ),
    (
        "（二）能力目标",
        "能在隔离实训环境部署平台并接入模拟机床；完成遥测、告警、看板与工单的端到端联调；能解释清洗规则、阈值、健康分与异常结果，并提交复现证据。",
    ),
    (
        "（三）素质目标",
        "形成工业数据可信、最小权限、变更留痕、现场安全与团队交付意识。",
    ),
    (
        "（四）研究与创新",
        "能比较不同平台及教材案例的部署、协议和数据模型，提出有证据的改进方案。",
    ),
    (
        "（五）可持续发展",
        "具备版本迁移、接口替换、运行监测和故障复盘能力；能区分教学拓扑与生产多节点架构。",
    ),
]:
    para(title, "Heading 2")
    para(body)
para("三、教学内容", "Heading 1")
para("（一）教学方式", "Heading 2")
para(
    "项目制与理实一体教学；16周各5学时，课堂采用六步法，Notebook用于数据/接口验证，工程项目用于验收。教师依据周任务单记录过程与安全证据。"
)
para("（二）教学任务与工作内容", "Heading 2")
weeks = [
    ("平台认知与架构解析", "平台比较与架构图"),
    ("平台私有化部署实务", "部署预检与服务验收"),
    ("MQTT设备模拟上云联调", "遥测与身份认证"),
    ("工业网关与协议转换接入", "Modbus点位与映射"),
    ("物模型属性建模", "属性与数据校验"),
    ("物模型事件服务与云端反控", "反控安全校验"),
    ("规则引擎与告警链编排", "告警逻辑与防抖"),
    ("工业时序数据库应用", "时序查询与聚合"),
    ("数据清洗与统计聚合", "量程过滤与降采样"),
    ("设备健康度评估", "评分模型与解释"),
    ("孤立森林异常检测", "固定种子与指标"),
    ("低代码监控大屏开发", "指标与展示"),
    ("告警工单闭环App", "工单状态机"),
    ("综合集成阶段一底座构建", "接口一致性"),
    ("综合集成阶段二应用交付", "负载自检与KPI"),
    ("工程验收答辩与期末机试", "交付与安全答辩"),
]
hour_split = [(2, 3)] * 13 + [(5, 0), (5, 0), (4, 1)]
task_rows = []
for i, (a, b) in enumerate(weeks, 1):
    lesson = LESSONS[i - 1]
    goals = lesson["goals"]
    task_rows.append(
        (
            "平台实施、设备接入与工业数据应用",
            f"W{i:02} {a}",
            "资讯→计划→决策→实施→检查→评估",
            goals[0] if goals else a,
            goals[1] if len(goals) > 1 else b,
            "安全、协作、留痕与数据诚信",
            "MQTT/Modbus及岗位安全规范" if i <= 7 else "数据质量、接口与交付规范",
            "ThingsBoard、Python" if i <= 7 else "TDengine、Python、Notebook",
            "隔离实训计算机、模拟设备",
            f"{b}；理论{hour_split[i - 1][0]}、实训{hour_split[i - 1][1]}学时；以任务单验收",
        )
    )
task_table = table(
    [
        "对接岗位",
        "典型任务",
        "任务流程（或环节）",
        "学习目标",
        "学习目标",
        "学习目标",
        "学习目标",
        "学习目标",
        "学习目标",
        "教学设计",
    ],
    [
        (
            "",
            "",
            "",
            "知识目标",
            "能力目标",
            "素质目标",
            "标准与规范",
            "软件工具",
            "硬件设备",
            "",
        )
    ]
    + task_rows,
    font_size=9,
)
for row in task_table.rows[:2]:
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
para(
    "学时归集：16周共80学时，其中理论40学时、实训40学时。常规周按2学时理论、3学时实操；W14、W15各按5学时理论归集，W16按4学时理论、1学时实训归集。"
)
para(
    "说明：常规周按2学时理论、3学时实操排课。W14—W15各有3学时集成阶段理论讲授在理实一体时段内归集；W16答辩宣讲另归集2学时理论。表中“理论/实训归集”用于总量核算，不改变每周5学时现场安排；与课程设计方案第6章同口径。"
)
para("各周细化目标、操作步骤、验收证据与参数见《16周六步法任务单》和版本化工程；本标准以教学任务表规定岗位任务与学时，不重复全文。")
para("四、课程实施保障条件", "Heading 1")
for title, body in [
    (
        "（一）实训（实习）条件",
        "具备可隔离的计算机实训室、容器运行环境、平台与时序库镜像、教学数据及备份；使用模拟设备完成反控练习，严禁将教学令牌接入真实生产设备。",
    ),
    (
        "（二）教学团队",
        "教师应同时具备工业协议、平台部署、数据分析与职业教育项目教学能力；企业导师参与任务评审和安全验收。",
    ),
    (
        "（三）学习资源",
        "使用16周PPT、六步法任务单、学生/教师Notebook、每周Python代码、工程化项目和机试题；王翠凤等《工业互联网平台应用》为主教材，杜雪飞等《工业互联网预测性维护》作延伸参考，工业大数据分析教材作拓展。",
    ),
]:
    para(title, "Heading 2")
    para(body)
para("五、学习评价", "Heading 1")
para("（一）课程评价", "Heading 2")
table(
    ["评价方式", "评价内容", "权重", "证据"],
    [
        ("过程评价", "考勤规范", "10%", "课堂记录"),
        ("过程评价", "随堂测评", "10%", "测评记录"),
        ("过程评价", "16周任务单与企业元验收", "30%", "任务单、运行证据与师傅签认"),
        ("终结评价", "期末机试", "35%", "A/B卷及评分细则"),
        ("终结评价", "答辩", "15%", "答辩评分细则"),
        ("合计", "", "100%", ""),
    ],
)
para("（二）通过标准", "Heading 2")
para(
    "课程总评达到60分且完成期末机试、安全记录与关键任务交付。反控越权、擅接真实生产设备、泄露凭据、伪造运行证据或绕过安全联锁等行为按校规处理；相关任务判零并启动复核。具体扣分与申诉依学校制度执行。"
)
para("（三）质量保障与持续改进", "Heading 2")
para(
    "每学期核对平台版本、镜像来源、教材版次和评分闭合；抽样复跑W03、W06、W11、W13、W16，记录学生难点与企业反馈，按变更记录修订。"
)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUTPUT)
print(OUTPUT)
