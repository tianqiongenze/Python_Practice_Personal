# -*- coding: utf-8 -*-
"""用固定列宽栅格重做表格页（P22-P25、P31、P36、P46、P49、P53、P57）。"""
import os

BASE = r"D:/Python编程实战/教学实施资料/物流设施厂商调研汇报"
SL = os.path.join(BASE, "slides")
NAVY = "#061F32"
BORDER = "#E7E6E6"


def esc(s):
    return s.replace('"', "'")


def cell(text, w, *, bold=False, color="#333333", size=14, bg=None, align="left", pad="8px 10px", lines=1):
    style = "width: %d, padding: '%s', flexDirection: 'column', justifyContent: 'center'" % (w, pad)
    if bg:
        style += ", background: '%s'" % bg
    tstyle = "fontSize: %d, color: '%s', textAlign: '%s', lineHeight: 1.35" % (size, color, align)
    if bold:
        tstyle += ", fontWeight: 'bold'"
    return ("<Box style={{ %s }}><Text style={{ %s }}>%s</Text></Box>"
            % (style, tstyle, esc(text)))


def header(cells, widths, size=14, pad="10px 10px"):
    inner = "".join(cell(c, w, bold=True, color="#FFFFFF", size=size, bg=NAVY, pad=pad)
                    for c, w in zip(cells, widths))
    return ("<Box style={{ flexDirection: 'row', background: '%s' }}>%s</Box>" % (NAVY, inner))


def row(cells, widths, i, *, sizes=None, aligns=None, pad="8px 10px", bolds=None, colors=None):
    bg = "#F7F9FB" if i % 2 == 1 else "#FFFFFF"
    parts = []
    for j, (c, w) in enumerate(zip(cells, widths)):
        parts.append(cell(
            c, w,
            bold=(bolds[j] if bolds else (j == 0)),
            color=(colors[j] if colors else "#333333"),
            size=(sizes[j] if sizes else 14),
            bg=bg,
            align=(aligns[j] if aligns else ("left" if j in (1, 4, 5) else "center")),
            pad=pad,
        ))
    return ("<Box style={{ flexDirection: 'row', borderBottom: '1px solid %s' }}>%s</Box>"
            % (BORDER, "".join(parts)))


def page(num, tag, title, widths, head, rows, *, source, total="58", sizes=None,
         aligns=None, bolds=None, colors=None, table_h=380, note=None):
    body = [header(head, widths)]
    for i, r in enumerate(rows):
        body.append(row(r, widths, i, sizes=sizes, aligns=aligns, bolds=bolds, colors=colors))
    note_html = ""
    if note:
        note_html = ("<Text style={{ fontSize: 13, color: '#808080', marginTop: 10 }}>%s</Text>" % esc(note))
    jsx = (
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
        '        %s\n'
        '    </Box>\n'
        '    <Box style={{ flex: 1 }} />\n'
        '    <Box style={{ flexDirection: \'row\', justifyContent: \'space-between\', alignItems: \'flex-end\', height: 22 }}>\n'
        '        <Text style={{ fontSize: 13, color: \'#808080\' }}>Source: %s</Text>\n'
        '        <Text style={{ fontSize: 13, color: \'#808080\' }}>%s / %s</Text>\n'
        '    </Box>\n'
        '</Slide>\n'
    ) % (tag, "05 / 企业名录" if num in (22, 23, 24, 25, 31) else "", esc(title),
         "\n        ".join(body), note_html, esc(source), num, total)
    with open(os.path.join(SL, "%02d.slide" % num), "w", encoding="utf-8") as f:
        f.write(jsx)
    print("已生成", num)


W6 = [56, 340, 112, 62, 302, 296]

