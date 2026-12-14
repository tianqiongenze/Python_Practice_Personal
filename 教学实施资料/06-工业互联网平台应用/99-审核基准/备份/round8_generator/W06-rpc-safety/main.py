# -*- coding: utf-8 -*-
# W06 反控安全校验 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json
import os
import math

with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
"""实训6：反控安全校验 —— 限幅与角色权限矩阵断言"""

# %% [markdown]
# ## 任务背景
# 云端反控 = 高权限动作。下发前必须过两道闸：
# ① 参数限幅（set_feed_override ∈ [0,120]）② 角色权限（停机仅工程师可发）。
# 本实训用断言测试把安全逻辑钉死——测试不过，代码不上线。


# %%
def set_feed_override(rate):
    """限幅校验：越界直接拒绝"""
    # @ANS 实现限幅校验：rate 必须为数字且在 [0,120]
    if (
        isinstance(rate, bool)
        or not isinstance(rate, (int, float))
        or (isinstance(rate, float) and not math.isfinite(rate))
        or not (PARAMS["rate_min"] <= rate <= PARAMS["rate_max"])
    ):
        # @END
        return {"ack": False, "reason": "rate out of range [0,120]"}
    return {"ack": True, "rate": rate}


PERMISSION = {  # 角色 -> 允许的服务
    "engineer": {"stop_machine", "set_feed_override", "query_tool_life"},
    "operator": {"set_feed_override", "query_tool_life"},
    "observer": set(),
}


def dispatch(role, service, params=None):
    if service not in PERMISSION.get(role, set()):
        return {"ack": False, "reason": f"role {role} denied {service}"}
    if service == "set_feed_override":
        if not isinstance(params, dict) or "rate" not in params:
            return {"ack": False, "reason": "missing rate"}
        return set_feed_override(params["rate"])
    return {"ack": True}


# %%
print("=== 限幅测试用例 ===")
cases = [
    (90, True),
    (0, True),
    (120, True),
    (200, False),
    (-5, False),
    ("90", False),
    (True, False),
    (float("nan"), False),
    (float("inf"), False),
]
all_pass = True
for rate, expect in cases:
    got = set_feed_override(rate)["ack"]
    tag = "PASS" if got == expect else "FAIL"
    all_pass &= got == expect
    print(f"set_feed_override({rate!r:>6}) -> ack={got} 期望={expect}  {tag}")

# %%
print("\n=== 角色权限矩阵测试 ===")
matrix = [
    ("engineer", "stop_machine", True),
    ("operator", "stop_machine", False),
    ("observer", "stop_machine", False),
    ("observer", "query_tool_life", False),
    ("operator", "set_feed_override", True),
]
for role, svc, expect in matrix:
    got = dispatch(role, svc, {"rate": 90})["ack"]
    tag = "PASS" if got == expect else "FAIL"
    all_pass &= got == expect
    print(f"{role:>9} 调用 {svc:<18} ack={got} 期望={expect}  {tag}")

for bad_params in (None, {}, {"rate": True}, {"rate": float("nan")}):
    got = dispatch("operator", "set_feed_override", bad_params)["ack"]
    all_pass &= not got
    print(
        f"缺失/非法参数 {bad_params!r} -> ack={got} 期望=False  {'PASS' if not got else 'FAIL'}"
    )

print("\n=== 汇总 ===")
print(
    "教学模拟校验通过；真实设备上线仍须现场安全验收"
    if all_pass
    else "存在 FAIL，禁止上线！"
)
print("安全三条纪律：权限 · 限幅 · 二次确认（二次确认属 UI 层，接口层由本测试守护）")
