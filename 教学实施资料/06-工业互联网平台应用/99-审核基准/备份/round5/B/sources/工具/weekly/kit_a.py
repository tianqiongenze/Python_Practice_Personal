# -*- coding: utf-8 -*-
"""16 周实训代码库 A（W01~W08）：脚本全文含 jupytext 分隔符与挖空标记
标记约定：
  # %% [markdown]  /  # %%   —— notebook 单元切分
"""

META_A = {
    1: dict(name="平台调研数据比对", proj="platform-survey", desc="用数据方法完成平台选型调研，产出三维评分对比图"),
    2: dict(name="平台部署预检", proj="deploy-preflight", desc="docker-compose 静态校验 + 磁盘/端口预检，输出部署前报告"),
    3: dict(name="MQTT载荷自测", proj="mqtt-onboard", desc="机床遥测载荷构造与协议校验（主题/JSON/采样统计）"),
    4: dict(name="Modbus点位核对", proj="modbus-check", desc="寄存器解码、×10 编码还原与三处一致性核对"),
    5: dict(name="物模型校验器", proj="thing-model-validator", desc="物模型 JSON 规范校验：命名/量程/阈值出处/台账分离"),
    6: dict(name="反控安全校验", proj="rpc-safety", desc="RPC 限幅与角色权限矩阵测试，安全红线断言"),
    7: dict(name="告警逻辑仿真", proj="alarm-sim", desc="持续判别+迟滞清除的状态机仿真与三态时间线"),
    8: dict(name="时序SQL工坊", proj="ts-sql-workshop", desc="DDL 校验 + SQLite 教学代理完成降采样/聚合/超限三查询"),
}

SCRIPTS_A = {}

SCRIPTS_A[1] = r'''# -*- coding: utf-8 -*-
"""实训1：平台调研数据比对 —— 用数据方法完成工业互联网平台选型"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots")
os.makedirs(OUT, exist_ok=True)

# %% [markdown]
# ## 任务背景
# 启明智造需要选择工业互联网平台技术路线。作为平台实施工程师，
# 你要完成主流平台三维评分（功能 / 成本 / 开放性），用数据支撑选型决策。
# 验收标准：① 评分表合理（权重和为 1）② 排序结论明确 ③ 对比图已保存。

# %%
# 三家候选平台的原始调研数据（1~5 分制，学生可替换为自己的调研结果）
raw = pd.DataFrame({
    "平台": ["ThingsBoard 社区版", "华为云 IoT", "某商业教学套件"],
    "功能评分": [4.5, 4.8, 3.5],
    "成本评分": [5.0, 3.0, 2.0],      # 越高越便宜
    "开放性评分": [5.0, 3.5, 2.5],
})
print("=== 原始调研数据（5 分制） ===")
print(raw.to_string(index=False))

# %%
W = {"功能评分": 0.4, "成本评分": 0.3, "开放性评分": 0.3}
assert abs(sum(W.values()) - 1) < 1e-9, "权重和必须为 1"
raw["综合得分"] = (raw[list(W)].astype(float) * pd.Series(W)).sum(axis=1).round(2)
rank = raw.sort_values("综合得分", ascending=False).reset_index(drop=True)
print("\n=== 加权评分排序 ===")
print(rank[["平台", "综合得分"]].to_string(index=False))

# %%
# 三维对比条形图
fig, ax = plt.subplots(figsize=(8.6, 4.2))
x = range(len(raw)); w = 0.24
for i, col in enumerate(["功能评分", "成本评分", "开放性评分"]):
    ax.bar([xi + (i - 1) * w for xi in x], raw[col], w, label=col)
ax.set_xticks(list(x)); ax.set_xticklabels(raw["平台"], fontsize=10)
ax.set_ylim(0, 5.5); ax.set_ylabel("得分（5 分制）")
ax.set_title("工业互联网平台选型三维对比", fontsize=12.5, fontweight="bold")
ax.legend(fontsize=9); ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "w01_platform_rank.png"), dpi=140)
print("\n[图已保存] w01_platform_rank.png")

# %% [markdown]
# ## 自检与结论
# - 结论模板：推荐 ______，理由是 ______（用上表的数字说话）
# - 思考：如果甲方最在乎"数据自主可控"，权重该怎么改？
'''

