# -*- coding: utf-8 -*-
"""重做其余表格页（P31、P36、P46、P49、P53、P57），固定列宽栅格。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_table_pages import cell, header, page, NAVY, BORDER  # noqa


def row_custom(cells, widths, *, bg, sizes, aligns, bolds, colors, pad="8px 10px"):
    parts = []
    for j, (c, w) in enumerate(zip(cells, widths)):
        parts.append(cell(c, w, bold=bolds[j], color=colors[j], size=sizes[j],
                          bg=bg, align=aligns[j], pad=pad))
    return ("<Box style={{ flexDirection: 'row', borderBottom: '1px solid %s' }}>%s</Box>"
            % (BORDER, "".join(parts)))


# ---------- P31 区域 × 品类 矩阵 ----------
def build_31():
    widths = [150, 180, 180, 180, 180, 180, 118]
    head = ["区域 \\ 品类", "货架/立体库", "输送/分拣", "系统集成", "搬运/机器人", "配套件", "合计"]
    data = [
        ["江苏", "4", "2", "3", "0", "1", "10"],
        ["浙江", "0", "2", "0", "6", "2", "10"],
        ["广东", "2", "2", "3", "1", "0", "8"],
        ["福建", "1", "0", "2", "1", "0", "4"],
        ["西南", "3", "0", "1", "1", "1", "6"],
        ["合计", "10", "6", "9", "9", "4", "38"],
    ]
    best = {0: 1, 1: 4, 2: 3, 3: 3, 4: 1}
    parts = [header(head, widths, size=14)]
    for i, r in enumerate(data):
        is_total = (i == len(data) - 1)
        bg = "#0B2E4A" if is_total else ("#F7F9FB" if i % 2 == 1 else "#FFFFFF")
        cells = []
        for j, v in enumerate(r):
            if is_total:
                cells.append(cell(v, widths[j], bold=True, color="#FFFFFF", size=15, bg=bg, align="center"))
            elif j == 0 or j == 6:
                cells.append(cell(v, widths[j], bold=True, color=NAVY, size=15, bg=bg, align="center"))
            elif best.get(i) == j:
                cells.append(cell(v, widths[j], bold=True, color=NAVY, size=20, bg="#DCEBF7", align="center"))
            else:
                cells.append(cell(v, widths[j], bold=False, color="#44546A", size=15, bg=bg, align="center"))
        parts.append("<Box style={{ flexDirection: 'row', borderBottom: '1px solid %s' }}>%s</Box>" % (BORDER, "".join(cells)))
    body = "\n        ".join(parts)
    body += ("\n        <Box style={{ flexDirection: 'row', gap: 14, marginTop: 18 }}>"
             "<Box style={{ flex: 1, padding: '12px 16px', background: '#F5F7F9', borderLeft: '3px solid #061F32' }}>"
             "<Text style={{ fontSize: 16, fontWeight: 'bold', color: '#061F32' }}>江苏：货架 + 集成</Text>"
             "<Text style={{ fontSize: 14, color: '#333333', lineHeight: 1.5, marginTop: 4 }}>4 家货架、3 家集成，适合承接立体库总包类实习。</Text></Box>"
             "<Box style={{ flex: 1, padding: '12px 16px', background: '#F5F7F9', borderLeft: '3px solid #0B2E4A' }}>"
             "<Text style={{ fontSize: 16, fontWeight: 'bold', color: '#061F32' }}>浙江：搬运 + 机器人</Text>"
             "<Text style={{ fontSize: 14, color: '#333333', lineHeight: 1.5, marginTop: 4 }}>6 家搬运与机器人企业，调试类岗位密度最高。</Text></Box>"
             "<Box style={{ flex: 1, padding: '12px 16px', background: '#FBEDE6', borderLeft: '3px solid #F47B39' }}>"
             "<Text style={{ fontSize: 16, fontWeight: 'bold', color: '#061F32' }}>西南：立体库强、输送分拣空白</Text>"
             "<Text style={{ fontSize: 14, color: '#333333', lineHeight: 1.5, marginTop: 4 }}>本地实习以立体库安装为主，输送分拣需跨区域安排。</Text></Box>"
             "</Box>")
    write(31, page_html(31, "PORTFOLIO MATRIX", "38 家画像：区域各有偏科，江浙最均衡",
                        body, "05 / 企业名录",
                        "依据本册 P22–P25 企业名录逐家归类统计；浅蓝底为该区域最强品类。N=38。"))


def page_html(num, tag, title, body, chapter, source):
    return (
        '<Slide style={{ padding: \'40px 56px 28px 56px\', background: \'#FFFFFF\', fontFamily: \'"Microsoft YaHei", Arial, sans-serif\' }}>\n'
        '    <Box style={{ flexDirection: \'row\', justifyContent: \'space-between\', alignItems: \'flex-start\', height: 30 }}>\n'
        '        <Text style={{ fontSize: 13, color: \'#808080\', letterSpacing: 1 }}>%s</Text>\n'
        '        <Text style={{ fontSize: 13, color: \'#808080\' }}>%s</Text>\n'
        '    </Box>\n'
        '    <Box style={{ flexDirection: \'column\', gap: 10 }}>\n'
        '        <Text style={{ fontSize: 34, fontWeight: \'bold\', color: \'#061F32\' }}>%s</Text>\n'
        '        <Box style={{ height: 1, background: \'#061F32\' }} />\n'
        '    </Box>\n'
        '    <Box style={{ marginTop: 14, flexDirection: \'column\' }}>\n'
        '        %s\n'
        '    </Box>\n'
        '    <Box style={{ flex: 1 }} />\n'
        '    <Box style={{ flexDirection: \'row\', justifyContent: \'space-between\', alignItems: \'flex-end\', height: 22 }}>\n'
        '        <Text style={{ fontSize: 13, color: \'#808080\' }}>Source: %s</Text>\n'
        '        <Text style={{ fontSize: 13, color: \'#808080\' }}>%02d / 58</Text>\n'
        '    </Box>\n'
        '</Slide>\n'
    ) % (tag, chapter, title, body, source, num)


def write(num, jsx):
    p = os.path.join(r"D:/Python编程实战/教学实施资料/物流设施厂商调研汇报/slides", "%02d.slide" % num)
    with open(p, "w", encoding="utf-8") as f:
        f.write(jsx)
    print("已生成", num)


# ---------- P36 交付模式 ----------
def build_36():
    widths = [150, 336, 342, 340]
    head = ["维度", "单品销售", "系统集成（EPC）", "运营与维保服务"]
    data = [
        ["交付内容", "单机设备、备件", "方案 + 设备 + 安装 + 联调", "驻场运维、备件、改造"],
        ["典型周期", "1 周–1 个月", "3–12 个月", "1–5 年（合同期）"],
        ["核心能力", "产品性能、交期、价格", "项目管理、接口打通、现场协调", "响应速度、故障诊断、客户关系"],
        ["用人结构", "生产、质检、销售", "实施、调试、设计（人数最多）", "运维、备件、技术支持"],
        ["代表企业", "诺力 · 中力 · 双箭 · 鹏远", "昆船智能 · 今天国际 · 中鼎集成", "各集成商售后部门、区域服务商"],
        ["高职切入点", "装配、质检、售后", "安装调试、现场实施（首选）", "驻场运维、远程诊断"],
    ]
    parts = [header(head, widths, size=15, pad="12px 12px")]
    for i, r in enumerate(data):
        bg = "#F7F9FB" if i % 2 == 1 else "#FFFFFF"
        bolds = [True, False, i == 5, False]
        colors = [NAVY, "#333333", NAVY if i == 5 else "#333333", "#333333"]
        parts.append(row_custom(r, widths, bg=bg, sizes=[15] * 4, aligns=["left"] * 4,
                                bolds=bolds, colors=colors, pad="12px 12px"))
    body = "\n        ".join(parts)
    write(36, page_html(36, "DELIVERY MODELS", "三种交付模式，对应三种能力要求",
                        body, "06 / 产品与技术图谱",
                        "依据样本企业业务模式归纳；周期与人数为行业通行区间，非企业披露数据。"))


# ---------- P46 技能矩阵 ----------
def build_46():
    widths = [200, 116, 116, 122, 122, 116, 122, 116, 138]
    head = ["岗位 \\ 能力", "识图", "PLC", "机械装配", "电气接线", "故障诊断", "方案/CAD", "沟通协调", "安全规范"]
    data = [
        ["装配 / 质检", "●", "○", "●", "●", "○", "○", "○", "●"],
        ["安装调试", "●", "●", "●", "●", "●", "○", "●", "●"],
        ["项目实施", "●", "○", "○", "○", "●", "●", "●", "●"],
        ["售后运维", "●", "●", "●", "●", "●", "○", "●", "●"],
        ["机械设计", "●", "○", "●", "○", "○", "●", "○", "○"],
        ["售前规划", "●", "○", "○", "○", "○", "●", "●", "○"],
    ]
    parts = [header(head, widths, size=14, pad="12px 6px")]
    for i, r in enumerate(data):
        bg = "#F7F9FB" if i % 2 == 1 else "#FFFFFF"
        bolds = [True] + [v == "●" for v in r[1:]]
        colors = [NAVY] + [NAVY if v == "●" else "#B0BEC5" for v in r[1:]]
        sizes = [15] + [20] * 8
        parts.append(row_custom(r, widths, bg=bg, sizes=sizes, aligns=["center"] * 9,
                                bolds=bolds, colors=colors, pad="12px 6px"))
    body = "\n        ".join(parts)
    body += ("\n        <Box style={{ flexDirection: 'row', gap: 24, marginTop: 12 }}>"
             "<Text style={{ fontSize: 14, color: '#808080' }}>● 必须掌握　　○ 了解即可</Text>"
             "<Text style={{ fontSize: 15, color: '#333333', flex: 1 }}>共性底座是识图与安全规范——六个岗位全部要求；这两项不牢，任何岗位都上不了手。</Text>"
             "</Box>")
    write(46, page_html(46, "SKILL MATRIX", "技能矩阵：六岗 × 八项能力，看清共性底座",
                        body, "07 / 岗位与技能要求",
                        "依据本册六个岗位的职责与技能要求逐项比对；●/○ 为定性判断，非测评结果。"))


# ---------- P49 高职适配 ----------
def build_49():
    widths = [210, 150, 250, 260, 290]
    head = ["岗位", "首岗月薪", "3 年目标", "5 年目标", "关键证书"]
    data = [
        ["安装调试工程师", "0.6–0.9 万", "调试主管 1.0–1.2 万", "项目技术负责人 1.3–1.6 万", "电工证 + 厂商认证"],
        ["售后运维工程师", "0.6–1.0 万", "区域服务主管 1.0–1.2 万", "服务经理 1.3–1.6 万", "电工证 + 登高证"],
        ["项目实施工程师", "0.6–1.2 万", "项目经理 1.2–1.5 万", "区域交付经理 1.5–2.0 万", "安全员证（建造师加分）"],
        ["装配 / 质检员", "0.5–0.8 万", "班组长 0.8–1.0 万", "生产主管 1.0–1.3 万", "电工证 / 钳工证"],
        ["备件与技术支持", "0.6–0.9 万", "技术支持主管 0.9–1.1 万", "服务产品经理 1.2–1.4 万", "厂商认证"],
        ["销售工程师", "0.5 万 + 提成", "大客户经理 1.0–1.5 万", "区域销售负责人 1.5 万+", "—"],
    ]
    parts = [header(head, widths, size=15, pad="12px 12px")]
    for i, r in enumerate(data):
        bg = "#F7F9FB" if i % 2 == 1 else "#FFFFFF"
        parts.append(row_custom(r, widths, bg=bg, sizes=[15] * 5,
                                aligns=["left", "center", "left", "left", "left"],
                                bolds=[True, False, False, False, False],
                                colors=[NAVY, "#333333", "#333333", "#333333", "#44546A"],
                                pad="12px 12px"))
    body = "\n        ".join(parts)
    body += ("\n        <Box style={{ flexDirection: 'row', gap: 14, marginTop: 14 }}>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#EAF3FB' }}><Text style={{ fontSize: 15, fontWeight: 'bold', color: '#061F32' }}>首选三个</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>安装调试、售后运维、装配质检——门槛低、需求大、路径清晰。</Text></Box>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#F5F7F9' }}><Text style={{ fontSize: 15, fontWeight: 'bold', color: '#061F32' }}>谨慎两个</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>机械设计、售前规划——本科门槛或需 3 年以上经验，不宜作首岗。</Text></Box>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#F5F7F9' }}><Text style={{ fontSize: 15, fontWeight: 'bold', color: '#061F32' }}>补一个通道</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>销售工程师适合沟通强、愿跑动的学生，收入弹性最大但不稳定。</Text></Box>"
             "</Box>")
    write(49, page_html(49, "FIT FOR VOCATIONAL", "高职最优切入点：实施、运维、装配质检",
                        body, "07 / 岗位与技能要求",
                        "招聘平台公开薪资与职级信息归纳；晋升路径依据企业岗位序列通行设置；不含补贴与奖金。"))


# ---------- P53 课程重构 ----------
def build_53():
    widths = [290, 130, 420, 70, 258]
    head = ["重构课程", "对应岗位", "核心内容", "学时", "实训载体"]
    data = [
        ["物流设施识图与装配", "装配 / 质检", "机械图与电气图识读、装配工艺、量具使用", "64", "货架与输送段实物"],
        ["物流设备电气控制与调试", "安装调试", "PLC 编程、变频器、传感器、整线联调", "64", "电气调试工位 ×6"],
        ["智能仓储系统运维", "售后运维", "立体库结构、WCS/WMS 操作、故障诊断", "48", "立体库缩比模型"],
        ["物流工程项目实施", "项目实施", "进度计划、现场协调、验收与文档", "48", "模拟项目现场"],
        ["物流系统规划（保留改造）", "售前基础", "布局设计、设备选型、节拍测算", "48", "CAD 布局实训"],
    ]
    parts = [header(head, widths, size=15, pad="12px 12px")]
    for i, r in enumerate(data):
        bg = "#F7F9FB" if i % 2 == 1 else "#FFFFFF"
        parts.append(row_custom(r, widths, bg=bg, sizes=[15, 14, 14, 16, 14],
                                aligns=["left", "center", "left", "center", "left"],
                                bolds=[True, False, False, True, False],
                                colors=[NAVY, "#44546A", "#333333", NAVY, "#44546A"],
                                pad="12px 12px"))
    body = "\n        ".join(parts)
    body += ("\n        <Box style={{ flexDirection: 'row', gap: 14, marginTop: 14 }}>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#F5F7F9', borderTop: '3px solid #99BDED' }}><Text style={{ fontSize: 16, fontWeight: 'bold', color: '#061F32' }}>减法</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>压缩纯理论课时，把仓储管理、运输组织整合为一门 32 学时基础课。</Text></Box>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#F5F7F9', borderTop: '3px solid #061F32' }}><Text style={{ fontSize: 16, fontWeight: 'bold', color: '#061F32' }}>加法</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>新增两门调试与运维课，全部在实训室上，理论随做随讲。</Text></Box>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#EAF3FB', borderTop: '3px solid #08A6F6' }}><Text style={{ fontSize: 16, fontWeight: 'bold', color: '#061F32' }}>改法</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>考核从笔试改为任务交付：按图装、按标准调、按流程排故。</Text></Box>"
             "</Box>")
    body += ("\n        <Text style={{ fontSize: 14, color: '#44546A', marginTop: 10 }}>总学时：核心课由 4 门 192 学时调整为 5 门 272 学时，增加的 80 学时全部来自实训，需同步核减其他课程。</Text>")
    write(53, page_html(53, "CURRICULUM", "课程重构：四门核心课对应四类岗位",
                        body, "08 / 结论与行动计划",
                        "课程映射依据本册 P40–P45 六个岗位职责与技能要求设计；学时为建议值。"))


# ---------- P57 风险 ----------
def build_57():
    widths = [130, 470, 550]
    head = ["风险", "表现", "对策"]
    data = [
        ["产业波动", "快递电商或新能源投资放缓，短期岗位收缩", "合作企业覆盖快递、制造、医药、烟草四类行业，避免单一行业依赖"],
        ["企业意愿低", "中小厂担心影响生产、不愿接收实习生", "先以样机共建、设备捐赠切入，再谈实习；实习期错开交付高峰"],
        ["师资不足", "教师缺现场经验，讲不透调试与排故", "2 名教师下企业 6 个月；聘 3 名企业工程师兼课；引进 1 名现场工程师"],
        ["投入较大", "整线实训一次性投入高，预算难获批", "分两期建设，一期只做电气工位与排故台；二期整线争取企业共建"],
    ]
    parts = [header(head, widths, size=15, pad="14px 14px")]
    for i, r in enumerate(data):
        bg = "#F7F9FB" if i % 2 == 1 else "#FFFFFF"
        parts.append(row_custom(r, widths, bg=bg, sizes=[16, 14, 14],
                                aligns=["left", "left", "left"],
                                bolds=[True, False, False],
                                colors=["#5A0E13", "#333333", "#177B57"],
                                pad="14px 14px"))
    body = "\n        ".join(parts)
    body += ("\n        <Box style={{ flexDirection: 'row', gap: 14, marginTop: 16 }}>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#F5F7F9', borderLeft: '3px solid #177B57' }}><Text style={{ fontSize: 15, fontWeight: 'bold', color: '#061F32' }}>组织保障</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>成立专业建设工作组，每月一次推进会。</Text></Box>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#F5F7F9', borderLeft: '3px solid #177B57' }}><Text style={{ fontSize: 15, fontWeight: 'bold', color: '#061F32' }}>制度保障</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>教师下企业、企业兼课纳入绩效与职称认定。</Text></Box>"
             "<Box style={{ flex: 1, padding: '10px 14px', background: '#F5F7F9', borderLeft: '3px solid #177B57' }}><Text style={{ fontSize: 15, fontWeight: 'bold', color: '#061F32' }}>质量保障</Text><Text style={{ fontSize: 14, color: '#333333', marginTop: 3 }}>每学期用企业满意度、对口就业率、证书通过率复盘。</Text></Box>"
             "</Box>")
    body += ("\n        <Text style={{ fontSize: 14, color: '#44546A', marginTop: 10 }}>最大风险不是投入，而是课改了、实训没跟上——学生仍在教室里学设备，企业来一看还是不会动手。</Text>")
    write(57, page_html(57, "RISKS", "风险与保障：四类风险、四条对策",
                        body, "08 / 结论与行动计划",
                        "基于本次调研发现与同类专业建设经验归纳；对策为建议方案。"))


if __name__ == "__main__":
    build_31()
    build_36()
    build_46()
    build_49()
    build_53()
    build_57()
