# -*- coding: utf-8 -*-
# W05 物模型校验器 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json, os
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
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
pat = re.compile(PARAMS["naming_regex"])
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
