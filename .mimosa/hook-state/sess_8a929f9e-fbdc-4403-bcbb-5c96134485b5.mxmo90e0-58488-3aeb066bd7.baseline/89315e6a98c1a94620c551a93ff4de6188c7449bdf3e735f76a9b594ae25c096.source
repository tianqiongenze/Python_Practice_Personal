# -*- coding: utf-8 -*-
"""03包工单任务书：批量追加"工程化要求"节（每工单按章节定制，幂等）
运行：/opt/anaconda3/bin/python sync_engineering_md.py
"""
import os
import re

MAT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "教学实施资料", "03-Python程序设计-项目实战", "工单任务书")

# 每工单的工程化要求（对应该工单章节的技术域重点）
ENG = {
    "P1.1": [
        "变量命名 snake_case，常量全大写（GB/T 8567 文档可读性要求）",
        "每题函数化：一题一函数，主函数只做调用与输出",
        "提交物含运行截图（代码+输出同框）",
    ],
    "P1.2": [
        "标准目录结构 src/tests/docs/config（P1.2 生成器已给）",
        "venv/conda 环境隔离 + requirements.txt 锁定版本",
        "Git 五步工作流：feat/fix 前缀 + 每周≥3次 commit",
    ],
    "P2.1": [
        "清洗规则配置外置（YAML），改规则不改代码",
        "五步管道函数化，每步返回台账（audit 留痕）",
        "pytest 单元测试 ≥5 条（正常/边界/异常）",
        "质量评分口径文档化（完整性/合规性/唯一性加权）",
    ],
    "P2.2": [
        "特征计算向量化（禁 Python 层 for 循环，性能验收）",
        "特征字典五列规范（名称/公式/含义/单位/范围）",
        "随机种子固定，结果可复现",
    ],
    "P3": [
        "KPI 计算与图表渲染模块分离",
        "cache 缓存加 TTL（数据新鲜度）",
        "日报模板与数据分离（Jinja2/reportlab）",
    ],
    "P4": [
        "线程必须带超时与退避重试（禁裸 get/connect）",
        "对账恒等式：发送=接收+在途+死信",
        "队列背压 maxsize + daemon 优雅停机",
    ],
    "P5": [
        "ORM 声明式建模，外键约束强制（孤儿记录被库拒绝）",
        "索引前后 EXPLAIN 对比写入报告",
        "批量插入用 bulk（禁循环单条 add）",
    ],
    "P6": [
        "评估门禁：F1<0.80 拒绝注册",
        "推理服务含 /healthz 真推理自检",
        "压测报告：warmup + p95 延迟（非均值）",
    ],
}

SECTION_TPL = """

### 工程化要求（GB/T 8566 过程映射 · TOGAF 技术架构落地 · 71m轮）

> 本工单除功能实现外，须满足以下工程化要求（评分占比 15%，逐项检查）：
{items}
> 提交前自查：`python -m pytest`（如有测试）全绿；requirements.txt 锁定；README 可复现。
> 国标与 TOGAF 完整对照见《工程化实践指南（国标GB-T8566+TOGAF）.md》。
"""


def main():
    total = 0
    for pref, items in ENG.items():
        target = None
        for f in sorted(os.listdir(MAT)):
            if f.startswith(pref + "工单") and f.endswith(".md"):
                target = os.path.join(MAT, f)
                break
        if not target:
            continue
        s = open(target, encoding="utf-8").read()
        if "工程化要求（GB/T 8566" in s:
            continue                                    # 幂等
        items_md = "\n".join(f"{i}. {it}" for i, it in enumerate(items, 1))
        block = SECTION_TPL.format(items=items_md)
        if "## 避坑" in s:
            s = s.replace("## 避坑", block + "\n## 避坑", 1)
        else:
            s = s.rstrip() + "\n" + block
        open(target, "w", encoding="utf-8").write(s)
        total += 1
        print(f"  {os.path.basename(target)[:34]} +工程化要求({len(items)}条)")
    print("工单工程化节 synced:", total)


if __name__ == "__main__":
    main()