SCRIPTS_A[2] = r'''# -*- coding: utf-8 -*-
"""实训2：平台部署预检 —— compose 校验 + 磁盘/端口自检"""
import os, socket, glob
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护"))

# %% [markdown]
# ## 任务背景
# 部署失败的 80% 原因是"环境没预检"。本实训在执行 docker compose up 之前，
# 先完成三项预检：compose 文件合法性、磁盘容量、端口占用。
# 验收标准：三项检查全部输出 PASS（或给出明确整改建议）。

# %%
compose_path = os.path.join(ROOT, "docker-compose.yml")
print("=== ① docker-compose.yml 静态校验 ===")
results = []
try:
    with open(compose_path, encoding="utf-8") as f:
#@ANS 用 yaml.safe_load 解析 compose 配置
        cfg = yaml.safe_load(f)
#@END
    svcs = cfg.get("services", {})
    must = {"thingsboard", "tdengine"}
    ok1 = must <= set(svcs)
    print(f"服务定义：{sorted(svcs)} -> {'PASS' if ok1 else 'FAIL（缺少 ' + str(must - set(svcs)) + '）'}")
    results.append(("compose 服务定义", ok1))
    tb_ports = {p.split(":")[0] for p in svcs.get("thingsboard", {}).get("ports", [])}
    ok2 = {"8080", "1883"} <= tb_ports
    print(f"ThingsBoard 端口映射（8080/1883）：{sorted(tb_ports)} -> {'PASS' if ok2 else 'FAIL'}")
    results.append(("端口映射", ok2))
    vols = svcs.get("thingsboard", {}).get("volumes", [])
    ok3 = any("thingsboard-data" in str(v) for v in vols)
    print(f"数据卷持久化：{'PASS' if ok3 else 'FAIL（容器可毁数据不丢是底线）'}")
    results.append(("数据卷", ok3))
except Exception as e:
    print("compose 解析失败：", e); results.append(("compose 解析", False))

# %%
print("\n=== ② 磁盘容量预检（要求 ≥ 20GB 空闲） ===")
#@ANS 用 shutil.disk_usage 统计根分区空闲容量
free_gb = __import__("shutil").disk_usage("/").free / 1024**3
#@END
print(f"根分区空闲：{free_gb:.1f} GB -> {'PASS' if free_gb >= 20 else 'FAIL（请清理磁盘或改用降配方案）'}")
results.append(("磁盘容量", free_gb >= 20))

# %%
print("\n=== ③ 端口占用预检（8080/1883/6041 应可用） ===")
for port in (8080, 1883, 6041):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port)); verdict = "PASS（可绑定）"; ok = True
    except OSError:
        verdict = "WARN（已被占用：若为本方案容器则正常，否则需改映射）"; ok = None
    finally:
        s.close()
    print(f"port {port}: {verdict}")
    results.append((f"端口 {port}", ok is not False))

# %%
print("\n=== 预检汇总 ===")
hard = [name for name, ok in results if ok is False]
print("硬性 FAIL 项：", hard or "无 —— 可以执行 docker compose up -d")
'''

