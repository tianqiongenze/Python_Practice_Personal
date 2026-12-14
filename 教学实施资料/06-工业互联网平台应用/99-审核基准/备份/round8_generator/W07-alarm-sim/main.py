# -*- coding: utf-8 -*-
# W07 告警逻辑仿真 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json
import os

with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
"""实训7：告警逻辑仿真 —— 持续判别 + 迟滞清除的状态机"""
import os
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei",
    "Noto Sans CJK SC",
    "PingFang SC",
    "SimHei",
    "Arial Unicode MS",
]
plt.rcParams["axes.unicode_minus"] = False

# %% [markdown]
# ## 任务背景
# 告警防抖三要素：① 持续 60s 才触发（12 点 × 5s）② 迟滞 5℃ 才清除
# ③ 量程前置过滤。本实训用合成序列覆盖三个教学点，画出告警三态时间线。

# %%
np.random.seed(7)
t = pd.date_range("2026-11-09 10:00:00", periods=240, freq="5s")
temp = 55 + np.random.normal(0, 0.8, 240)
temp[40:51] = (
    71.5  # TC-01 防抖：越限 71.5℃ 共 11 点(55s<60s)后边界内回落，计数器达 11 即清零（覆盖防抖分支，不应触发）
)
temp[120:200] = 72 + np.random.normal(0, 0.5, 80)  # 持续超限 —— 应触发
temp[200:] = 63.5  # 回落低于迟滞线 —— 应清除
s = pd.Series(temp, index=t, name="bearing_temp")

TRIG, HOLD, CLEAR, CLEAR_HOLD = (
    PARAMS["trig"],
    PARAMS["hold"],
    PARAMS["clear"],
    PARAMS["clear_hold"],
)  # 70℃ / 12点=60s / 65℃ / 60点=5min（config.json）
cnt = 0
clear_cnt = 0
events = []
state = "normal"
for ts, v in s.items():
    if state == "normal":
        # @ANS 实现持续判别计数器：连续越限 ≥12 点（60s）才触发
        cnt = cnt + 1 if v >= TRIG else 0
        # @END
        if cnt >= HOLD:
            events.append((ts, "TRIGGER"))
            state = "alarm"
    else:
        clear_cnt = clear_cnt + 1 if v < CLEAR else 0
        if clear_cnt >= CLEAR_HOLD:
            events.append((ts, "CLEAR"))
            state = "normal"

# %%
print("=== 告警事件时间线 ===")
for ts, ev in events:
    print(f"{ts}  {ev}")
trig = [e for e in events if e[1] == "TRIGGER"]
print(
    f"\n防抖验证：40~51 点 71.5℃ 越限 11 点(55s<60s)边界内回落未触发 -> {'PASS' if not any(e[1] == 'TRIGGER' and e[0] < t[60] for e in trig) else 'FAIL'}"
)
print(
    f"触发验证：持续超限段触发 {len(trig)} 次 -> {'PASS' if len(trig) >= 1 else 'FAIL'}"
)

# %%
fig, ax = plt.subplots(figsize=(10.5, 4.2))
ax.plot(s.index, s.values, lw=1.2, color="#2563EB", label="轴承温度（5s 采样）")
ax.axhline(70, color="#EF4444", ls="--", lw=1.2, label="触发线 70℃")
ax.axhline(65, color="#F59E0B", ls="--", lw=1.2, label="迟滞清除线 65℃")
for ts, ev in events:
    y = 76 if ev == "TRIGGER" else 51
    ax.axvline(ts, color="#EF4444" if ev == "TRIGGER" else "#10B981", lw=1.6)
    ax.text(
        ts,
        y,
        ev,
        fontsize=9,
        ha="center",
        color="#EF4444" if ev == "TRIGGER" else "#047857",
        fontweight="bold",
    )
ax.set_ylim(48, 80)
ax.set_ylabel("℃")
ax.set_title(
    "告警状态机仿真：防抖 / 触发 / 迟滞清除 三态验证", fontsize=12.5, fontweight="bold"
)
ax.legend(fontsize=9, loc="lower right")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "_shots", "w07_alarm_sim.png"
    ),
    dpi=140,
)
print("\n[图已保存] w07_alarm_sim.png")
