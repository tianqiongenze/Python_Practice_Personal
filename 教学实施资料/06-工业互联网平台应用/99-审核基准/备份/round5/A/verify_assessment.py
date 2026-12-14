# -*- coding: utf-8 -*-
"""round5-A 考核重出后断言：docx（A4/Heading/效率规则/样例/A卷零漂移/相似度）+ xlsx（DV/公式/单位/样例）"""
import zipfile, re, sys, difflib, html
from docx import Document
from openpyxl import load_workbook

ROOT = "/Users/joelgong/PycharmProjects/ai-course-teaching-resources/06-工业互联网平台应用"
EX = ROOT + "/04-考核评价/期末机试试题与评分细则.docx"
XL = ROOT + "/04-考核评价/过程考核评分表.xlsx"
EX_BAK = ROOT + "/99-审核基准/备份/round5/A/期末机试试题与评分细则.docx"

def fulltext(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        xml = z.read("word/document.xml").decode("utf-8")
    return html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", "\n", xml)))

checks = []
def ck(name, cond, detail=""):
    checks.append((name, bool(cond), detail))

txt = fulltext(EX)
d = Document(EX)
sec = d.sections[0]
ck("A4 页面 21.0×29.7cm", abs(sec.page_width.cm-21.0) < 0.01 and abs(sec.page_height.cm-29.7) < 0.01,
   f"实测={sec.page_width.cm:.2f}×{sec.page_height.cm:.2f}")
styles = {}
for p in d.paragraphs:
    styles[p.style.name] = styles.get(p.style.name, 0) + 1
ck("Heading 1=2（A/B 卷）", styles.get("Heading 1") == 2, f"实测={styles.get('Heading 1')}")
ck("Heading 2≥4", styles.get("Heading 2", 0) >= 4, f"实测={styles.get('Heading 2')}")
ck("Heading 3=10（两卷×5任务）", styles.get("Heading 3") == 10, f"实测={styles.get('Heading 3')}")
ck("Normal 之外有层级", len([k for k in styles if k.startswith("Heading")]) >= 3, f"样式分布={styles}")

# A8 效率新规则
ck("新规则·基准分 10", "基准分 10（限时 40min 内完成）" in txt)
ck("新规则·30min +3", "30min 内完成 +3" in txt)
ck("新规则·25min +5 满分 15", "25min 内完成 +5（满分 15" in txt)
ck("新规则·扣至 0 为止", "扣至 0 为止" in txt)
ck("旧规则 '25min 内加 8'=0", txt.count("25min 内加 8") == 0)
ck("旧规则 '30min 完成加 5'=0", txt.count("30min 完成加 5") == 0)
for pair in [("40min", "10"), ("35min", "10"), ("30min", "10+3=13"), ("25min", "10+5=15"), ("42min", "10-2=8")]:
    ck(f"算例 {pair[0]}→{pair[1]}", pair[0] in txt and pair[1] in txt)
# A9 注解与 B 卷参数不变
ck("A/B 同构换参注解", "A/B 卷同构换参、任务 4/5 场景差异化" in txt)
for kw in ["CNC-B02", "VMX420", "8200", "2.30", "58.6", "4.2", "22.0", "75 持续 90s", "<70 持续 5min", "2.8mm/s"]:
    ck(f"B 卷参数 {kw!r} 在位", kw in txt)
ck("B 卷任务4 新场景", "切削振感偏大" in txt and "最近 1 小时" in txt)
ck("B 卷任务5 新场景", "验收归档" in txt and "学号_姓名_机试B.zip" in txt)
ck("分值结构 20/20/25/25/10", all(f"任务 {i}（{s} 分）" in txt for i, s in [(1,20),(2,20),(3,25),(4,25),(5,10)]))
# A11 权重闭合
ck("总评构成闭合注", "过程考核 50%（任务单/企业元验收 30%＋考勤规范 10%＋随堂测评 10%）＋期末机试 35%＋答辩 15%＝100%" in txt)
# 表 N 题注
caps = [int(x) for x in re.findall(r"表 (\d+)　", txt)]
ck("考核 docx 表题注 1..3 连续", caps == [1, 2, 3], f"实测={caps}")
# A 卷零漂移（与备份逐字比对）
def seg_a(t):
    return t[t.find("（A 卷）"):t.find("（B 卷）")]
ck("A 卷正文零漂移", seg_a(txt) == seg_a(fulltext(EX_BAK)))
# A/B 相似度（改后实测）
def seg_ab(t):
    a0, b0, e0 = t.find("（A 卷）"), t.find("（B 卷）"), t.find("评分细则（百分制")
    return t[a0:b0], t[b0:e0]
pa, pb = seg_ab(txt)
sim = difflib.SequenceMatcher(None, pa, pb).ratio()
print(f"[实测] A/B 卷整段 difflib 相似度: {sim*100:.1f}%（改前 93.8%）")
ta = re.split(r"任务 \d（\d+ 分）", pa)[1:]
tb_ = re.split(r"任务 \d（\d+ 分）", pb)[1:]
for i, (x, y) in enumerate(zip(ta, tb_), 1):
    print(f"[实测]   任务{i} 相似度: {difflib.SequenceMatcher(None, x, y).ratio()*100:.1f}%")
ck("相似度较改前下降", sim < 0.938, f"实测={sim*100:.1f}%")

# ---------- xlsx ----------
wb = load_workbook(XL)
ws = wb["过程考核评分表"]
ck("U3 单位=10分", ws["U3"].value == "考勤规范(10分)", f"实测={ws['U3'].value}")
ck("V3 单位=10分", ws["V3"].value == "随堂测评(10分)", f"实测={ws['V3'].value}")
ck("W3 单位=50分", ws["W3"].value == "过程合计(50分)", f"实测={ws['W3'].value}")
ck("T3=100分制", ws["T3"].value == "任务单均分(100分制)", f"实测={ws['T3'].value}")
ck("A2 分口径+权重闭合", "过程合计(50分)" in ws["A2"].value and "＝100%" in ws["A2"].value and "企业元/师傅签认验收，占成绩 30%" in ws["A2"].value)
ck("T4 判空+IFERROR", ws["T4"].value == '=IFERROR(IF(COUNT(D4:S4)=0,"",ROUND(AVERAGE(D4:S4),1)),"")', f"实测={ws['T4'].value}")
ck("W4 判空+IFERROR", ws["W4"].value == '=IFERROR(IF(OR(T4="",U4="",V4=""),"",ROUND(T4*0.3+U4+V4,1)),"")', f"实测={ws['W4'].value}")
dvs = ws.data_validations.dataValidation
ck("DV 数量=2", len(dvs) == 2, f"实测={len(dvs)}")
for dv in dvs:
    ck(f"DV {dv.sqref} showErrorMessage=1", dv.showErrorMessage == True, f"实测={dv.showErrorMessage}")
n_sample = sum(1 for r in range(4, 12) if str(ws.cell(row=r, column=2).value).startswith("样例学生"))
ck("8 行样例学生标注", n_sample == 8, f"实测={n_sample}")
ck("A12 样例说明", "样例学生数据" in ws["A12"].value)
ws2 = wb["评分维度量表"]
ck("量表表头同向 D/C/B", [ws2.cell(row=1, column=c).value for c in range(2, 6)] == ["未达D（不合格）", "D（及格）", "C（良好）", "B（优秀）"],
   f"实测={[ws2.cell(row=1, column=c).value for c in range(2, 6)]}")
ck("sheet 含机试效率算分", "机试效率算分" in wb.sheetnames, f"实测={wb.sheetnames}")
ws3 = wb["机试效率算分"]
ck("效率规则文本同步", "基准分 10（限时 40min 内完成）" in ws3["A2"].value and "扣至 0 为止" in ws3["A2"].value)
eff = '=IF(A4="","",MAX(0,IF(A4<=25,15,IF(A4<=30,13,IF(A4<=40,10,10-2*ROUNDUP((A4-40)/2,0))))))'
ck("效率公式 B4", ws3["B4"].value == eff, f"实测={ws3['B4'].value}")
ck("五算例输入 40/35/30/25/42", [ws3.cell(row=r, column=1).value for r in range(4, 9)] == [40, 35, 30, 25, 42])
ck("五算例预期 10/10/13/15/8", [ws3.cell(row=r, column=3).value for r in range(4, 9)] == [10, 10, 13, 15, 8])
ck("空行 9 判空公式", ws3["B9"].value == eff.replace("A4", "A9"))
dv3 = ws3.data_validations.dataValidation
ck("效率表 DV showErrorMessage=1", len(dv3) == 1 and dv3[0].showErrorMessage == True)

fails = [c for c in checks if not c[1]]
for name, ok, detail in checks:
    print(("PASS" if ok else "FAIL"), name, detail)
print(f"\n合计 {len(checks)} 项断言，PASS {len(checks)-len(fails)}，FAIL {len(fails)}")
sys.exit(1 if fails else 0)