SCRIPTS_A[3] = r'''# -*- coding: utf-8 -*-
"""实训3：MQTT 载荷自测 —— 遥测载荷构造与协议校验（平台联调前的逻辑自测）"""
import os, json, re, math, random
import pandas as pd

# %% [markdown]
# ## 任务背景
# 真实联调前先在代码层自测：模拟器每 5 秒产出一条遥测，载荷是否合规？
# 本实训构造 10 个采样点，做两类校验：① 主题格式 ② JSON 必备键。
# （与 simulator/cnc_mqtt_simulator.py 同源模型；平台侧联调在机房完成）

# %%
TOPIC = "v1/devices/me/telemetry"
def read_point(t, running=True, degrade=0.0):
    """与 cnc_mqtt_simulator.py 同源的工况模型"""
    if not running:
        return {"spindle_speed": 0, "vibration": 0.12, "bearing_temp": 36.0,
                "motor_current": 0.3, "feed_rate": 0, "status": "idle"}
#@ANS 按工况模型构造主轴转速（sin 波动+高斯噪声）
    speed = 3000 + 3000 * abs(math.sin(t / 3.8)) + random.gauss(0, 250)
#@END
    return {"spindle_speed": round(speed, 1),
            "vibration": round(1.35 + 0.45 * speed / 8000 + random.gauss(0, .12) + 1.3 * degrade, 3),
            "bearing_temp": round(42 + 24 * speed / 8000 + random.gauss(0, 1.2) + 12 * degrade, 1),
            "motor_current": round(22 * (0.45 + 0.35 * speed / 8000) + random.gauss(0, .5), 2),
            "feed_rate": round(80 + random.gauss(0, 8), 1), "status": "running"}

# %%
rows = []
for i in range(10):
    p = read_point(t=i, running=i % 7 != 3, degrade=0.2)
    p["ts"] = 1731400000000 + i * 5000
    rows.append(p)
df = pd.DataFrame(rows)
print("=== 10 个采样点 ===")
print(df[["spindle_speed", "vibration", "bearing_temp", "status"]].round(2).to_string(index=False))
print("\n振动统计：mean=%.3f  max=%.3f（正常工况应 < 2.2）" % (df["vibration"].mean(), df["vibration"].max()))

# %%
print("=== 协议校验 ===")
#@ANS 用正则校验 MQTT 主题格式
ok_topic = re.fullmatch(r"v1/devices/me/telemetry", TOPIC) is not None
#@END
print(f"① 主题格式 {TOPIC} -> {'PASS' if ok_topic else 'FAIL'}")
MUST_KEYS = {"spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status"}
bad = []
for i, p in enumerate(rows):
    payload = json.dumps(p)          # 序列化即真实 MQTT 载荷
    back = json.loads(payload)
    if not MUST_KEYS <= back.keys():
        bad.append(i)
print(f"② JSON 必备键（{len(rows)} 条）-> {'PASS（0 缺键）' if not bad else 'FAIL ' + str(bad)}")
print(f"③ 载荷示例：{json.dumps(rows[0])[:88]}...")
print("\n结论：逻辑层自测通过后，替换 Token 即可上机房联调。")
'''

SCRIPTS_A[4] = r'''# -*- coding: utf-8 -*-
"""实训4：Modbus 点位核对 —— 寄存器解码与三处一致性核对"""
import pandas as pd

# %% [markdown]
# ## 任务背景
# 网关从 PLC 读回的是寄存器整数。核对三处一致性：
# 寄存器读数 ↔ 点位表（含编码方式）↔ 平台物模型遥测。
# 验收标准：6 个点位全部一致（或异常项有标注原因）。

# %%
POINT_TABLE = [
    # 地址, 名称, 单位, 编码, 物理合理范围
    (40001, "X轴位置", "μm", "原值", (0, 32767)),
    (40002, "主轴负载", "%", "原值", (0, 100)),
    (40003, "气源压力", "kPa", "×10", (400, 800)),
    (40004, "冷却液液位", "%", "原值", (0, 100)),
    (40005, "车间温度", "℃", "×10", (180, 320)),
    (40006, "设备运行字", "bit", "bit0=运行", (0, 3)),
]
# 模拟网关轮询读回的原始寄存器值（终端 A 的 pymodbus 从站输出）
RAW = {40001: 119860 % 32768, 40002: 63, 40003: 641, 40004: 77, 40005: 246, 40006: 0b01}

# %%
rows = []
for addr, name, unit, enc, rng in POINT_TABLE:
    raw = RAW[addr]
#@ANS 按点位表编码还原物理量（×10 编码除以 10）
    decoded = raw / 10 if enc == "×10" else raw
#@END
    shown = f"{decoded:.1f} {unit}" if enc == "×10" else f"{decoded} {unit}"
    ok = rng[0] <= raw <= rng[1]
    rows.append({"地址": addr, "名称": name, "寄存器读数": raw, "编码": enc,
                 "还原值": shown, "合理范围": f"{rng[0]}~{rng[1]}", "核对": "PASS" if ok else "FAIL"})
df = pd.DataFrame(rows)
print("=== 三处一致性核对单 ===")
print(df.to_string(index=False))

# %%
fails = df[df["核对"] == "FAIL"]
print("\n=== 核对结论 ===")
print("全部 PASS —— 点位表、寄存器、物模型三方一致" if fails.empty
      else f"发现 {len(fails)} 处不一致，需排查：\n{fails[['名称', '还原值']].to_string(index=False)}")
print("工程纪律：任何点位变更必须走变更单并同步三方。")
'''

