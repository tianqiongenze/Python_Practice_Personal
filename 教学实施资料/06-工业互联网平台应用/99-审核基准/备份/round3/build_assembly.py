# -*- coding: utf-8 -*-
"""汇编《项目文档总集》：16 周国标四件套（64 份 md）→ 单本送审 md + docx
结构：封面 → 汇编说明 → 总目录 → 16 章（每章导读 + D1~D4，标题降级、分章分页）
用法：python3 build_assembly.py
"""
import os, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.normpath(os.path.join(HERE, ".."))
PROJ = os.path.join(COURSE, "08-工程化项目")
OUT_MD = os.path.join(COURSE, "00-课程设计方案", "项目文档总集.md")
OUT_DOCX = os.path.join(COURSE, "00-课程设计方案", "项目文档总集.docx")
sys.path.insert(0, HERE)
from gen_weekdocs import WK

BASELINE = {   # 每周验收基准线（与真跑留档一致）
    1: "推荐结论有三维评分数据支撑（ThingsBoard 社区版综合分第一）",
    2: "compose 校验/磁盘/端口三项预检全 PASS",
    3: "10 采样点载荷校验 0 缺键、主题格式 PASS",
    4: "6 点位三处一致性核对 100%（×10 编码还原正确）",
    5: "物模型四查（命名/量程/出处/台账分离）零违规",
    6: "限幅与权限矩阵断言全过（越界/越权全拒绝）",
    7: "告警三态验证：抖动不触发 / 持续触发 / 迟滞清除",
    8: "超级表列与物模型属性映射完整，三条查询口径一致",
    9: "清洗基准复现：缺失 103 / 振动尖峰 149 / 温度尖峰 154 / 聚合 2016 行",
    10: "健康度基准复现：CNC-01 92.7 / CNC-02 35.1 / CNC-03 95.0（±1 分）",
    11: "孤立森林检出 33 点、精确率 94%（对照 3σ 仅 2 点）",
    12: "大屏审计三查 PASS：组件 ≤7 / 数据源齐全 / 刷新周期合法",
    13: "幂等建单验证 PASS（同告警不重复建单）+ 闭环时长 KPI",
    14: "接口三件套交叉校验冲突清零（内置冲突样例可检出）",
    15: "本机吞吐余量 ≥1000 倍 + 三流 KPI 自查表完整（平台侧项诚实标注）",
    16: "评分器三场景（满分/零分/课程样例）边界验证通过",
}


def demote(md_text):
    """标题整体降一级（# → ##，## → ###），最多 4 级"""
    out = []
    for ln in md_text.splitlines():
        m = re.match(r"^(#{1,3})\s+(.*)", ln)
        out.append(("#" * (min(len(m.group(1)) + 1, 4)) + " " + m.group(2)) if m else ln)
    return "\n".join(out)


def main():
    parts = []
    # ---------- 封面 ----------
    parts.append("""# 项目文档总集

> **项目名称**：启明智造·数控机加车间预测性维护平台（教学贯穿项目）
> **所属课程**：《工业互联网平台应用》B46031017（80 学时 / 第 4 学期 / 专业核心必修）
> **文档范围**：W01~W16 共 16 个工程化项目的国标四件套（D1 需求规格 · D2 设计说明 · D3 测试用例与报告 · D4 交付验收单），合计 64 份
> **编制依据**：GB/T 8566-2022《系统与软件工程 软件生存周期过程》、GB/T 9385-2008《计算机软件需求规格说明规范》、GB/T 9386-2008《计算机软件测试文档编制规范》、GB/T 25000.10-2016《系统与软件质量模型》、TOGAF ADM 架构开发方法
> **治理依据**：《贯穿项目软件工程流程与 TOGAF 架构治理手册》v1.0（同目录）
> **版本**：v1.0 ｜ 2026 年 11 月 ｜ 密级：教学公开

<!-- pagebreak -->

## 汇编说明（送审必读）

1. **文档定位**：本总集为课程贯穿项目的全套工程文档汇编，按教学周次组织（每周一章、每周四份），与源文件 `08-工程化项目/W{XX}-*/docs/` 一一对应，源文件为唯一事实源。
2. **留白说明**：D3 测试报告"实测结论"列与 D4 验收单签字栏为学生实训后现场填写栏；教师可参照《06-Jupyter实训》教师版 executed 留档与各周基准线核对。
3. **基准线**：每周验收基准由课程环境真跑留档（pp03 conda，详见 runshots 截图与 executed notebook），本汇编各章导读中已标注，供评审专家快速抽查。
4. **评审建议**：抽查路径建议为——任选 3 周：D1 需求可测性 → D3 测试用例覆盖度 → D4 八特性评分合理性；架构合规性参见治理手册第 3/4/8 章。
5. **变更纪律**：全部文档修改须走 CR 流程并在 D2"变更记录"表登记；口头约定无效。

<!-- pagebreak -->

## 总目录

| 章 | 周次 | 工程名 | 国标过程 | TOGAF 阶段 | 四件套 |
|---|---|---|---|---|---|""")

    for w in range(1, 17):
        d = WK[w]
        parts.append(f"| 第{w}章 | W{w:02d} | {d['proj']} | {d['gbt']} | {d['togaf']} | D1~D4 |")
    parts.append("\n文档编号规则：W{XX}-FRL/NFR-nn（需求）、W{XX}-TC-nn（测试用例）、ADR-{yyyy}-{nnn}（架构决策）、CR-{周次}-{序号}（变更请求）。\n")

    # ---------- 16 章 ----------
    for w in range(1, 17):
        d = WK[w]
        parts.append(f"<!-- pagebreak -->\n\n# 第 {w} 章　W{w:02d} {d['name']}（{d['proj']}）\n")
        parts.append(f"""> **本章导读**
> - 国标过程：{d['gbt']}　｜　TOGAF 阶段：{d['togaf']}
> - 验收基准线（真跑留档）：{BASELINE[w]}
> - 本周四件套：D1 需求规格（GB/T 9385）· D2 设计说明 · D3 测试用例与报告（GB/T 9386）· D4 交付验收单（GB/T 25000.10）
> - 源目录：`08-工程化项目/W{w:02d}-{d['proj']}/docs/`
""")
        for didx, fname in enumerate(["01-需求规格.md", "02-设计说明.md",
                                      "03-测试用例与报告.md", "04-交付验收单.md"], start=1):
            p = os.path.join(PROJ, f"W{w:02d}-{d['proj']}", "docs", fname)
            text = open(p, encoding="utf-8").read()
            parts.append(demote(text))
            if didx < 4:
                parts.append("\n<!-- pagebreak -->\n")

    assembly = "\n".join(parts) + "\n"
    open(OUT_MD, "w", encoding="utf-8").write(assembly)
    print("总集 md：", OUT_MD, f"（{len(assembly)} 字符）")

    from md2docx import convert
    convert(OUT_MD, OUT_DOCX)


if __name__ == "__main__":
    main()
