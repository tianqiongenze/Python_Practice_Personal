# -*- coding: utf-8 -*-
# W16 机试自动评分 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 配置见 config.json（工程化要求：参数与代码分离）

# -*- coding: utf-8 -*-
"""实训16：机试自动评分器 —— 配置项核查与成绩单"""
import json

# %% [markdown]
# ## 任务背景
# 机试评分 40 分钟人工阅卷太慢？把"配置项核查"自动化：
# 每个任务的验收点都是可程序化判定的状态（设备存在/告警规则/曲线组件…）。
# 本实训实现评分器并对模拟考生输出成绩单。

# %%
def grade(submission):
    rubric = [
        ("任务1 设备接入", 20, [("device_created", 8), ("telemetry_3points", 12)]),
        ("任务2 物模型", 20, [("profile_bound", 8), ("attrs_6_with_range", 8), ("static_ok", 4)]),
        ("任务3 告警规则", 25, [("rule_70_60s", 10), ("hysteresis_65", 8), ("alarm_active_evidence", 7)]),
        ("任务4 曲线组件", 25, [("curve_bound", 12), ("threshold_line", 8), ("naming_ok", 5)]),
        ("任务5 工程规范", 10, [("operation_log", 6), ("6s_done", 4)]),
    ]
    total, detail = 0, []
    for task, full, items in rubric:
#@ANS 按评分细则累加各验收点得分
        got = sum(full * w // sum(x[1] for x in items) for k, w in [(k, w) for k, w in items]
                  if submission["checks"].get(k))
#@END
        total += got
        detail.append((task, full, got))
    return total, detail

submission = {"student": "2025001",
              "checks": {"device_created": True, "telemetry_3points": True,
                         "profile_bound": True, "attrs_6_with_range": False, "static_ok": True,
                         "rule_70_60s": True, "hysteresis_65": True, "alarm_active_evidence": True,
                         "curve_bound": True, "threshold_line": True, "naming_ok": True,
                         "operation_log": True, "6s_done": True}}

# %%
total, detail = grade(submission)
print("=== 机试成绩单 ===")
print(f"考生：{submission['student']}")
for task, full, got in detail:
    bar = "█" * (got * 20 // full) + "░" * ((full - got) * 20 // full)
    print(f"  {task:<14} {got:>2}/{full}  {bar}")
print(f"\n总分：{total}/100  评级：{'优' if total >= 90 else '良' if total >= 75 else '及格' if total >= 60 else '不及格'}")
print("评分哲学：每个验收点都可程序化判定 —— 这正是机试区别于笔试的公平性所在。")
