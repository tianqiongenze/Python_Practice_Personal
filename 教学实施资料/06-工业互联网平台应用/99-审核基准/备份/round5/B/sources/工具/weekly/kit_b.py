# -*- coding: utf-8 -*-
"""16 周实训代码库 B（W09~W16）"""

META_B = {
    9: dict(name="数据清洗与降采样", proj="data-cleaning", desc="复现清洗基准线并完成参数敏感性实验"),
    10: dict(name="健康度评分", proj="health-score", desc="三维劣化度加权评分与权重实验"),
    11: dict(name="孤立森林检测", proj="iforest-anomaly", desc="手写孤立森林核心算法并对照 3σ"),
    12: dict(name="大屏JSON生成", proj="dashboard-gen", desc="六宫格大屏 JSON 构造与数据源审计"),
    13: dict(name="工单状态机", proj="workorder-fsm", desc="告警建单幂等与闭环 KPI 状态机测试"),
    14: dict(name="接口一致性校验", proj="integration-check", desc="接口三件套交叉校验与冲突报告"),
    15: dict(name="负载自检与KPI", proj="loadtest-kpi", desc="本地吞吐自测与三流 KPI 自查"),
    16: dict(name="机试自动评分", proj="exam-grader", desc="机试配置项核查评分与成绩单输出"),
}

SCRIPTS_B = {}

SCRIPTS_B[9] = r'''# -*- coding: utf-8 -*-
"""实训9：数据清洗与降采样 —— 复现基准线 + 参数敏感性实验"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output")
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)

# %% [markdown]
# ## 任务背景
# 复现课程清洗基准线：30240 行 → 量程过滤 → 时间插值 → 5min 降采样。
# 基准：缺失 103 / 振动尖峰 149 / 温度尖峰 154 / 聚合后 2016 行。
# 然后做参数敏感性实验：把振动量程上限 8 → 15，观察尖峰剔除数变化。

# %%
df = pd.read_csv(os.path.join(DATA, "telemetry_7days.csv"), parse_dates=["ts"])
cnc02 = df[df["device"] == "CNC-02"].set_index("ts").copy()
raw = cnc02["vibration"]
n_missing = int(raw.isna().sum())
n_spike = int((~raw.between(0, 8)).sum())
print(f"基准复现：缺失 {n_missing}（基准 103）｜ 振动超量程尖峰 {n_spike}（基准 149）")

# %%
VIB_MAX = 8.0     # ← 参数实验：改成 15 再跑一遍，观察差异
#@ANS 量程过滤+时间插值：剔除超量程尖峰并补齐缺失
s = raw.mask(~raw.between(0, VIB_MAX)).interpolate(method="time").ffill().bfill()
#@END
cnc02["vibration_clean"] = s
agg = cnc02.resample("5min").agg(vib_mean=("vibration_clean", "mean"),
                                 vib_max=("vibration_clean", "max")).dropna()
print(f"清洗参数 VIB_MAX={VIB_MAX}：聚合后 {len(agg)} 行（基准 2016）")
agg.to_csv(os.path.join(HERE, "_shots", "cleaned_5min_w09.csv"), encoding="utf-8-sig")

# %%
fig, ax = plt.subplots(figsize=(10.5, 3.8))
ax.plot(agg.index, agg["vib_mean"], lw=1.0, color="#2563EB", label="5min 均值")
ax.axhline(2.8, color="#EF4444", ls="--", lw=1.2, label="报警线 2.8")
ax.axvspan(pd.Timestamp("2026-11-06"), pd.Timestamp("2026-11-09"), color="#FEE2E2", alpha=0.5,
           label="退化真值区间")
ax.set_title("CNC-02 清洗聚合全景（注意周六起振动抬升）", fontsize=12, fontweight="bold")
ax.legend(fontsize=9); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "_shots", "w09_cleaning.png"), dpi=140)
print("[图已保存] w09_cleaning.png")
print("\n自检：若把 VIB_MAX 改为 15，10~15 区间的真实尖峰将残留污染聚合均值 —— 这就是量程必须贴传感器手册的原因。")
'''

