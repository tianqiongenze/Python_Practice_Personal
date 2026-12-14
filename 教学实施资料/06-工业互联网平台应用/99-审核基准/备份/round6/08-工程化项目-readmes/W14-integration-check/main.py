# -*- coding: utf-8 -*-
# W14 接口一致性校验 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json, os
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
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
datasource = PARAMS["datasource"]   # 三件套数据源清单（config.json，含故意埋的 CNC-04 冲突）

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
