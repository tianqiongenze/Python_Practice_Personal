# -*- coding: utf-8 -*-
"""round5-A 任务单重出后断言（zipfile 提取 document.xml）"""
import zipfile, re, sys

TB = "/Users/joelgong/PycharmProjects/ai-course-teaching-resources/06-工业互联网平台应用/03-六步法任务单/六步法任务单-16周合订本.docx"
with zipfile.ZipFile(TB) as z:
    assert z.testzip() is None, "zip 损坏"
    xml = z.read("word/document.xml").decode("utf-8")
txt = re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", "\n", xml))

checks = []
def ck(name, cond, detail=""):
    checks.append((name, bool(cond), detail))

# A1 五必备件 + 决策结论
for kw, need in [("分层验收线", 16), ("企业元", 16), ("师傅", 16), ("安全规范重申", 16), ("反思三问", 16),
                 ("决策结论与理由填写处（答辩必答）", 16)]:
    n = txt.count(kw); ck(f"{kw}≥{need}", n >= need, f"实测={n}")
# 分层验收线三档逐周齐
for tier in ["D（及格）＝核心功能跑通且截图留痕", "C（良好）＝D＋参数留痕完整且数据可信", "B（优秀）＝C＋工程规范文档齐且答辩表述清晰"]:
    n = txt.count(tier); ck(f"三档骨架 {tier[:6]}…=16", n == 16, f"实测={n}")
# ⑥评估 vs ⑥评价
ck("⑥ 评估=16", txt.count("⑥ 评估") == 16, f"实测={txt.count('⑥ 评估')}")
ck("⑥ 评价=0", txt.count("⑥ 评价") + txt.count("⑥评价") == 0, f"实测={txt.count('⑥ 评价')+txt.count('⑥评价')}")
# A2 量表方向
ck("量表同向映射注=16", txt.count("档位与⑤分层验收线同向") == 16, f"实测={txt.count('档位与⑤分层验收线同向')}")
ck("旧□A 一次成功=0", txt.count("□A 一次成功") == 0)
# A3 表 N 连续编号
caps = re.findall(r"表 (\d+)　", txt)
nums = [int(x) for x in caps]
ck("表题注=17 且连续 1..17", nums == list(range(1, 18)), f"实测={nums}")
ck("∑（合计）=16", txt.count("∑（合计）") == 16, f"实测={txt.count('∑（合计）')}")
ck("200min=5×40 行=16", txt.count("200min=5×40") == 16, f"实测={txt.count('200min=5×40')}")
for de in ["Informieren", "Planen", "Entscheiden", "Ausführen", "Kontrollieren", "Bewerten"]:
    n = txt.count(de); ck(f"德文 {de}=16", n == 16, f"实测={n}")
# A4 教师确认
ck("教师确认签字=16", txt.count("教师确认签字") == 16, f"实测={txt.count('教师确认签字')}")
# A5 浅黄底纹
n_yellow = xml.count('w:fill="FFF2CC"')
ck("FFF2CC 底纹>0", n_yellow > 0, f"实测={n_yellow}")
# A6 任务导入
ck("任务导入=16", txt.count("任务导入（情境引语，融入资讯环节开场，不单独计时）") == 16,
   f"实测={txt.count('任务导入（情境引语，融入资讯环节开场，不单独计时）')}")
# A7 W11 互指
ck("03_iforest_anomaly.py≥1", txt.count("03_iforest_anomaly.py") >= 1, f"实测={txt.count('03_iforest_anomaly.py')}")
ck("W11_iforest-anomaly.py=1", txt.count("W11_iforest-anomaly.py") == 1, f"实测={txt.count('W11_iforest-anomaly.py')}")
ck("同源互指句=1", txt.count("脚本同源互指") == 1)
# 学时口径：六环节分钟逐周闭合
weeks = re.split(r"第 \d{2} 周任务单", txt)[1:]
ck("周数=16", len(weeks) == 16, f"实测={len(weeks)}")
ok_min = 0
for w in weeks:
    mins = [int(m) for m in re.findall(r"\((\d+)min\)", w)]
    if mins == [25, 25, 20, 90, 25, 15] and sum(mins) == 200:
        ok_min += 1
ck("16 周分钟序列 25/25/20/90/25/15=200", ok_min == 16, f"实测={ok_min}/16")
# 企业元 30% 口径
ck("企业元占成绩 30%≥16（16周+封面）", txt.count("企业元占成绩 30%") >= 16, f"实测={txt.count('企业元占成绩 30%')}")
# 基准线数字抽查（不得走样）
for kw in ["92.7/35.1/95.0", "33 点、精确率 97%", "3σ 仅 2 点", "缺失 103/尖峰 149+154", "2016 行"]:
    ck(f"基准线 {kw!r} 存在", kw in txt)

fails = [c for c in checks if not c[1]]
for name, ok, detail in checks:
    print(("PASS" if ok else "FAIL"), name, detail)
print(f"\n合计 {len(checks)} 项断言，PASS {len(checks)-len(fails)}，FAIL {len(fails)}")
sys.exit(1 if fails else 0)