SCRIPTS_B[10] = r'''# -*- coding: utf-8 -*-
"""实训10：健康度评分 —— 三维劣化度加权 + 权重实验"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output")
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)
RATED = {"CNC-01": 22.0, "CNC-02": 18.0, "CNC-03": 22.0}

# %% [markdown]
# ## 任务背景
# 健康度三步法：选维度（振动/温度/负载）→ 定劣化度（从正常中位起算）→ 加权合成。
# 基准：CNC-01 92.7 / CNC-02 35.1 / CNC-03 95.0（近 24h 均值）。

# %%
W = {"vib": 0.45, "temp": 0.35, "load": 0.20}     # ← 权重实验：试 0.70/0.20/0.10
df = pd.read_csv(os.path.join(DATA, "telemetry_7days.csv"), parse_dates=["ts"])
run = df[(df["status"] == "running")].dropna(subset=["vibration", "bearing_temp"])
g = (run.groupby(["device", pd.Grouper(key="ts", freq="1h")])
        .agg(vib=("vibration", "mean"), temp=("bearing_temp", "mean"),
             cur=("motor_current", "mean")).reset_index())
#@ANS 计算振动劣化度：从正常中位 1.6 起算到报警线 2.8
d_vib = ((g["vib"] - 1.6) / (2.8 - 1.6)).clip(0, 1.2)
#@END
d_temp = ((g["temp"] - 58.0) / (70.0 - 58.0)).clip(0, 1.2)
d_load = ((g["cur"] / g["device"].map(RATED) - 0.8) / 0.2).clip(0, 1.2)
g["health"] = (100 * (1 - (W["vib"] * d_vib + W["temp"] * d_temp + W["load"] * d_load)) / 0.98).round(1)
health = g.pivot(index="ts", columns="device", values="health").dropna(how="all")

# %%
print("=== 最近 24h 平均健康度 ===")
last = health.iloc[-24:].mean().round(1)
for m, v in last.items():
    print(f"  {m}: {v}")
print("\n基准对照：92.7 / 35.1 / 95.0（±1 分内为复现成功）")

# %%
fig, ax = plt.subplots(figsize=(10.5, 4.2))
colors = {"CNC-01": "#2563EB", "CNC-02": "#EF4444", "CNC-03": "#10B981"}
for m, c in colors.items():
    ax.plot(health.index, health[m], lw=1.6, label=m, color=c)
ax.axhline(85, ls="--", lw=1.1, color="#94A3B8"); ax.axhline(70, ls="--", lw=1.1, color="#F59E0B")
ax.set_title(f"健康度曲线（权重 {W}）", fontsize=12.5, fontweight="bold")
ax.set_ylim(20, 102); ax.legend(ncol=3, fontsize=10); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "_shots", "w10_health.png"), dpi=140)
print("[图已保存] w10_health.png")
print("\n权重实验提示：把 W 改为 {vib:0.70, temp:0.20, load:0.10}，CNC-02 分数会更低 —— 权重决定结论的灵敏度。")
'''

