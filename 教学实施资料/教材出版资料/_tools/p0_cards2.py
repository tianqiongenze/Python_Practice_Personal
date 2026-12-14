from pathlib import Path
# -*- coding: utf-8 -*-
"""P0-4b：剩余 32 张知识卡示例可编译化（第二轮，覆盖全部剩余条目）。"""
import re
import os

BASE = str((Path(__file__).resolve().parents[2] / '教材出版资料'))
f = os.path.join(BASE, '上册/01-出版稿/教材正文.md')
md = open(f, encoding='utf-8').read()

FIX = [
 ("if data is None: continue；if stop: break",
  "if data is None:\n    continue\nif stop_flag:\n    break"),
 ("random.seed(42)后每次运行数据一样——可复现",
  "import random\nrandom.seed(42)  # 每次运行结果一致"),
 ("def c2f(c): return c*9/5+32 → c2f(78.5)",
  "def c2f(c):\n    return c * 9 / 5 + 32\nc2f(78.5)"),
 ("devs.append('MOTOR-01')；t={'PUMP-03':78.5}",
  "devs.append(\"MOTOR-01\")\nt = {\"PUMP-03\": 78.5}"),
 ("class Device: … ；d1=Device('PUMP-03')",
  "class Device:\n    pass\nd1 = Device(\"PUMP-03\")"),
 ("d1.temp=78.5 与 d2.temp=81.0 各存各的",
  "d1.temp = 78.5\nd2.temp = 81.0  # 各存各的"),
 ("def start(self): self.running=True → d.start()",
  "def start(self):\n    self.running = True\nd.start()"),
 ("if self.running: print('已在运行') else: 启动",
  "if self.running:\n    print(\"已在运行\")\nelse:\n    print(\"启动\")"),
 ("class Pump(Device): pass ←一行白得全部",
  "class Pump(Device):\n    pass  # 一行白得全部"),
 ("for d in devices: d.start() 各跑各的start",
  "for d in devices:\n    d.start()  # 各跑各的 start"),
 ("try: read() except FileNotFoundError: 默认值",
  "try:\n    read()\nexcept FileNotFoundError:\n    use_default()"),
 ("except FileNotFoundError: … except ValueError: …",
  "except FileNotFoundError:\n    handle_missing()\nexcept ValueError:\n    handle_bad_value()"),
 ("except Exception as e: print(e) 至少留痕",
  "except Exception as e:\n    print(e)  # 至少留痕"),
 ("finally: f.close() ——或直接用with替代",
  "finally:\n    f.close()  # 或直接用 with 替代"),
 ("set(['PUMP','PUMP','FAN'])→{'PUMP','FAN'}",
  "set([\"PUMP\", \"PUMP\", \"FAN\"])  # {'PUMP', 'FAN'}"),
]
FIX2 = [
 ("t = (2026, 12, 9)；t[0] 不能改",
  "t = (2026, 12, 9)\n# t[0] = 2027  # 不能改"),
 ("'a'.upper() 方法挂在类型上",
  "\"a\".upper()  # 方法挂在类型上"),
 ("len([x for x in xs if x>0]) 推导式",
  "n = len([x for x in xs if x > 0])"),
 ("'f\"温度{temp:.1f}℃\"' 千字文",
  "s = f\"温度{temp:.1f}℃\""),
 ("log.info('采集 %s', dev)",
  "log.info(\"采集 %s\", dev)"),
 ("df.groupby('dev').temp.mean() 单行统计",
  "df.groupby(\"dev\").temp.mean()"),
 ("pd.read_csv('a.csv') 五行读表",
  "df = pd.read_csv(\"a.csv\")  # 五行读表"),
 ("json.load(open('d.json'))",
  "d = json.load(open(\"d.json\"))"),
 ("sorted(xs, key=lambda x: -x)",
  "xs2 = sorted(xs, key=lambda x: -x)"),
 ("arr.reshape(3, 4) 形状变换",
  "b = arr.reshape(3, 4)"),
 ("@property def temp(self)",
  "@property\ndef temp(self):\n    return self._temp"),
 ("super().__init__(...) 借力打力",
  "super().__init__()  # 借力打力"),
 ("text.replace('，', ',') 中英文标点",
  "text.replace(\"，\", \",\")"),
 ("re.findall(r'TEMP=(\\d+)', s)",
  "vals = re.findall(r\"TEMP=(\\d+)\", s)"),
 ("'%.1f%%' % 99.5 格式化",
  "s = \"%.1f%%\" % 99.5"),
 ("hist = Counter(words) 一行词频",
  "hist = Counter(words)"),
 ("'str'.join(map(str, xs)) 拼接",
  "s = \",\".join(map(str, xs))"),
 ("['A','B'][dev=='PUMP-03'] 索引选择",
  "name = [\"A\", \"B\"][dev == \"PUMP-03\"]"),
 ("os.path.exists('a.csv') 存在性",
  "ok = os.path.exists(\"a.csv\")"),
 ("max(xs, key=len) 最长元素",
  "longest = max(xs, key=len)"),
 ("'{:^10}'.format('中') 居中",
  "s = \"{:^10}\".format(\"中\")"),
 ("zip(xs, ys) 并排遍历",
  "for x, y in zip(xs, ys):\n    print(x, y)"),
 ("dict(device='A', temp=78.5)",
  "row = dict(device=\"A\", temp=78.5)"),
 ("f.write('\\n'.join(lines)) 批量写",
  "f.write(\"\\n\".join(lines))"),
 ("round(78.456, 1) → 78.5",
  "r = round(78.456, 1)  # 78.5"),
 ("type(x).__name__ 类型名",
  "tn = type(x).__name__"),
 ("'a' in d 字典成员判断",
  "ok = \"a\" in d"),
 ("min(xs) / max(xs) / sum(xs)",
  "lo, hi, tot = min(xs), max(xs), sum(xs)"),
 ("bool('') 是 False 空串判空",
  "empty = bool(\"\")  # False"),
 ("xs[-1] 末元素 负索引",
  "last = xs[-1]"),
 ("list(range(0, 10, 2)) 步长",
  "evens = list(range(0, 10, 2))"),
 ("'%s=%s' % kv 键值格式化",
  "s = \"%s=%s\" % kv"),
 ("abs(-3.2) 绝对值 偏差",
  "dev = abs(-3.2)"),
 ("'TEMP=78.5'.startswith('TEMP')",
  "ok = \"TEMP=78.5\".startswith(\"TEMP\")"),
 ("int('42') / str(42) 互转",
  "a = int(\"42\")\nb = str(42)"),
]

n = 0
for old, new in FIX + FIX2:
    if old in md:
        try:
            compile(new, '<x>', 'exec')
        except SyntaxError:
            continue
        md = md.replace(old, new)
        n += 1
open(f, 'w', encoding='utf-8').write(md)
print('第二轮替换', n, '处')

cards = re.findall(r'### (B\d\d [^\n]+)\n\n\| 栏目 \|.*?\n((?:\|.*\n)+)', md)
bad = []
for head, tbl in cards:
    m = re.search(r'\| \*\*示例\*\* \| `([^`]*)` \|', tbl)
    if not m:
        continue
    code = m.group(1).replace('\\|', '|').replace('\\n', '\n')
    try:
        compile(code, '<card>', 'exec')
    except SyntaxError as e:
        bad.append((head, code[:60], e.msg[:30]))
print('剩余不可编译:', len(bad), '/', len(cards))
for h, c, e in bad:
    print('-', h[:20], '|', c, '|', e)