SCRIPTS_A[5] = r'''# -*- coding: utf-8 -*-
"""实训5：物模型校验器 —— 规范四查（命名/量程/出处/台账分离）"""
import json, re

# %% [markdown]
# ## 任务背景
# 物模型是甲方验收最先检查的文档。本实训实现"规范四查"自动校验：
# ① 标识符命名 ② 量程完整 ③ 阈值出处 ④ 静态台账与动态遥测分离。

# %%
THING_MODEL = {
    "properties": [
        {"id": "spindle_speed", "type": "double", "unit": "rpm", "range": [0, 8000], "static": False},
        {"id": "vibration", "type": "double", "unit": "mm/s", "range": [0, 8],
         "alarm": 2.8, "ref": "ISO 10816", "static": False},
        {"id": "bearing_temp", "type": "double", "unit": "℃", "range": [30, 90],
         "alarm": 70, "ref": "设备手册 5.2 节", "static": False},
        {"id": "motor_current", "type": "double", "unit": "A", "range": [0, 30], "static": False},
        {"id": "feed_rate", "type": "double", "unit": "%", "range": [0, 120], "static": False},
        {"id": "status", "type": "string", "static": False},
        {"id": "machine_type", "type": "string", "static": True},
        {"id": "rated_current", "type": "double", "unit": "A", "static": True},
    ]
}

# %%
print("=== ① 命名规范（小写下划线） ===")
pat = re.compile(r"^[a-z][a-z0-9_]*$")
#@ANS 用正则校验标识符命名（小写下划线）
bad_name = [p["id"] for p in THING_MODEL["properties"] if not pat.fullmatch(p["id"])]
#@END
print("违规标识符：", bad_name or "无 —— PASS")

print("\n=== ② 量程完整性（动态遥测数值属性必须有 range，静态台账属性除外） ===")
bad_range = [p["id"] for p in THING_MODEL["properties"]
             if p["type"] == "double" and not p.get("static") and "range" not in p]
print("缺量程：", bad_range or "无 —— PASS")

# %%
print("\n=== ③ 报警阈值出处（有 alarm 必须有 ref） ===")
bad_ref = [p["id"] for p in THING_MODEL["properties"] if "alarm" in p and "ref" not in p]
print("无出处阈值：", bad_ref or "无 —— PASS（拍脑袋阈值在验收会被打回）")

print("\n=== ④ 静态台账分离（static=True 不得进入时序上报） ===")
mixed = [p["id"] for p in THING_MODEL["properties"] if p.get("static") and "range" in p]
print("疑似混入时序的台账：", mixed or "无 —— PASS")

# %%
report = dict(命名=len(bad_name), 量程=len(bad_range), 出处=len(bad_ref), 台账分离=len(mixed))
print("=== 校验汇总 ===")
print(json.dumps(report, ensure_ascii=False))
print("结论：", "四查全部通过，物模型可提交评审" if sum(report.values()) == 0 else "存在问题，整改后复查")
'''