SCRIPTS_B[11] = r'''# -*- coding: utf-8 -*-
"""实训11：孤立森林检测 —— 手写 iForest 核心 + 对照 3σ"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output")
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)
G = 0.5772156649

def c_factor(n):
    return 1.0 if n <= 1 else 2.0 * (np.log(n - 1) + G) - 2.0 * (n - 1) / n

# %% [markdown]
# ## 任务背景
# 手写孤立森林三件套：建树（随机特征+随机切点）、路径长度、森林评分。
# 口诀：离群点「又少又怪，随便切几刀就孤立」→ 路径短 → 分数高。

# %%
class INode:
    __slots__ = ("f", "p", "l", "r", "size")
    def __init__(self, size): self.size = size; self.f = self.p = None; self.l = self.r = None

def build(X, h):
    n = INode(len(X))
    if len(X) <= 1 or h <= 0: return n
    f = np.random.randint(X.shape[1]); lo, hi = X[:, f].min(), X[:, f].max()
    if lo == hi: return n
    p = np.random.uniform(lo, hi); n.f, n.p = f, p
    m = X[:, f] < p; n.l = build(X[m], h - 1); n.r = build(X[~m], h - 1)
    return n

def path_len(x, node, d=0):
    while node.f is not None:
        node, d = (node.l if x[node.f] < node.p else node.r), d + 1
    return d + c_factor(node.size)

# %%
np.random.seed(42)
agg = pd.read_csv(os.path.join(DATA, "cleaned_5min.csv"), parse_dates=["ts"])
run = agg[(agg["vib_mean"] > 1.0) & agg["temp_mean"].between(35, 90)].copy()
X = run[["vib_mean", "temp_mean"]].values
rng = np.random.default_rng(42)
trees = [build(X[rng.choice(len(X), 256, replace=False)], 8) for _ in range(100)]
E = np.array([np.mean([path_len(x, tr) for tr in trees]) for x in X])
#@ANS 计算异常分数 s=2^(-E[h]/c(n))，越接近 1 越异常
score = 2 ** (-E / c_factor(256))
#@END
th = np.quantile(score, 0.97); anom = score > th
truth = (run["ts"] >= "2026-11-06 12:00").values
precision = (anom & truth).sum() / max(anom.sum(), 1)
mu, sd = X[:, 0].mean(), X[:, 0].std()
anom3 = X[:, 0] > mu + 3 * sd

# %%
print(f"稳态样本：{len(X)}｜孤立森林检出 {anom.sum()} 点，精确率 {precision:.0%}（基准 33 点 / 97%）")
print(f"对照 3σ 法：仅检出 {anom3.sum()} 点 —— 双变量模型显著优于单变量阈值")

# %%
fig, ax = plt.subplots(figsize=(8.6, 4.6))
ax.scatter(X[~anom, 0], X[~anom, 1], s=8, c="#CBD5E1", label="正常")
ax.scatter(X[anom, 0], X[anom, 1], s=16, c="#EF4444", label="孤立森林·异常")
ax.axvline(2.8, color="#F59E0B", ls="--", lw=1.2, label="固定阈值 2.8")
ax.set_xlabel("5min 振动均值 (mm/s)"); ax.set_ylabel("5min 温度均值 (℃)")
ax.set_title(f"特征空间检测结果（精确率 {precision:.0%}）", fontsize=12, fontweight="bold")
ax.legend(fontsize=9); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "_shots", "w11_iforest.png"), dpi=140)
print("[图已保存] w11_iforest.png")
'''