COMPANIES = {
    22: ("JIANGSU · 10", "江苏 10 家：分拣、货架、集成三线并进",
         [["1", "中科微至科技股份有限公司", "无锡·锡山", "2016", "智能分拣系统、电动辊筒、工业相机", "科创板上市；2025 营收 25.38 亿元"],
          ["2", "南京音飞储存设备（集团）股份有限公司", "南京", "1997", "高精密货架、立体库、穿梭车", "上市公司；国际知名品牌"],
          ["3", "江苏六维智能物流装备股份有限公司", "南京", "2002", "仓储货架、智能仓储装备、系统集成", "注册资本 7127 万元"],
          ["4", "江苏华章物流科技股份有限公司", "南京·江宁", "2008", "智能仓储系统、物流自动化", "专精特新；注册资本 5080 万元"],
          ["5", "无锡中鼎集成技术有限公司", "无锡", "—", "自动化立体库系统集成", "行业头部集成商"],
          ["6", "昆山同日工业自动化有限公司", "苏州·昆山", "—", "物流输送与自动化产线", "长三角交付能力强"],
          ["7", "南京华瑞德物流装备有限公司", "南京", "—", "货架、立体库", "区域制造型"],
          ["8", "江苏高科物流科技股份有限公司", "南京", "—", "物流自动化系统集成", "区域集成型"],
          ["9", "苏州百朗货架制造有限公司", "苏州", "—", "重型货架、穿梭式货架", "货架制造"],
          ["10", "泰州润杰物流安全装备科技有限公司", "泰州·高港", "—", "物流安全装备", "在招专科岗位"]],
         "企查查 / 爱企查工商信息、企业官网、上市公司年报；\"—\"表示公开渠道未查到明确成立年份。"),
    23: ("ZHEJIANG · 10", "浙江 10 家：整机、机器人、输送带齐备",
         [["1", "诺力智能装备股份有限公司", "湖州·长兴", "2000", "智能物流装备、智慧物流系统、四向穿梭车", "上交所 603611；国家技术创新示范企业"],
          ["2", "浙江中力机械股份有限公司", "湖州·安吉", "—", "电动仓储叉车、智能搬运机器人", "红点奖 / iF 奖；全球化布局"],
          ["3", "杭州海康机器人股份有限公司", "杭州", "—", "机器视觉、移动机器人 AMR", "海康威视旗下"],
          ["4", "浙江国自机器人技术股份有限公司", "杭州", "—", "巡检与物流移动机器人", "电力、铁路场景见长"],
          ["5", "浙江立镖机器人有限公司", "杭州", "2016", "智能分拣机器人", "柔性分拣，全球首创"],
          ["6", "浙江凯乐士科技股份有限公司", "嘉兴", "—", "穿梭车、AGV、智能仓储", "系统集成型"],
          ["7", "浙江德马科技股份有限公司", "湖州", "—", "输送分拣装备（皮带 / 滚筒）", "上市公司；服务京东、菜鸟、拼多多"],
          ["8", "浙江双箭橡胶股份有限公司", "浙江", "1986", "输送带", "输送皮带龙头"],
          ["9", "浙江德能物流装备科技有限公司", "浙江", "—", "物流分拣、输送设备", "纺织、烟草、医药行业"],
          ["10", "浙江双友物流器械股份有限公司", "浙江", "—", "物流捆绑紧固器械", "出口型制造"]],
         "企查查 / 爱企查工商信息、企业官网、上市公司年报；\"—\"表示公开渠道未查到明确成立年份。"),
    24: ("GUANGDONG · 8", "广东 8 家：集成龙头带动装备配套",
         [["1", "深圳市今天国际物流技术股份有限公司", "深圳", "—", "智能物流系统集成", "创业板 300532"],
          ["2", "深圳市今天国际智能机器人有限公司", "深圳", "2016", "智能物流装备研发与生产", "国家级专精特新"],
          ["3", "深圳怡丰自动化科技有限公司", "深圳·龙岗", "2003", "立体停车、AGV、立体仓储", "注册资本 1 亿元"],
          ["4", "广东顺力智能物流装备股份有限公司", "东莞", "2005", "自动化立体库、货架、AGV、物流信息系统", "注册资本 5116.8 万元"],
          ["5", "广东信源物流设备有限公司", "广州·南沙", "1986", "智慧物流装备、专用汽车", "中邮科技控股；专精特新"],
          ["6", "广东嘉腾机器人自动化有限公司", "佛山", "—", "AGV / AMR", "华南 AGV 代表企业"],
          ["7", "广州远能物流自动化设备科技有限公司", "广州", "—", "输送分拣自动化设备", "区域制造型"],
          ["8", "深圳中集天达物流系统工程有限公司", "深圳", "—", "物流系统、机场行李处理系统", "中集集团旗下"]],
         "企查查 / 爱企查工商信息、企业官网、上市公司公告；\"—\"表示公开渠道未查到明确成立年份。"),
    25: ("FUJIAN 4 · SOUTHWEST 6", "福建 4 家 + 西南 6 家：区域型厂商为主",
         [["1", "龙合智能装备制造有限公司", "福建·龙岩", "2014", "物料搬运装备、智能控制系统", "注册资本 1.06 亿元"],
          ["2", "厦门蓝兴泰科技有限公司", "福建·厦门", "—", "立体库、WMS、分拣设备、搬运机器人", "区域集成型"],
          ["3", "厦门鹏远仓储设备制造有限公司", "福建·厦门", "2004", "仓储货架、装卸平台、物流容器", "注册资本 4000 万元"],
          ["4", "厦门航天思尔特机器人系统股份公司", "福建·厦门", "—", "机器人系统集成", "航天系背景"],
          ["5", "昆船智能技术股份有限公司", "云南·昆明", "—", "堆垛机、AGV、RGV、分拣机", "全系列自主知识产权"],
          ["6", "昆明昆船物流信息产业有限公司", "云南·昆明", "—", "AGV、物流信息系统", "昆船系"],
          ["7", "四川昆船智能仓储设备有限公司", "四川·德阳", "2013", "AGV / RGV / 堆垛机 / 立体库货架", "注册资本 2000 万元"],
          ["8", "四川科华展示设备集团有限公司", "四川·成都", "2009", "堆垛机立体库、四向穿梭车、货架", "注册资本 1.6 亿元；近 300 人"],
          ["9", "重庆宏双达机械工程有限公司", "重庆", "—", "立体货架、垂直输送设备", "区域制造型"],
          ["10", "重庆起重机厂有限责任公司", "重庆", "—", "起重机械、物料搬运", "区域老牌制造"]],
         "企查查 / 爱企查工商信息、企业官网；\"—\"表示公开渠道未查到明确成立年份。"),
}

HEAD6 = ["序号", "企业名称", "所在地", "成立", "主营产品 / 业务", "规模 / 备注"]


def build_company_pages():
    for num, (tag, title, rows, src) in COMPANIES.items():
        page(num, tag, title, W6, HEAD6, rows, source=src, table_h=380,
             sizes=[14, 14, 13, 13, 13, 13],
             aligns=["center", "left", "center", "center", "left", "left"],
             bolds=[False, True, False, False, False, False])


if __name__ == "__main__":
    build_company_pages()