SCRIPTS_A[6] = r'''# -*- coding: utf-8 -*-
"""实训6：反控安全校验 —— 限幅与角色权限矩阵断言"""
import json

# %% [markdown]
# ## 任务背景
# 云端反控 = 高权限动作。下发前必须过两道闸：
# ① 参数限幅（set_feed_override ∈ [0,120]）② 角色权限（停机仅工程师可发）。
# 本实训用断言测试把安全逻辑钉死——测试不过，代码不上线。

# %%
def set_feed_override(rate):
    """限幅校验：越界直接拒绝"""
#@ANS 实现限幅校验：rate 必须为数字且在 [0,120]
    if not isinstance(rate, (int, float)) or not (0 <= rate <= 120):
#@END
        return {"ack": False, "reason": "rate out of range [0,120]"}
    return {"ack": True, "rate": rate}

PERMISSION = {  # 角色 -> 允许的服务
    "engineer": {"stop_machine", "set_feed_override", "query_tool_life"},
    "operator": {"set_feed_override", "query_tool_life"},
    "observer": set(),
}

def dispatch(role, service, params=None):
    if service not in PERMISSION.get(role, set()):
        return {"ack": False, "reason": f"role {role} denied {service}"}
    if service == "set_feed_override":
        return set_feed_override(params["rate"])
    return {"ack": True}

# %%
print("=== 限幅测试用例 ===")
cases = [(90, True), (0, True), (120, True), (200, False), (-5, False), ("90", False)]
all_pass = True
for rate, expect in cases:
    got = set_feed_override(rate)["ack"]
    tag = "PASS" if got == expect else "FAIL"
    all_pass &= (got == expect)
    print(f"set_feed_override({rate!r:>6}) -> ack={got} 期望={expect}  {tag}")

# %%
print("\n=== 角色权限矩阵测试 ===")
matrix = [("engineer", "stop_machine", True), ("operator", "stop_machine", False),
          ("observer", "stop_machine", False), ("observer", "query_tool_life", False),
          ("operator", "set_feed_override", True)]
for role, svc, expect in matrix:
    got = dispatch(role, svc, {"rate": 90})["ack"]
    tag = "PASS" if got == expect else "FAIL"
    all_pass &= (got == expect)
    print(f"{role:>9} 调用 {svc:<18} ack={got} 期望={expect}  {tag}")

print("\n=== 汇总 ===")
print("全部断言通过 —— 安全逻辑可上线" if all_pass else "存在 FAIL，禁止上线！")
print("安全三条纪律：权限 · 限幅 · 二次确认（二次确认属 UI 层，接口层由本测试守护）")
'''

SCRIPTS_A[7] = r'''# -*- coding: utf-8 -*-
"""实训7：告警逻辑仿真 —— 持续判别 + 迟滞清除的状态机"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

# %% [markdown]
# ## 任务背景
# 告警防抖三要素：① 持续 60s 才触发（12 点 × 5s）② 迟滞 5℃ 才清除
# ③ 量程前置过滤。本实训用合成序列覆盖三个教学点，画出告警三态时间线。

# %%
np.random.seed(7)
t = pd.date_range("2026-11-09 10:00:00", periods=240, freq="5s")
temp = 55 + np.random.normal(0, 0.8, 240)
temp[40:52] = 68.2                      # 短暂抖动 60s —— 验证防抖（不应触发）
temp[120:200] = 72 + np.random.normal(0, 0.5, 80)   # 持续超限 —— 应触发
temp[200:] = 63.5                       # 回落低于迟滞线 —— 应清除
s = pd.Series(temp, index=t, name="bearing_temp")

TRIG, HOLD, CLEAR, CLEAR_HOLD = 70.0, 12, 65.0, 60   # 70℃ / 12点=60s / 65℃ / 60点=5min
cnt = 0; clear_cnt = 0; events = []; state = "normal"
for ts, v in s.items():
    if state == "normal":
#@ANS 实现持续判别计数器：连续越限 ≥12 点（60s）才触发
        cnt = cnt + 1 if v >= TRIG else 0
#@END
        if cnt >= HOLD:
            events.append((ts, "TRIGGER")); state = "alarm"
    else:
        clear_cnt = clear_cnt + 1 if v < CLEAR else 0
        if clear_cnt >= CLEAR_HOLD:
            events.append((ts, "CLEAR")); state = "normal"

# %%
print("=== 告警事件时间线 ===")
for ts, ev in events:
    print(f"{ts}  {ev}")
trig = [e for e in events if e[1] == "TRIGGER"]
print(f"\n防抖验证：40~52 点的 68℃ 抖动未触发 -> {'PASS' if not any(e[1]=='TRIGGER' and e[0] < t[60] for e in trig) else 'FAIL'}")
print(f"触发验证：持续超限段触发 {len(trig)} 次 -> {'PASS' if len(trig) >= 1 else 'FAIL'}")

# %%
fig, ax = plt.subplots(figsize=(10.5, 4.2))
ax.plot(s.index, s.values, lw=1.2, color="#2563EB", label="轴承温度（5s 采样）")
ax.axhline(70, color="#EF4444", ls="--", lw=1.2, label="触发线 70℃")
ax.axhline(65, color="#F59E0B", ls="--", lw=1.2, label="迟滞清除线 65℃")
for ts, ev in events:
    y = 76 if ev == "TRIGGER" else 51
    ax.axvline(ts, color="#EF4444" if ev == "TRIGGER" else "#10B981", lw=1.6)
    ax.text(ts, y, ev, fontsize=9, ha="center",
            color="#EF4444" if ev == "TRIGGER" else "#047857", fontweight="bold")
ax.set_ylim(48, 80); ax.set_ylabel("℃")
ax.set_title("告警状态机仿真：防抖 / 触发 / 迟滞清除 三态验证", fontsize=12.5, fontweight="bold")
ax.legend(fontsize=9, loc="lower right"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots", "w07_alarm_sim.png"), dpi=140)
print("\n[图已保存] w07_alarm_sim.png")
'''