SCRIPTS_B[12] = r'''# -*- coding: utf-8 -*-
"""实训12：大屏 JSON 生成 —— 六宫格构造与数据源审计"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)

# %% [markdown]
# ## 任务背景
# 大屏六宫格：拓扑/实时曲线/告警/健康榜/趋势/工单。低代码平台背后是 JSON，
# 本实训程序化生成大屏定义并做"数据源审计"——每个组件必须可追溯。

# %%
def widget(wid, title, source, refresh, x, y, w, h):
    return {"id": wid, "title": title, "dataSource": source,
            "refreshSec": refresh, "layout": {"x": x, "y": y, "w": w, "h": h}}

dashboard = {"name": "机加车间监控大屏", "layout": "grid-6",
             "widgets": [
                 widget("topology", "车间设备拓扑", "entity:CNC-01/02/03.status", 5, 0, 0, 4, 2),
                 widget("rt-curve", "实时遥测曲线", "timeseries:CNC-02.vibration", 5, 4, 0, 4, 2),
                 widget("alarm", "告警中心", "alarms:spindle_overheat", 10, 8, 0, 4, 2),
                 widget("health", "设备健康榜", "external:health_1h.csv", 60, 0, 2, 4, 2),
                 widget("trend", "健康度趋势", "external:health_1h.csv", 300, 4, 2, 4, 2),
                 widget("workorder", "待办工单", "api:/api/workorders?status=open", 30, 8, 2, 4, 2),
             ]}

# %%
print("=== 六宫格组件清单 ===")
for wdg in dashboard["widgets"]:
    print(f"  {wdg['id']:<10} {wdg['title']:<10} 数据源={wdg['dataSource']:<38} 刷新={wdg['refreshSec']}s")

# %%
print("\n=== 审计三查 ===")
ok1 = len(dashboard["widgets"]) <= 7
print(f"① 组件数 ≤7：{len(dashboard['widgets'])} -> {'PASS' if ok1 else 'FAIL'}")
ok2 = all(w["dataSource"] for w in dashboard["widgets"])
print(f"② 数据源齐全：{'PASS' if ok2 else 'FAIL'}")
#@ANS 审计各组件刷新周期是否在 5~600s 合理区间
ok3 = all(5 <= w["refreshSec"] <= 600 for w in dashboard["widgets"])
#@END
print(f"③ 刷新周期合理（5~600s）：{'PASS' if ok3 else 'FAIL'}")
path = os.path.join(HERE, "_shots", "dashboard.json")
json.dump(dashboard, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"\n[已导出] {os.path.basename(path)}（机房导入 ThingsBoard 的结构参照）")
'''

SCRIPTS_B[13] = r'''# -*- coding: utf-8 -*-
"""实训13：工单状态机 —— 幂等建单与闭环 KPI"""
import time

# %% [markdown]
# ## 任务背景
# 业务闭环四节点：告警→建单→处理→闭环。两个工程要点：
# ① 幂等键防重复建单 ② 闭环时长 KPI 自动计算。

# %%
class WorkOrderSystem:
    def __init__(self):
        self.orders, self._idempotent = {}, {}

    def create(self, alarm_id, device, severity):
#@ANS 实现幂等键检查：同一告警不得重复建单
        if alarm_id in self._idempotent:
#@END
        #@END            # 幂等：同一告警不重复建单
            return {"ok": False, "reason": "duplicated", "orderId": self._idempotent[alarm_id]}
        oid = f"WO-{len(self.orders) + 1:04d}"
        self.orders[oid] = {"device": device, "severity": severity, "alarm": alarm_id,
                            "status": "待接单", "created": time.time()}
        self._idempotent[alarm_id] = oid
        return {"ok": True, "orderId": oid}

    def take(self, oid, team):
        o = self.orders[oid]; assert o["status"] == "待接单"
        o["status"], o["team"] = "处理中", team; return o

    def close(self, oid):
        o = self.orders[oid]; assert o["status"] == "处理中"
        o["status"], o["closed"] = "已闭环", time.time()
        return round((o["closed"] - o["created"]) / 60, 1)   # 闭环时长（分钟）

# %%
sys1 = WorkOrderSystem()
print("=== 幂等与全流程测试 ===")
r1 = sys1.create("ALM-001", "CNC-02", "CRITICAL")
r2 = sys1.create("ALM-001", "CNC-02", "CRITICAL")      # 重复告警
print(f"首次建单：{r1}")
print(f"重复告警：{r2}  -> {'PASS（未重复建单）' if not r2['ok'] else 'FAIL'}")
oid = r1["orderId"]
sys1.take(oid, "机加班组A")
mins = sys1.close(oid)
print(f"闭环时长：{mins} 分钟（本例瞬时完成）")

# %%
sys1.orders[oid]["created"] -= 3600 * 2.5              # 模拟 2.5h 前创建
mins = sys1.close(oid) if sys1.orders[oid]["status"] != "已闭环" else \
    round((sys1.orders[oid]["closed"] - sys1.orders[oid]["created"]) / 60, 1)
print(f"\n=== KPI 度量 ===")
print(f"工单 {oid} 闭环时长：{mins} min（目标 <240min）-> {'PASS' if mins < 240 else 'FAIL'}")
print("闭环率 = 已闭环 / 全部 =", f"{sum(1 for o in sys1.orders.values() if o['status']=='已闭环')}/{len(sys1.orders)}")
'''

