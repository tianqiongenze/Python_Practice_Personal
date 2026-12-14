# -*- coding: utf-8 -*-
"""
实训 9-1：工业时序数据清洗与聚合（贯穿项目·数据分析子系统 第一步）
================================================================
对应课程：第 9 周「工业大数据清洗与统计聚合」
输入：output/telemetry_7days.csv（第 8 周已入库模拟数据）
输出：output/cleaned_5min.csv + 图 output/fig-01-cleaning.png
要点：缺失值插值 → 3σ 离群点剔除 → 5 分钟滚动窗口降采样聚合
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")

# ---------- 1. 读取与初检 ----------
df = pd.read_csv(os.path.join(OUT, "telemetry_7days.csv"), parse_dates=["ts"])
cnc02 = df[df["device"] == "CNC-02"].set_index("ts").copy()
col = "vibration"
raw = cnc02[col]

print("清洗前缺失数：", raw.isna().sum())
print("量程外尖峰数：", (~raw.between(0, 8)).sum())

# ---------- 2. 量程过滤：物理不可能的值 = 传感器故障（工业清洗第一原则） ----------
RANGE = {"vibration": (0, 8), "bearing_temp": (30, 90)}

def clean_series(raw, col):
    s = raw.copy()
    bad = ~s.between(*RANGE[col])
    print(f"  {col}: 量程外尖峰 {bad.sum()} 个 → 剔除并插值")
    return s.mask(bad).interpolate(method="time").ffill().bfill()

print("量程清洗：")
cnc02["vibration_clean"] = clean_series(raw, "vibration")
cnc02["temp_clean"] = clean_series(cnc02["bearing_temp"], "bearing_temp")
print("提示：统计 3σ 在此不用于清洗——真实退化信号(vib↑)会被误删，3σ 留给第 11 周做检测方法")

# ---------- 3. 降采样：5 分钟均值聚合（时序库连续查询同款逻辑） ----------
agg = cnc02.resample("5min").agg(
    vib_mean=("vibration_clean", "mean"),
    vib_max=("vibration_clean", "max"),
    temp_mean=("temp_clean", "mean"),
)
agg = agg.dropna()
agg.to_csv(os.path.join(OUT, "cleaned_5min.csv"), encoding="utf-8-sig")
print("聚合后行数：", len(agg))

# ---------- 5. 可视化 ----------
fig, axes = plt.subplots(2, 1, figsize=(11, 6.4), sharex=True)
day = agg.loc["2026-11-02":"2026-11-03"]     # 截取第 1 天展示细节
axes[0].plot(day.index, raw.reindex(day.index), ".", ms=2.5, color="#94A3B8",
             label="原始（含缺失/尖峰）")
axes[0].plot(day.index, day["vib_mean"], "-", color="#2563EB", lw=1.6,
             label="清洗+5min聚合后")
axes[0].axhline(2.8, color="#EF4444", ls="--", lw=1.4, label="ISO 10816 报警阈值 2.8 mm/s")
axes[0].set_ylabel("主轴振动 (mm/s)")
axes[0].set_title("CNC-02 主轴振动：清洗前 → 清洗聚合后（第 1 天 24h）", fontsize=12.5,
                  fontweight="bold")
axes[0].legend(fontsize=9, loc="upper right")
axes[0].grid(alpha=0.3)

axes[1].plot(agg.index, agg["vib_mean"], color="#2563EB", lw=1.1, label="5min 均值")
axes[1].plot(agg.index, agg["vib_max"], color="#F59E0B", lw=0.7, alpha=0.8, label="5min 最大值")
axes[1].axhline(2.8, color="#EF4444", ls="--", lw=1.4)
axes[1].axvspan(pd.Timestamp("2026-11-07"), pd.Timestamp("2026-11-09"),
                color="#FEE2E2", alpha=0.5, label="退化发生区间（真值）")
axes[1].set_ylabel("主轴振动 (mm/s)")
axes[1].set_xlabel("日期")
axes[1].set_title("CNC-02 全 7 天 5 分钟聚合曲线（注意周六起振动趋势抬升）",
                  fontsize=12.5, fontweight="bold")
axes[1].legend(fontsize=9, loc="upper left")
axes[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig-01-cleaning.png"), dpi=150, bbox_inches="tight")
print("图已保存：fig-01-cleaning.png")
