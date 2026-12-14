# -*- coding: utf-8 -*-
"""71n轮：03包其余7个工单（P1.1/P1.2/P2.2/P3/P4/P5/P6）各生成
《XXX工程化资料包》md——国标GB/T 8566过程映射 + TOGAF四域 + 检查单 + 模板四件套骨架
（P2.1已有完整示范项目，本批为"项目级文档资料"）
运行：/opt/anaconda3/bin/python build_eng_packs.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "教学实施资料", "03-Python程序设计-项目实战", "工程化资料包")
os.makedirs(OUT, exist_ok=True)

# 每工单定制：业务/数据/应用/技术四域 + 国标重点过程 + 检查单A层定制 + 模板骨架文件清单
PACKS = {
    "P1.1": dict(
        name="Python基础练习五题",
        biz="新员工入职测评：C底子转Python的5道标准题，吴工按结果定岗",
        data="无持久化数据；题目输入输出样例即数据契约（每题≥3组：正常/边界/异常）",
        app="单入口 main() 调度5个独立函数 t1()~t5()；函数间零耦合，接口=函数签名+docstring",
        tech="Python 3.12 + conda pp03；无第三方依赖；pytest跑断言",
        gb_focus="技术过程-实现（编码规范）/ 支持过程-验证（单元断言）",
        a_extra=["每题边界断言≥3组（正常/边界/异常）", "docstring三件套（做什么/参数/返回）"],
        files=["需求规格.md（5题用户故事+验收标准）", "tests/test_p11.py（pytest骨架）",
               "README.md（运行+目录三段）"]),
    "P1.2": dict(
        name="标准Python工程模板",
        biz="全组统一工程底座：'以后所有代码都长在这个模板上'——模板即团队资产",
        data="配置数据外置 config/settings.yaml；数据目录 data/ 进 .gitignore",
        app="src/（源码）tests/（pytest自动发现）docs/（四件套）config/（外置配置）四目录分层",
        tech="venv/conda沙箱 + requirements.txt锁定 + Git五步工作流 + pylint/black门禁",
        gb_focus="技术过程-架构设计（结构即架构）/ 支持过程-配置管理（Git）",
        a_extra=["pylint≥8.5 + black格式化双门禁", "pre-commit钩子（选做）"],
        files=["模板生成器本身即交付物", "docs/架构说明.md（四目录职责）",
               ".gitignore + requirements.txt"]),
    "P2.2": dict(
        name="NumPy故障特征提取系统",
        biz="中台要'能喂给AI的特征'：30维特征字典，100毫秒内算完",
        data="输入=振动时序(np数组)；产出=特征矩阵features.npy+labels.npy+特征字典五列表",
        app="特征计算层（每特征一个纯函数）/ 字典生成层 / 基准计时层 三层分离",
        tech="NumPy向量化（禁Python层for）；rfft频域；种子固定可复现",
        gb_focus="技术过程-实现（向量化性能验收）/ 支持过程-质量保证（性能基准测试）",
        a_extra=["特征字典五列（名/公式/含义/单位/正常范围）", "计时基准写入测试报告（<100ms）",
                 "np.ptp等numpy 2.x API口径核对"],
        files=["特征字典.md", "tests/test_features.py（数值正确性+性能）",
               "bench基准脚本"]),
    "P3": dict(
        name="产线KPI仪表盘与自动日报",
        biz="方总监向集团汇报要'看得见的数据'：5 KPI一屏掌+每日8点自动日报",
        data="KPI口径字典（指标/公式/阈值/数据源五列）=数据架构核心资产",
        app="KPI计算层（纯函数）/ 呈现层（streamlit）/ 日报层（Jinja2+reportlab）三层",
        tech="streamlit cache TTL + schedule定时 + 失败重试与日志",
        gb_focus="技术过程-运行（7×24挂机）/ 支持过程-维护（失败可恢复）",
        a_extra=["KPI口径字典文档化", "断流30秒界面占位不崩", "日报模板与数据分离"],
        files=["KPI口径字典.md", "日报模板template.html", "tests/test_kpi.py"]),
    "P4": dict(
        name="多源工业数据采集系统",
        biz="三厂区数据并发接入互相踩踏+2号PLC随机掉线——骨架给你，可靠性你来",
        data="统一消息信封{dev,ts,metrics}；SQLite WAL落库；对账台账",
        app="采集线程/订阅线程/处理线程三线程架构；Queue解耦；接口=消息schema",
        tech="pymodbus 3.x（关键字参数！）+ paho-mqtt 2.x；退避重试；daemon停机",
        gb_focus="技术过程-运行（断线自愈）/ 支持过程-审计（对账恒等式）",
        a_extra=["对账恒等式验证（发送=接收+在途+死信）", "kill -9重启无缺口实测",
                 "背压maxsize+超时timeout全覆盖"],
        files=["消息schema.md", "tests/test_reliability.py（断线/重连/对账）",
               "运行手册.md（启停/常见故障）"]),
    "P5": dict(
        name="产线数据仓库与ORM",
        biz="数据落了地没有家：设备/测点/记录/告警四张表建仓库",
        data="ER图+数据字典（表/列/类型/约束/血缘五列）=本工单的核心交付",
        app="ORM声明式模型层 / 仓库层（Repository） / 查询接口层；外键强制",
        tech="SQLAlchemy 2.0 + SQLite；bulk批量；索引+EXPLAIN验证",
        gb_focus="技术过程-架构设计（数据架构）/ 支持过程-质量保证（EXPLAIN证据）",
        a_extra=["ER图+数据字典五列表", "EXPLAIN前后对比报告",
                 "孤儿记录插入被FK拒绝（演示用例）"],
        files=["数据字典.md（ER+五列）", "tests/test_orm.py",
               "索引优化报告.md"]),
    "P6": dict(
        name="故障诊断模型与边缘部署",
        biz="最后一步让数据学会预判：特征矩阵训练诊断大脑+部署到产线边缘",
        data="训练/测试分层划分；模型注册表（版本/指标/状态）；MODEL_CARD",
        app="训练层（CLI参数化）/ 评估门禁层（F1<0.80拒注册）/ 推理服务层（/predict+/healthz）",
        tech="sklearn+joblib；http.server（教学）→Litestar+Granian（生产）；warmup+p95",
        gb_focus="技术过程-移交（模型注册）/ 技术过程-运行（服务健康自检）",
        a_extra=["评估门禁：F1<0.80拒绝注册", "/healthz真推理自检（非进程存活）",
                 "压测报告warmup+p95（非均值）", "MODEL_CARD三要素（数据/指标/限制）"],
        files=["MODEL_CARD.md", "tests/test_service.py（接口+健康）",
               "压测报告模板.md"]),
}

TPL = """# {code}《{name}》工程化资料包（国标GB/T 8566 + TOGAF）

