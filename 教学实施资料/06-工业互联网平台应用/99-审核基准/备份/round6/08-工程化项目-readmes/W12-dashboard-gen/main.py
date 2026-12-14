# -*- coding: utf-8 -*-
# W12 大屏JSON生成 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json, os
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"), encoding="utf-8") as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
"""实训12：大屏 JSON 生成 —— 六宫格构造与数据源审计"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "_shots"), exist_ok=True)

# %% [markdown]
# ## 任务背景
# 大屏六宫格：拓扑/实时曲线/告警/健康榜/趋势/工单。低代码平台背后是 JSON，
# 本实训程序化生成大屏定义并做"数据源审计"——每个组件必须可追溯。

# %%
def widget(wid, title, source, refresh, x, y, w, h):
    return {"id": wid, "title": title, "dataSource": source,
            "refreshSec": refresh, "layout": {"x": x, "y": y, "w": w, "h": h}}

dashboard = {"name": "机加车间监控大屏", "layout": "grid-6",
             "widgets": [
                 widget("topology", "车间设备拓扑", "entity:CNC-01/02/03.status", 5, 0, 0, 4, 2),
                 widget("rt-curve", "实时遥测曲线", "timeseries:CNC-02.vibration", 5, 4, 0, 4, 2),
                 widget("alarm", "告警中心", "alarms:spindle_overheat", 10, 8, 0, 4, 2),
                 widget("health", "设备健康榜", "external:health_1h.csv", 60, 0, 2, 4, 2),
                 widget("trend", "健康度趋势", "external:health_1h.csv", 300, 4, 2, 4, 2),
                 widget("workorder", "待办工单", "api:/api/workorders?status=open", 30, 8, 2, 4, 2),
             ]}

# %%
print("=== 六宫格组件清单 ===")
for wdg in dashboard["widgets"]:
    print(f"  {wdg['id']:<10} {wdg['title']:<10} 数据源={wdg['dataSource']:<38} 刷新={wdg['refreshSec']}s")

# %%
print("\n=== 审计三查 ===")
ok1 = len(dashboard["widgets"]) <= PARAMS["max_widgets"]
print(f"① 组件数 ≤7：{len(dashboard['widgets'])} -> {'PASS' if ok1 else 'FAIL'}")
ok2 = all(w["dataSource"] for w in dashboard["widgets"])
print(f"② 数据源齐全：{'PASS' if ok2 else 'FAIL'}")
#@ANS 审计各组件刷新周期是否在 5~600s 合理区间
ok3 = all(PARAMS["refresh_min"] <= w["refreshSec"] <= PARAMS["refresh_max"] for w in dashboard["widgets"])
#@END
print(f"③ 刷新周期合理（5~600s）：{'PASS' if ok3 else 'FAIL'}")
path = os.path.join(HERE, "_shots", "dashboard.json")
json.dump(dashboard, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"\n[已导出] {os.path.basename(path)}（机房导入 ThingsBoard 的结构参照）")
