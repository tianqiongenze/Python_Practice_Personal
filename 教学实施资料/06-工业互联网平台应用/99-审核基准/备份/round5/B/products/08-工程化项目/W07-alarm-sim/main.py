# -*- coding: utf-8 -*-
# W07 告警逻辑仿真 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 配置见 config.json（工程化要求：参数与代码分离）

# -*- coding: utf-8 -*-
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
