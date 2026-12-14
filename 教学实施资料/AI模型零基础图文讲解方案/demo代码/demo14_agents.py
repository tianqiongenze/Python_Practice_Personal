# -*- coding: utf-8 -*-
"""多智能体系统入门演示（对应05课M5-1/Z工单、校园智能体campus_skills架构）。
三个小智能体按"感知→诊断→调度"接力处理一张报警工单，消息总线传递结构化消息。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import json                              # 消息序列化：总线留痕用标准JSON

MESSAGES = []                            # 消息总线：所有智能体的通信都留痕在这里

def send(sender, receiver, kind, payload):
    """往总线发一条结构化消息（谁→谁[什么类型]{内容}）——协作的核心约定。"""
    msg = {"from": sender, "to": receiver, "kind": kind, "payload": payload}
    MESSAGES.append(msg)                 # 每条消息登记在案（全链可追溯）
    return msg

def agent_perceive(workorder):
    """感知智能体：解析工单 → 标准化信号清单"""
    signals = {
        "P-203": {"振动": 6.2, "温度": 81},
        "P-204": {"振动": 2.9, "温度": 58},
    }[workorder["设备"]]                 # 按工单设备号查"传感器读数"（模拟数据）
    out = {"设备": workorder["设备"], "信号": signals,
           "超阈值": signals["振动"] > 4.5 or signals["温度"] > 75}
    # ↑ 阈值判断放感知层：4.5mm/s、75℃与demo11/RAG资料同一套口径
    send("感知Agent", "诊断Agent", "感知结果", out)  # 把结果发给下一棒
    return out

def agent_diagnose(perceived):
    """诊断智能体：规则+知识库比对 → 故障等级与候选原因"""
    s = perceived["信号"]                # 接过感知结果
    level = ("紧急" if s["振动"] > 7.1 or s["温度"] > 85
             else "关注" if perceived["超阈值"] else "正常")
    # 三档：7.1mm/s或85℃以上=紧急；只超4.5/75=关注；否则正常
    causes = ["轴承磨损/润滑不良"] if s["温度"] > 75 and s["振动"] > 4.5 else []
    # 双指标同时超才给候选原因（真系统这里换成模型诊断）
    out = {"等级": level, "候选原因": causes}
    send("诊断Agent", "调度Agent", "诊断结论", out)  # 发给下一棒
    return out

def agent_schedule(workorder, diag):
    """调度智能体：按等级生成检修排程（等级→优先级→班次）"""
    priority = {"紧急": 1, "关注": 2, "正常": 3}[diag["等级"]]  # 等级翻译成优先级数字
    out = {"工单": workorder["编号"], "优先级": priority,
           "安排": "今夜班紧急停机检修" if priority == 1
                   else "明日白班例行检查"}  # 优先级1→夜班立即停机；否则白班例行
    send("调度Agent", "值班工程师", "排程通知", out)  # 最终通知人（值班工程师）
    return out

workorder = {"编号": "WO-2026-1109-07", "设备": "P-203"}  # 一张报警工单：P-203泵
print("== 多智能体接力：一张报警工单的三棒接力 ==")
p = agent_perceive(workorder)            # 第一棒：感知
print(f"① 感知Agent → 信号超阈值={p['超阈值']}  信号={p['信号']}")
d = agent_diagnose(p)                    # 第二棒：诊断
print(f"② 诊断Agent → 等级={d['等级']} 候选原因={d['候选原因']}")
s = agent_schedule(workorder, d)         # 第三棒：调度
print(f"③ 调度Agent → 优先级={s['优先级']} 安排={s['安排']}")
print("\n消息总线留痕（全链可追溯）:")
for m in MESSAGES:                       # 回放总线上的每条消息
    print(f"  {m['from']} → {m['to']} [{m['kind']}] "
          f"{json.dumps(m['payload'], ensure_ascii=False)[:60]}")
print("\n要点: 多智能体=把一个复杂的活拆成几段，每段一个小专家，"
      "用统一消息格式接力——好比工厂里的'报修→诊断→派单'三岗流水线")
