# -*- coding: utf-8 -*-
"""round5-A xlsx 公式真算验证：openpyxl 造只读副本 → soffice headless 重算导出 csv → 断言。
用法：/opt/anaconda3/envs/pp03/bin/python verify_recalc.py（需 /opt/homebrew/bin/soffice）
产物本体不被修改；副本与 csv 落在 /tmp/round5A/。"""
import csv, os, subprocess, sys
from openpyxl import load_workbook

ROOT = "/Users/joelgong/PycharmProjects/ai-course-teaching-resources/06-工业互联网平台应用"
XL = ROOT + "/04-考核评价/过程考核评分表.xlsx"
TMP = "/tmp/round5A"; os.makedirs(TMP, exist_ok=True)
SOFFICE = "/opt/homebrew/bin/soffice"

wb = load_workbook(XL); wb.move_sheet("机试效率算分", offset=-2); wb.save(f"{TMP}/eff_in.xlsx")
wb = load_workbook(XL); wb.save(f"{TMP}/proc_empty_in.xlsx")
wb = load_workbook(XL); ws = wb["过程考核评分表"]
for c in range(4, 20): ws.cell(row=4, column=c, value=80)
ws["U4"] = 8; ws["V4"] = 9
for c in range(4, 20): ws.cell(row=5, column=c, value=90)
ws["U5"] = 10; ws["V5"] = 10
ws["U6"] = 5; ws["V6"] = 5
wb.save(f"{TMP}/proc_filled_in.xlsx")

for f in ["eff_in", "proc_empty_in", "proc_filled_in"]:
    subprocess.run([SOFFICE, "--headless", "--convert-to",
                    "csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,true,false,false,0",
                    "--outdir", TMP, f"{TMP}/{f}.xlsx"], check=True, capture_output=True)

ok = True
def ck(name, cond, detail=""):
    global ok
    print(("PASS" if cond else "FAIL"), name, detail); ok = ok and cond

rows = list(csv.reader(open(f"{TMP}/eff_in.csv", encoding="utf-8")))
data = {int(r[0]): r for r in rows[3:8] if r and r[0].strip().isdigit()}
for t, exp in [(40, 10), (35, 10), (30, 13), (25, 15), (42, 8)]:
    r = data[t]
    ck(f"soffice 真算 {t}min→{exp}", float(r[1]) == exp and r[3] == "PASS", f"B={r[1]} D={r[3]}")
ck("空行9 判空", rows[8][1] == "" and rows[8][3] == "")
rows = list(csv.reader(open(f"{TMP}/proc_empty_in.csv", encoding="utf-8")))
ck("空表 T4/W4 为空（无 #DIV/0!）", rows[3][19] == "" and rows[3][22] == "")
ck("全表无错误值", all("#DIV/0!" not in c and "#VALUE!" not in c and "#NAME?" not in c for r in rows for c in r))
rows = list(csv.reader(open(f"{TMP}/proc_filled_in.csv", encoding="utf-8")))
ck("填充行4 T4=80 W4=41", float(rows[3][19]) == 80.0 and float(rows[3][22]) == 41.0, f"T4={rows[3][19]} W4={rows[3][22]}")
ck("填充行5 T5=90 W5=47", float(rows[4][19]) == 90.0 and float(rows[4][22]) == 47.0, f"T5={rows[4][19]} W5={rows[4][22]}")
ck("行6 任务单空→T6/W6 空", rows[5][19] == "" and rows[5][22] == "")
print("soffice 真算验证:", "全部 PASS" if ok else "存在 FAIL")
sys.exit(0 if ok else 1)
