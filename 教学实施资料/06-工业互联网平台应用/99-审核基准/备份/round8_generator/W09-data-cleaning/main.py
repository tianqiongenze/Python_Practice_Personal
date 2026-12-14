# -*- coding: utf-8 -*-
# W09 数据清洗与降采样 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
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
"""实训9：数据清洗与降采样 —— 复现基准线 + 参数敏感性实验"""
import os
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
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(
    HERE, "..", "..", "01-贯穿项目工程-数控机加车间预测性维护", "analysis", "output"
)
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
VIB_MAX = PARAMS[
    "vib_max"
]  # ← 参数实验：改 config.json 的 vib_max 为 15 再跑，观察差异
# @ANS 量程过滤+时间插值：剔除超量程尖峰并补齐缺失
s = raw.mask(~raw.between(0, VIB_MAX)).interpolate(method="time").ffill().bfill()
# @END
cnc02["vibration_clean"] = s
agg = (
    cnc02.resample("5min")
    .agg(vib_mean=("vibration_clean", "mean"), vib_max=("vibration_clean", "max"))
    .dropna()
)
print(f"清洗参数 VIB_MAX={VIB_MAX}：聚合后 {len(agg)} 行（基准 2016）")
agg.to_csv(os.path.join(HERE, "_shots", "cleaned_5min_w09.csv"), encoding="utf-8-sig")

# %%
fig, ax = plt.subplots(figsize=(10.5, 3.8))
ax.plot(agg.index, agg["vib_mean"], lw=1.0, color="#2563EB", label="5min 均值")
ax.axhline(2.8, color="#EF4444", ls="--", lw=1.2, label="报警线 2.8")
ax.axvspan(
    pd.Timestamp("2026-11-06"),
    pd.Timestamp("2026-11-09"),
    color="#FEE2E2",
    alpha=0.5,
    label="退化真值区间",
)
ax.set_title(
    "CNC-02 清洗聚合全景（注意周六起振动抬升）", fontsize=12, fontweight="bold"
)
ax.legend(fontsize=9)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "_shots", "w09_cleaning.png"), dpi=140)
print("[图已保存] w09_cleaning.png")
print(
    "\n自检：若把 VIB_MAX 改为 15，10~15 区间的真实尖峰将残留污染聚合均值 —— 这就是量程必须贴传感器手册的原因。"
)
