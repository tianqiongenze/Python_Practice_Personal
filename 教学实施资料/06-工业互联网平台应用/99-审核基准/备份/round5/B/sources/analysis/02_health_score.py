# -*- coding: utf-8 -*-
"""
实训 10-1：设备健康度综合评分（贯穿项目·数据分析子系统 第二步）
================================================================
对应课程：第 10 周「工业设备运行健康度评估与趋势预测基础」
思路：对振动/温度/负载三个维度分别计算"相对报警阈值的劣化度"，
      加权合成 0~100 健康分（≥85 良好 / 70~85 关注 / <70 检修）
输出：output/health_1h.csv + 图 output/fig-02-health.png
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")

df = pd.read_csv(os.path.join(OUT, "telemetry_7days.csv"), parse_dates=["ts"])
df = df.dropna(subset=["vibration", "bearing_temp"])

W = {"vib": 0.45, "temp": 0.35, "load": 0.20}        # 教学权重（工程中由 FMEA 定）
RATED = {"CNC-01": 22.0, "CNC-02": 18.0, "CNC-03": 22.0}

# ---- 1h 窗口"运行态"均值（先聚合、后评分，向量化计算） ----
run = df[df["status"] == "running"]
g = (run.groupby(["device", pd.Grouper(key="ts", freq="1h")])
        .agg(vib=("vibration", "mean"),
             temp=("bearing_temp", "mean"),
             cur=("motor_current", "mean"))
        .reset_index())

# ---- 劣化度 d∈[0,1.2]：从"正常工况中位水平"起算，越接近报警线越劣化 ----
d_vib = ((g["vib"] - 1.6) / (2.8 - 1.6)).clip(0, 1.2)
d_temp = ((g["temp"] - 58.0) / (70.0 - 58.0)).clip(0, 1.2)
d_load = ((g["cur"] / g["device"].map(RATED) - 0.8) / 0.2).clip(0, 1.2)
deg = W["vib"] * d_vib + W["temp"] * d_temp + W["load"] * d_load
g["health"] = (100 * (1 - deg) / 0.98).round(1)

health = g.pivot(index="ts", columns="device", values="health").dropna(how="all")
health.to_csv(os.path.join(OUT, "health_1h.csv"), encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(11.5, 5.2))
colors = {"CNC-01": "#2563EB", "CNC-02": "#EF4444", "CNC-03": "#10B981"}
for m in colors:
    ax.plot(health.index, health[m], lw=1.8, label=m, color=colors[m])
ax.axhline(85, color="#94A3B8", ls="--", lw=1.2)
ax.axhline(70, color="#F59E0B", ls="--", lw=1.2)
ax.text(health.index[2], 86.5, "良好线 85", fontsize=9.5, color="#64748B")
ax.text(health.index[2], 71.5, "检修预警线 70", fontsize=9.5, color="#B45309")
ax.set_ylim(40, 102)
ax.set_ylabel("健康度评分（0~100）")
ax.set_xlabel("日期")
ax.set_title("启明智造机加车间 3 台数控机床 7 天健康度曲线（1 小时粒度）\n"
             "CNC-02 自周六起健康度跌破 85 良好线 —— 与注入的轴承退化真值吻合",
             fontsize=12.5, fontweight="bold")
ax.legend(ncol=3, fontsize=10.5, loc="lower left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig-02-health.png"), dpi=150, bbox_inches="tight")

last = health.iloc[-24:].mean().round(1)
print("最近 24h 平均健康度：")
for m, v in last.items():
    print(f"  {m}: {v}")
print("图已保存：fig-02-health.png")
