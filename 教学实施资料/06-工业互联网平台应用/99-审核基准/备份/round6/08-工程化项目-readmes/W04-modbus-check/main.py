# -*- coding: utf-8 -*-
# W04 Modbus点位核对 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json, os
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
"""实训4：Modbus 点位核对 —— 寄存器解码与三处一致性核对"""
import pandas as pd

# %% [markdown]
# ## 任务背景
# 网关从 PLC 读回的是寄存器整数。核对三处一致性：
# 寄存器读数 ↔ 点位表（含编码方式）↔ 平台物模型遥测。
# 验收标准：6 个点位全部一致（或异常项有标注原因）。

# %%
POINT_TABLE = [
    # 地址, 名称, 单位, 编码, 物理合理范围
    (40001, "X轴位置", "μm", "原值", (0, 32767)),
    (40002, "主轴负载", "%", "原值", (0, 100)),
    (40003, "气源压力", "kPa", "×10", (400, 800)),
    (40004, "冷却液液位", "%", "原值", (0, 100)),
    (40005, "车间温度", "℃", "×10", (180, 320)),
    (40006, "设备运行字", "bit", "bit0=运行", (0, 3)),
]
# 模拟网关轮询读回的原始寄存器值（终端 A 的 pymodbus 从站输出）
RAW = {40001: 119860 % 32768, 40002: 63, 40003: 641, 40004: 77, 40005: 246, 40006: 0b01}

# %%
rows = []
for addr, name, unit, enc, rng in POINT_TABLE:
    raw = RAW[addr]
#@ANS 按点位表编码还原物理量（×10 编码除以 10）
    decoded = raw / PARAMS["scale_divisor"] if enc == "×10" else raw
#@END
    shown = f"{decoded:.1f} {unit}" if enc == "×10" else f"{decoded} {unit}"
    ok = rng[0] <= raw <= rng[1]
    rows.append({"地址": addr, "名称": name, "寄存器读数": raw, "编码": enc,
                 "还原值": shown, "合理范围": f"{rng[0]}~{rng[1]}", "核对": "PASS" if ok else "FAIL"})
df = pd.DataFrame(rows)
print("=== 三处一致性核对单 ===")
print(df.to_string(index=False))

# %%
fails = df[df["核对"] == "FAIL"]
print("\n=== 核对结论 ===")
print("全部 PASS —— 点位表、寄存器、物模型三方一致" if fails.empty
      else f"发现 {len(fails)} 处不一致，需排查：\n{fails[['名称', '还原值']].to_string(index=False)}")
print("工程纪律：任何点位变更必须走变更单并同步三方。")
