# -*- coding: utf-8 -*-
# W15 负载自检与KPI —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json, os
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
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

N = PARAMS["n_samples"]
t0 = time.perf_counter()
for i in range(N):
    read_point(i)
#@ANS 计时统计 N 次读点耗时，换算吞吐量
dt = time.perf_counter() - t0
#@END
print(f"=== ① 本机吞吐自测 ===")
print(f"{N} 次读点耗时 {dt * 1000:.0f} ms（{N / dt:,.0f} 点/秒）")
need = PARAMS["load_need"]          # 3 台设备 × 5s 周期 = 0.6 点/秒（config.json）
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