SCRIPTS_A[8] = r'''# -*- coding: utf-8 -*-
"""实训8：时序 SQL 工坊 —— DDL 校验 + SQLite 教学代理三查询"""
import os, re, sqlite3
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护"))
DATA = os.path.join(ROOT, "analysis", "output", "cleaned_5min.csv")

# %% [markdown]
# ## 任务背景
# 校验 tdengine_init.sql 的"列 ↔ 物模型属性"映射，再用 SQLite 教学代理
# 完成三条等价查询（机房环境把同样思路换成 TDengine INTERVAL 语法）。

# %%
sql_path = os.path.join(ROOT, "sql", "tdengine_init.sql")
ddl = open(sql_path, encoding="utf-8").read()
m = re.search(r"CREATE STABLE IF NOT EXISTS cnc_telemetry \((.*?)\)\s*TAGS", ddl, re.S)
#@ANS 用正则从 DDL 提取超级表列名
cols = re.findall(r"^\s*(\w+)\s", m.group(1), re.M) if m else []
#@END
print("=== ① DDL 校验：超级表列 ===")
print("列清单：", [c for c in cols if c != "ts"])
expect = {"spindle_speed", "vibration", "bearing_temp", "motor_current", "feed_rate", "status"}
print("与物模型属性对应：", "PASS" if expect <= set(cols) else "FAIL")

# %%
print("\n=== ② SQLite 教学代理：建表导入（5min 聚合数据） ===")
df = pd.read_csv(DATA, parse_dates=["ts"])
df = df[df["vib_mean"] > 0].copy()
df.insert(0, "device", "CNC-02")     # cleaned_5min 为单设备表，补设备标签列
conn = sqlite3.connect(":memory:")
df.to_sql("cnc_telemetry", conn, index=False, if_exists="replace")
print(f"导入 {len(df)} 行（device/vib_mean/temp_mean/ts）")

# %%
print("\n=== ③ 查询一：每 30 分钟振动降采样均值（对照 TDengine INTERVAL(30m)） ===")
q1 = """SELECT strftime('%Y-%m-%d %H:%M', ts, 'start of day') d,
       (strftime('%H', ts)*2 + strftime('%M', ts)/30) halfhour,
       AVG(vib_mean) vib_mean
       FROM cnc_telemetry WHERE device='CNC-02' GROUP BY d, halfhour ORDER BY d, halfhour LIMIT 6"""
r1 = pd.read_sql(q1, conn)
print(r1.round(3).to_string(index=False))

# %%
print("\n=== ④ 查询二：退化窗口每小时均值对照 ===")
q2 = """SELECT CASE WHEN ts < '2026-11-06' THEN '正常期' ELSE '退化期' END phase,
       AVG(vib_mean) vib, AVG(temp_mean) temp, COUNT(*) n
       FROM cnc_telemetry WHERE device='CNC-02' AND vib_mean>0 GROUP BY phase"""
r2 = pd.read_sql(q2, conn)
print(r2.round(3).to_string(index=False))
print("\n=== ⑤ 查询三：超限筛查（与告警口径一致 vib>2.8） ===")
q3 = "SELECT ts, vib_mean FROM cnc_telemetry WHERE vib_mean > 2.8 ORDER BY ts DESC LIMIT 5"
r3 = pd.read_sql(q3, conn)
print(r3.round(3).to_string(index=False) if not r3.empty else "（5min 均值未过 2.8，瞬时值筛查见第 7 周告警）")
conn.close()
'''
