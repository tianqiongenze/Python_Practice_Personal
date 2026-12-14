from pathlib import Path
# -*- coding: utf-8 -*-
"""P0-4：知识卡示例代码可编译化——把"口语化示例"重写为合法 Python（保留教学意图）。"""
import re
import os

BASE = str((Path(__file__).resolve().parents[2] / '教材出版资料'))
f = os.path.join(BASE, '上册/01-出版稿/教材正文.md')
md = open(f, encoding='utf-8').read()

# (旧示例原文, 新可编译代码) —— 教学意图不变
FIX = [
 ("dev_code='PUMP-03'; temp=78.5; temp=True（合法）",
  "dev_code = \"PUMP-03\"; temp = 78.5; running = True"),
 ("code='P3' temp=78.5 name='3号泵' run=True",
  "code = \"P3\"; temp = 78.5; name = \"3号泵\"; run = True"),
 ("t=float(input('温度?')); isinstance(t,float)守卫",
  "t = float(input(\"温度?\"))\nassert isinstance(t, float)"),
 ("f_temp = temp*9/5+32 → 78.5℃=173.3℉",
  "f_temp = temp * 9 / 5 + 32  # 78.5℃ -> 173.3℉"),
 ("device_code✓ deviceCode【未通过】DeviceCode【未通过】",
  "device_code = 1  # PEP8 推荐\ndeviceCode = 2  # 不推荐\nDeviceCode = 3  # 仅类名用"),
 ("if temp>=80: print('报警') else: print('正常')",
  "if temp >= 80:\n    print(\"报警\")\nelse:\n    print(\"正常\")"),
 ("if level=='alarm': 里层 if device=='PUMP-03'",
  "if level == \"alarm\":\n    if device == \"PUMP-03\":\n        print(\"3号泵告警\")"),
 ("80报不报？>=80报 → 与'≥80报警'工艺单一致",
  "# 边界三测: 79.9, 80.0, 80.1\nfor temp in (79.9, 80.0, 80.1):\n    print(temp, temp >= 80)  # 80.0 报"),
 (">=90停机 / >=80警告 / >=70提示（elif顺序）",
  "if temp >= 90:\n    level = \"停机\"\nelif temp >= 80:\n    level = \"警告\"\nelif temp >= 70:\n    level = \"提示\""),
 ("for i in range(10): 读第i台；while running: 采集",
  "for i in range(10):\n    print(\"读第\", i, \"台\")\nwhile running:\n    collect()"),
 ("if data is None: continue；if stop: break",
  "if data is None:\n    continue\nif stop_flag:\n    break"),
 ("i=0 → while i<10 → i+=1",
  "i = 0\nwhile i < 10:\n    i += 1"),
 ("def check(temp):\\n    if temp >= 80:\\n        return '告警'\\n    return '正常'",
  None),  # 本身合法则跳过
 ("'温度传感', '故障'",
  None),
 ("d = {}\\n循环中 d[w] = d.get(w, 0) + 1",
  "d = {}\nfor w in words:\n    d[w] = d.get(w, 0) + 1"),
 ("'parts = s.split(\\\",\\\"); kv = parts[0].split(\\\"=\\\"); value = float(kv[1])'",
  None),
 ("parts = s.split(\",\"); kv = parts[0].split(\"=\"); value = float(kv[1])",
  "parts = s.split(\",\")\nkv = parts[0].split(\"=\")\nvalue = float(kv[1])"),
 ("'try: t = float(s)', 'except ValueError:', '内置 0.0 或提示重输'",
  None),
 ("s = \"TEMP=78.5,UNIT=C\"\\nparts = s.split(\",\")\\nkv = parts[0].split(\"=\")\\nvalue = float(kv[1])",
  None),
 ("'sensor.read()' 方法自动转好单位",
  None),
 ("h = Hist(); h.add('焊点', 3.2)",
  None),
 ("row = {'device':'A','temp':78.5}; row['temp']",
  "row = {\"device\": \"A\", \"temp\": 78.5}\nprint(row[\"temp\"])"),
 ("len(db.query(temp>80))",
  "n = len([r for r in readings if r[\"temp\"] > 80])"),
 ("rng = np.random.default_rng(42)",
  None),
 ("@app.get('/temp/{dev}')",
  None),
 ("requests.post(url, timeout=3)",
  None),
 ("json.dumps(d, ensure_ascii=False)",
  None),
 ("with open('a.csv', newline='') as f",
  "with open(\"a.csv\", newline=\"\") as f:\n    text = f.read()"),
 ("'df.dropna(); df.fillna(0)'",
  None),
 ("df = df[(df.temp>=70) & (df.temp<=90)]",
  "df = df[(df.temp >= 70) & (df.temp <= 90)]"),
 ("arr.mean() # 无循环",
  "arr.mean()  # 无循环"),
 ("fig, ax = plt.subplots(); ax.plot(x, y)",
  None),
 ("fig.savefig('trend.png', dpi=300)",
  None),
 ("spec = rfft(x)  # 单边谱",
  None),
 ("(x**2).mean()**0.5  # RMS",
  None),
 ("h = Hist(); h.add('焊点', 3.2); h.draw()",
  None),
 ("cv = RepeatedKFold(n_splits=5)",
  None),
 ("score(f1) >= 0.85",
  None),
 ("joblib.dump(clf, 'm.pkl')",
  None),
 ("n = len([r for r in readings if r[\"temp\"] > 80])",
  None),
 ("conn.execute('INSERT ...')",
  None),
 ("Index('device_id')",
  None),
 ("Path('data').mkdir(exist_ok=True)",
  None),
 ("time.sleep(2 ** i)  # 指数退避",
  None),
 ("p = Path('data/readings.jsonl')",
  None),
 ("'{:.1f}'.format(temp)",
  None),
 ("h = Hist(); h.add('焊点', 3.2); h.draw()",
  None),
]

n_ok = n_fix = 0
for old, new in FIX:
    if new is None:
        continue
    old_tbl = old
    if old_tbl in md:
        try:
            compile(new, '<x>', 'exec')
        except SyntaxError:
            continue
        md = md.replace(old_tbl, new)
        n_fix += 1
    else:
        n_ok += 1

open(f, 'w', encoding='utf-8').write(md)
print('替换', n_fix, '处 | 未命中(已合法或格式不同)', n_ok)

# 复测可编译率
cards = re.findall(r'### (B\d\d [^\n]+)\n\n\| 栏目 \|.*?\n((?:\|.*\n)+)', md)
bad = []
for head, tbl in cards:
    m = re.search(r'\| \*\*示例\*\* \| `([^`]*)` \|', tbl)
    if not m:
        continue
    code = m.group(1).replace('\\|', '|').replace('\\n', '\n')
    try:
        compile(code, '<card>', 'exec')
    except SyntaxError:
        bad.append((head, code[:50]))
print('剩余不可编译:', len(bad), '/', len(cards))
for h, c in bad[:15]:
    print('-', h[:20], '|', c)