> 《Python程序设计（项目实战）》工单级工程化资料 · 71n轮
> 与《Python工程化实践指南》配套使用：指南给方法论，本包给**这个工单**的四件套骨架与检查单。

---

## 一、TOGAF四域架构（本项目专属）

| TOGAF域 | 本项目答案 |
|---|---|
| 业务架构 | {biz} |
| 数据架构 | {data} |
| 应用架构 | {app} |
| 技术架构 | {tech} |

## 二、GB/T 8566 过程落地（本工单重点：{gb_focus}）

| 过程 | 本工单动作 | 交付证据 |
|---|---|---|
| 需求分析 | 工单需求清单逐条转用户故事（作为X我要Y以便Z） | 需求规格.md |
| 架构设计 | 上表四域各写一段（≥3句） | docs/架构说明.md |
| 编码实现 | starter填全+PEP 8+函数化 | pylint ≥8.5 |
| 测试 | pytest正常/边界/异常三档用例 | 测试报告.md |
| 配置管理 | Git feat/fix前缀+每周≥3 commit | git shortlog |
| 质量保证 | 本包检查单打勾+工程化要求节 | 检查单扫描件 |

## 三、模板四件套骨架（本工单应产出）

{files_md}

## 四、A层工程化检查单（在通用ABCD基础上叠加本项目定制）

- [ ] 通用B层全部（pytest≥5 / README三段 / Git规范）
- [ ] 配置外置（YAML/JSON，改配置不改代码）
{extra_md}
## 五、与期末项目的衔接

本工单四件套直接并入期末《期末工业级项目册》对应G项目（如{code}→{g_map}）的docs/目录——
工单即项目积木：8个工单的四件套拼起来就是期末项目的完整文档链。

---
*生成：build_eng_packs.py（数据驱动，改PACKS重跑）*
"""

G_MAP = {"P1.1": "G18验收平台/P1.1线", "P1.2": "全G项目工程底座", "P2.2": "G03特征工厂",
         "P3": "G04驾驶舱/G09日报", "P4": "G01采集中枢/G07网关/G12对账",
         "P5": "G05资产目录/G08时序仓库/G17血缘", "P6": "G06 MLOps/G20平台"}


def main():
    for code, p in PACKS.items():
        files_md = "\n".join(f"- [ ] {f}" for f in p["files"])
        extra_md = "\n".join(f"- [ ] {e}" for e in p["a_extra"])
        md = TPL.format(code=code, name=p["name"], biz=p["biz"], data=p["data"],
                        app=p["app"], tech=p["tech"], gb_focus=p["gb_focus"],
                        files_md=files_md, extra_md=extra_md,
                        g_map=G_MAP[code])
        path = os.path.join(OUT, f"{code}工程化资料包（国标+TOGAF）.md")
        open(path, "w", encoding="utf-8").write(md)
        print(f"  {code} {p['name']}: {len(md)}字")
    print(f"\n{len(PACKS)}包 → {OUT}")


if __name__ == "__main__":
    main()
