# -*- coding: utf-8 -*-
"""RAG 检索增强生成 入门演示（对应05课M4-2、01课M4.2教学路线）。
直接读课程知识库 data/knowledge_base.json，bigram重合度检索Top3，
组装"带引用编号"的回答；并演示"库中没有→如实说不知道"（幻觉治理第一闸）。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import json                              # 读知识库JSON
import os                                # 路径工具
import re                                # 正则：分词用

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# ↑ 从脚本位置向上三级=仓库根（课程资产相对定位）
KB = os.path.join(REPO, "05-AI应用基础48课时版", "data", "knowledge_base.json")

def tokens(text):
    """极简分词：中文切重叠二字组+整段，英文/数字按词——检索质量的下限保障。"""
    toks = []
    for run in re.findall(r"[\u4e00-\u9fa5]+|[a-zA-Z0-9.]+", text):  # 连续中文段或英数段
        if re.match(r"[\u4e00-\u9fa5]", run):  # 中文段：切二字组（"振动"→"振动"）
            toks += [run[i:i + 2] for i in range(len(run) - 1)] + [run]  # 二字组+整段词
        else:
            toks.append(run)             # 英数段整个当一个词
    return set(toks)                     # 集合去重，方便算交集

kb = json.load(open(KB, encoding="utf-8"))  # 读入课程知识库（运维规范/工艺参数/故障排查）
entries = []                             # 拍平成(类别,条目文本)清单
for cat, items in kb.items():
    for it in items:
        entries.append((cat, it))
print(f"== RAG演示：知识库共 {len(entries)} 条（{len(kb)}个类别）==")

def retrieve(question, k=3):
    """检索：问题与每条知识的bigram重合度排序取Top3——教学版'向量检索'。"""
    qt = tokens(question)                # 问题切词
    scored = []
    for i, (cat, text) in enumerate(entries):  # 逐条打分
        et = tokens(text)                # 条目切词
        overlap = len(qt & et) / max(1, len(qt))  # 交集÷问题词数=重合度(0~1)
        scored.append((overlap, i, cat, text))  # (分数,编号,类别,原文)
    scored.sort(reverse=True)            # 分数高→低（编号做平手裁决）
    return scored[:k]                    # 只取前3条

for question in ["泵振动6.8mm/s要不要停机？", "轴承温度到88℃怎么办？",
                 "食堂今天中午吃什么？"]:
    # 前两问应命中；第三问故意超纲——看系统怎么"拒绝"
    print(f"\n问题: {question}")
    hits = retrieve(question)            # 检索Top3
    if hits[0][0] < 0.05:                # 最高重合度不足5%→等于没查到
        print("  检索最高重合度过低 → 如实回答: 知识库里没有可靠依据，"
              "建议转人工工程师（幻觉治理：不硬编）")
        continue                         # 处理下一题
    print("  检索命中Top3:")
    for ov, i, cat, text in hits:        # 展示证据：编号+重合度+类别+开头38字
        print(f"    [{i}] 重合度{ov:.2f} ({cat}) {text[:38]}...")
    best = hits[0]                       # 取第一名当回答依据
    answer = f"依据[{best[1]}]：{best[3]}"   # 回答必须带[引用编号]——可溯源
    print(f"  带引用回答: {answer[:60]}...")
print("\n要点: RAG = 先检索(从知识库找证据) 再生成(把证据贴在回答后面)。")
print("回答必须带引用编号、检索不到就承认不知道——这两条是大模型落地进厂的'铁规矩'")