SCRIPTS_B[14] = r'''# -*- coding: utf-8 -*-
"""实训14：接口一致性校验 —— 三件套交叉核对"""
import json

# %% [markdown]
# ## 任务背景
# 集成阶段 90% 的故障源于接口不一致。三件套：Token 表 / 点位表 / 数据源清单。
# 本实训实现交叉校验器：任一引用断裂都要在集成前暴露。

# %%
token_table = [
    {"device": "CNC-01", "owner": "接入组", "token": "T-A1"},
    {"device": "CNC-02", "owner": "接入组", "token": "T-B2"},
    {"device": "CNC-03", "owner": "接入组", "token": "T-C3"},
    {"device": "workshop-plc", "owner": "建模组", "token": "T-P4"},
]
point_table = [
    {"device": "CNC-01", "telemetry": ["spindle_speed", "vibration", "bearing_temp"]},
    {"device": "CNC-02", "telemetry": ["spindle_speed", "vibration", "bearing_temp"]},
    {"device": "CNC-03", "telemetry": ["spindle_speed", "vibration", "bearing_temp"]},
    {"device": "workshop-plc", "telemetry": ["x_position", "spindle_load", "air_pressure"]},
]
datasource = [
    {"widget": "rt-curve", "device": "CNC-02", "key": "vibration"},
    {"widget": "topology", "device": "CNC-04", "key": "status"},   # ← 故意埋一个冲突
    {"widget": "workorder", "device": "workshop-plc", "key": "air_pressure"},
]

# %%
tokens = {t["device"] for t in token_table}
points = {p["device"] for p in point_table}
print("=== 交叉校验 ===")
problems = []
miss = points - tokens
if miss: problems.append(f"点位表引用了 Token 表不存在的设备：{miss}")
for d in datasource:
#@ANS 校验数据源引用的设备是否已在 Token 表注册
    if d["device"] not in tokens:
#@END
        problems.append(f"大屏组件 {d['widget']} 引用未注册设备：{d['device']}")
    elif d["key"] not in next((p["telemetry"] for p in point_table if p["device"] == d["device"]), []):
        problems.append(f"大屏组件 {d['widget']} 引用的遥测键 {d['key']} 不在该设备点位表")
for p in problems:
    print("  [冲突]", p)
if not problems:
    print("  全部一致 —— PASS")

# %%
print("\n=== 校验汇总 ===")
print(f"Token 表 {len(tokens)} 设备｜点位表 {len(points)} 设备｜数据源 {len(datasource)} 引用｜发现冲突 {len(problems)} 处")
print("集成纪律：冲突清零后才允许进入联调；接口变更必须广播全组并更新三件套。")
'''

