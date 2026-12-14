# -*- coding: utf-8 -*-
# W03 MQTT载荷自测 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json, os
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
"""实训3：MQTT 载荷自测 —— 遥测载荷构造与协议校验（平台联调前的逻辑自测）"""
import os, json, re, math, random
import pandas as pd

# %% [markdown]
# ## 任务背景
# 真实联调前先在代码层自测：模拟器每 5 秒产出一条遥测，载荷是否合规？
# 本实训构造 10 个采样点，做两类校验：① 主题格式 ② JSON 必备键。
# （与 simulator/cnc_mqtt_simulator.py 同源模型；平台侧联调在机房完成）

# %%
TOPIC = PARAMS["topic"]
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
for i in range(PARAMS["n_samples"]):
    p = read_point(t=i, running=i % 7 != 3, degrade=PARAMS["degrade"])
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