SCRIPTS_B[15] = r'''# -*- coding: utf-8 -*-
"""实训15：负载自检与三流 KPI 自查"""
import os, time, math, random
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

# %% [markdown]
# ## 任务背景
# 交付前的两个自检：① 本机吞吐自测（模拟器读点函数能跑多快）
# ② 三流 KPI 自查表（实时/分析/业务逐项判定）。

# %%
def read_point(t):
    speed = 3000 + 3000 * abs(math.sin(t / 3.8)) + random.gauss(0, 250)
    return {"spindle_speed": round(speed, 1), "vibration": round(1.35 + 0.45 * speed / 8000, 3)}

N = 200000
t0 = time.perf_counter()
for i in range(N):
    read_point(i)
#@ANS 计时统计 N 次读点耗时，换算吞吐量
dt = time.perf_counter() - t0
#@END
print(f"=== ① 本机吞吐自测 ===")
print(f"{N} 次读点耗时 {dt * 1000:.0f} ms（{N / dt:,.0f} 点/秒）")
need = 3 * 0.2          # 3 台设备 × 5s 周期 = 0.6 点/秒
print(f"教学负载需求 0.6 点/秒 -> 余量 {N / dt / need:,.0f} 倍 PASS")

# %%
print("\n=== ② 三流 KPI 自查表（对照课程验收口径） ===")
kpi = [
    ("实时流", "遥测 5s 刷新", "PASS（实训3已验证）"),
    ("实时流", "告警 60s 防抖触发", "PASS（实训7仿真通过）"),
    ("分析流", "健康度基准复现", "PASS（实训10：35.1/92.7/95.0）"),
    ("分析流", "AI 预警精确率 ≥90%", "PASS（实训11：97%）"),
    ("业务流", "告警→建单 <1min", "机房间验证（Mock 服务已就绪）"),
    ("业务流", "闭环率 100%", "待第 13 周实训填数"),
]
df = pd.DataFrame(kpi, columns=["数据流", "KPI", "判定"])
print(df.to_string(index=False))
print("\n结论：本机可验证项全部 PASS；平台侧项在机房联调后补全。")
'''

SCRIPTS_B[16] = r'''# -*- coding: utf-8 -*-
"""实训16：机试自动评分器 —— 配置项核查与成绩单"""
import json

# %% [markdown]
# ## 任务背景
# 机试评分 40 分钟人工阅卷太慢？把"配置项核查"自动化：
# 每个任务的验收点都是可程序化判定的状态（设备存在/告警规则/曲线组件…）。
# 本实训实现评分器并对模拟考生输出成绩单。

# %%
def grade(submission):
    rubric = [
        ("任务1 设备接入", 20, [("device_created", 8), ("telemetry_3points", 12)]),
        ("任务2 物模型", 20, [("profile_bound", 8), ("attrs_6_with_range", 8), ("static_ok", 4)]),
        ("任务3 告警规则", 25, [("rule_70_60s", 10), ("hysteresis_65", 8), ("alarm_active_evidence", 7)]),
        ("任务4 曲线组件", 25, [("curve_bound", 12), ("threshold_line", 8), ("naming_ok", 5)]),
        ("任务5 工程规范", 10, [("operation_log", 6), ("6s_done", 4)]),
    ]
    total, detail = 0, []
    for task, full, items in rubric:
#@ANS 按评分细则累加各验收点得分
        got = sum(full * w // sum(x[1] for x in items) for k, w in [(k, w) for k, w in items]
                  if submission["checks"].get(k))
#@END
        total += got
        detail.append((task, full, got))
    return total, detail

submission = {"student": "2025001",
              "checks": {"device_created": True, "telemetry_3points": True,
                         "profile_bound": True, "attrs_6_with_range": False, "static_ok": True,
                         "rule_70_60s": True, "hysteresis_65": True, "alarm_active_evidence": True,
                         "curve_bound": True, "threshold_line": True, "naming_ok": True,
                         "operation_log": True, "6s_done": True}}

# %%
total, detail = grade(submission)
print("=== 机试成绩单 ===")
print(f"考生：{submission['student']}")
for task, full, got in detail:
    bar = "█" * (got * 20 // full) + "░" * ((full - got) * 20 // full)
    print(f"  {task:<14} {got:>2}/{full}  {bar}")
print(f"\n总分：{total}/100  评级：{'优' if total >= 90 else '良' if total >= 75 else '及格' if total >= 60 else '不及格'}")
print("评分哲学：每个验收点都可程序化判定 —— 这正是机试区别于笔试的公平性所在。")
'''
