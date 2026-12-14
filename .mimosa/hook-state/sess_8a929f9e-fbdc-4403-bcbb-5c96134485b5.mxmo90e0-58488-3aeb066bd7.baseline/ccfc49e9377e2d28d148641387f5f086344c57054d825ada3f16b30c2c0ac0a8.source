# -*- coding: utf-8 -*-
"""期末小组项目册生成器：20个项目（05包全谱系，CPU离线可跑，GitHub/Gitee交付）
运行：python build_final_projects.py
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

MAT = os.path.join(os.path.dirname(_HERE), "教学实施资料")

# ============ 20个项目 ============
# (编号, 名称, 难度★, 场景故事, 需求清单, 关键技术, 技能提醒, 对应任务块)
PROJECTS = [
    ("P01", "泵站振动数据质量体检报告系统", 1,
     "两江智造3号泵站的三个月运行日志刚导入中台，缺多少、怪多少、重多少没人说得清。设备部要求每次导入自动出一份'体检报告'。",
     ["读取CSV/JSON两种格式泵站日志", "自动识别缺失/异常/重复三类问题并计数", "输出质量评分（≥85合格）与Top5问题清单", "报告导出为Markdown+CSV明细"],
     ["pandas读写与缺失四策略", "3σ与IQR双尺异常识别", "质量评分口径设计（加权）"],
     ["fillna/interpolate选哪个要写理由", "异常剔除必须留audit表", "评分权重写进配置不死编码"],
     "M1-1a"),
    ("P02", "风机轴承特征字典与可视化看板", 1,
     "12台风机的振动信号要喂给AI模型，但'喂什么'没有统一说法。你组要产出第一份全集团统一的特征字典+可视化看板。",
     ["从振动序列构造≥12个时域/频域特征", "特征字典（名称/公式/物理含义/正常范围五列）", "matplotlib四联图：波形/频谱/分布/相关性", "异常特征自动标红"],
     ["时域特征（均值/峭度/峰值因子）", "rfft频域特征与主频提取", "相关性矩阵初筛"],
     ["峭度对冲击敏感——先去毛刺再算", "特征与标签相关≠因果", "字典随代码同版本管理"],
     "M1-1b"),
    ("P03", "注塑机故障分类对比实验台", 2,
     "王主任问：逻辑回归、决策树、KNN三个模型到底哪个适合注塑机故障预测？你组用同一份数据给出可复现的答案。",
     ["同一数据集跑三模型（含KNN对照）", "统一评估协议：分层划分+混淆矩阵+F1", "输出对比报告与推荐结论", "随机种子固定可复现"],
     ["LogisticRegression/DecisionTree/KNN", "train_test_split分层+stratify", "混淆矩阵四格业务化解读"],
     ["KNN要标准化（距离敏感）", "不平衡数据看F1别看准确率", "测试集只在最后碰一次"],
     "M2-1a"),
    ("P04", "XGBoost限时调参工作台", 2,
     "林工军令状：F1再提3个点、调参不许超两小时。做一个把'参数-分数-工时'都记录下来的调参工作台。",
     ["网格/随机搜索二选一封装", "每次实验记录参数/得分/耗时到台账", "早停接入（验证集拐点）", "输出参数-收益曲线图"],
     ["XGBClassifier核心四参", "GridSearchCV或RandomizedSearch", "early_stopping_rounds"],
     ["先粗后细：深度→树数→步长", "台账是答辩证据链", "见好就收：边际收益递减"],
     "M2-2"),
    ("P05", "MLP过拟合诊断实验室", 2,
     "新同事把MLP堆到5层训练集99%、验证集71%。做一个'诊断实验室'：可视化过拟合全过程并给出药方。",
     ["同一数据训3种结构（浅/深/深+正则）", "双曲线（训练/验证loss）实时绘制", "Dropout/L2/早停三药方对照", "输出诊断报告（信号→药方→效果）"],
     ["Keras/PyTorch MLP搭建", "EarlyStopping回调", "Dropout与L2正则"],
     ["过拟合三信号要能口述", "曲线图是'心电图'要存档", "验证集不能参与训练"],
     "M2-3a"),
    ("P06", "焊缝缺陷图像分类器（CNN小样常版）", 3,
     "质检科只标了300张焊缝照片。用小型CNN做气孔/夹渣/裂纹三分类，CPU可训是硬约束。",
     ["图像预处理与数据增强流水线", "小型CNN（≤4卷积层）训练", "分类报告+每类准确率", "模型落盘joblib/pt"],
     ["卷积/池化直觉", "数据增强（翻转/旋转）", "类别不平衡处理"],
     ["增强只在训练集做", "小样本用k折交叉验证", "CPU限制：输入尺寸≤128"],
     "M2-3b"),
    ("P07", "轴承退化趋势预测器（LSTM入门）", 3,
     "风机轴承更换一次停线两天。用滑动窗口把振动序列变成'还能撑多久'的预测问题。",
     ["滑动窗口构造(X,y)样本", "LSTM小型网络训练", "预测曲线vs真实曲线对照图", "窗口错位自检可视化"],
     ["滑动窗口样本构造", "LSTM/GRU门控直觉", "MSE回归评估"],
     ["X与y错位是头号bug——先可视化核对", "CPU加早停epochs≤60", "趋势预测看形状不只看点"],
     "M2-3b"),
    ("P08", "小样本缺陷迁移学习工坊", 3,
     "新产品线只有200张标注图。站在ResNet肩膀上，对比'冻结vs微调'给出小样本最优路线。",
     ["ResNet18预训练权重加载", "冻结/微调两路线对照实验", "分层学习率配置", "小样本评估（k折+样本量附注）"],
     ["迁移学习两阶段", "freeze/unfreeze与参数组lr", "数据增强"],
     ["先切分再增强防泄漏", "200张的95%CI很宽——诚实汇报", "BN层冻结细节"],
     "M3-1"),
    ("P09", "YOLO缺陷检测阈值调优台", 3,
     "产线3秒/件的节拍下，YOLO的阈值、输入尺寸、FPS怎么配？做一个给质检科自己调的台子。",
     ["预训练YOLO推理封装", "阈值-误报/漏检曲线", "输入尺寸-FPS-mAP三档实测表", "按业务代价推荐配置"],
     ["YOLO推理与结果解析", "置信度阈值业务化", "FPS测量口径（预热+均值）"],
     ["漏检代价>>误报时降阈值", "最小缺陷像素倒推输入下限", "测速前先预热5帧"],
     "M3-2"),
    ("P10", "故障报修单智能派单器", 2,
     "三年积压的报修单全靠调度员经验派发。做一个把文本自动分到五个专业组的分类器。",
     ["jieba分词+停用词过滤流水线", "TF-IDF向量化", "朴素贝叶斯/逻辑回归文本分类", "派单置信度低于阈值转人工"],
     ["jieba.lcut与自定义词典", "TfidfVectorizer", "文本分类评估（per-class F1）"],
     ["行业词表要人工补（伺服电机等）", "低置信度转人工是设计不是缺陷", "badcase聚类找漏分原因"],
     "M4-1（文本线）"),
    ("P11", "LLM故障诊断助手（Prompt工程版）", 2,
     "新员工遇到报警只会打电话。用本地Mock-LLM做一个'同一问题三种问法'的诊断助手，Prompt可配置。",
     ["Prompt三模板（角色/任务/约束）配置化", "思维链开关对照实验", "输出JSON解析与容错", "同一题集三版Prompt对比报告"],
     ["mock_llm_server本地接口", "Prompt模板设计", "变量控制实验法"],
     ["温度=0保可复现", "JSON解析失败要有兜底", "对比实验只动prompt一个变量"],
     "M4-1"),
    ("P12", "运维知识库RAG问答机器人", 3,
     "让值班助手'有据可查'：接入运维知识库，每条建议挂着出处，查不到就诚实转人工。",
     ["知识库切分（500字+10%重叠）", "向量检索（Top-3）", "带引用标注的生成", "无据可查时拒绝回答"],
     ["切分粒度与重叠", "检索双路（关键词+向量）", "幻觉治理三闸"],
     ["切完抽样人审5块", "检索分与生成分分开评", "低分拒答是加分项不是失败"],
     "M4-2"),
    ("P13", "多泵站检修调度模拟器", 3,
     "三台泵站抢一个检修班。用强化学习让调度策略自己学出来，奖励函数=老周的管理哲学。",
     ["gym风格仿真环境接入/扩展", "奖励函数设计与钻空子测试", "Q-learning或调度规则基线对比", "训练曲线与策略解读报告"],
     ["状态-动作-奖励三要素", "奖励塑形与防作弊", "仿真先行原则"],
     ["奖励写歪模型就歪——过钻空子测试", "课程表：先易后难", "仿真指标≠真机指标要声明"],
     "M5-1"),
    ("P14", "传感器数据异常检测哨兵", 2,
     "不靠历史标签，用无监督方法当'哨兵'：谁的数据点不像'大多数'，就记一笔。",
     ["IQR/3σ统计法基线", "K-Means距离/孤立森林对照", "异常事件时间线可视化", "误报率统计与阈值建议"],
     ["无监督异常检测两路线", "K-Means距离打分", "事件聚合（连发算一件）"],
     ["统计法找嫌疑、业务阈值定罪", "异常≠故障——要人工复核闭环", "哨兵要留审计日志"],
     "M1-1a+M2-1a延伸"),
    ("P15", "设备健康度评分卡生成器", 2,
     "把模型输出翻译成管理层语言：每台设备一张'体检卡'（0-100分+风险等级+建议动作）。",
     ["多特征加权评分模型", "风险三级映射（绿/黄/红）", "批量生成HTML/PDF评分卡", "评分口径文档化"],
     ["特征加权与归一化", "reportlab/HTML模板", "阈值业务化"],
     ["权重变化要评审（奖励函数同理）", "卡片要一屏读完", "红黄绿动作写清谁在多久做什么"],
     "M1-1b+M2-1a延伸"),
    ("P16", "产线日报自动生成机器人", 1,
     "每天早上8点前自动产出昨日生产日报：KPI+图+异常Top5，邮件可发、存档可查。",
     ["数据聚合与KPI计算（OEE等5指标）", "matplotlib三图自动嵌入", "reportlab排版PDF", "schedule定时或手动一键"],
     ["pandas聚合", "四段式日报模板", "自动化调度"],
     ["KPI口径要写进报告脚注", "图要有结论式标题", "失败要留日志可追"],
     "M1-1a+M4延伸"),
    ("P17", "焊缝缺陷检测数据集标注与增补工具", 2,
     "300张图不够用。做一个'标注质检+智能增补'小工具：查标注错误、按策略增补合成样本。",
     ["标注文件格式校验（框越界/类别错）", "标注分布统计报告", "几何变换增补（翻转/旋转/噪声）", "增补前后训练对照实验"],
     ["标注格式(PASCAL VOC/YOLO)", "数据增强策略", "对照实验设计"],
     ["增强只对训练集", "合成样本要人工抽查20%", "类别均衡是目标不是口号"],
     "M3-1+M3-2延伸"),
    ("P18", "模型服务化与压测小站", 3,
     "把训好的模型包成HTTP服务并压测：warmup多久？p95多少？并发撑得住吗？",
     ["Litestar/FastAPI推理接口", "输入schema校验（pydantic）", "压测脚本（并发/时长可配）", "p95/p99延迟报告+健康检查端点"],
     ["推理服务封装", "pydantic校验", "压测与延迟分位数"],
     ["先warmup再测", "p95比均值诚实", "/healthz要真推理一发"],
     "M3-2+pp课W8延伸"),
    ("P19", "工业AI知识问答考试系统", 2,
     "给本课程做一套复习自测系统：40题必答题库随机抽答、即时判分、错题解析（RAG检索课件原文）。",
     ["题库结构化（题干/选项/答案/解析/考点）", "随机组卷与判分", "错题关联课件原文（检索）", "成绩单导出"],
     ["JSON题库设计", "检索接入", "简单Web界面（streamlit）"],
     ["考点标签对齐1+X", "判分要防重复提交", "错题解析挂出处才可信"],
     "M4-2+Z延伸"),
    ("P20", "水泵选型与维护成本权衡计算器", 1,
     "老周的哲学变成工具：换泵、再撑、提前退役三种方案，哪个划算？输入参数自动算账。",
     ["成本模型参数化（停线/维修/新购）", "三方案对比计算与敏感性分析", "结果可视化（条形+盈亏平衡点）", "假设条件文档化"],
     ["成本建模", "matplotlib对比图", "敏感性分析"],
     ["系数改动要过'钻空子测试'", "假设写清楚否则结论无意义", "盈亏平衡点是汇报亮点"],
     "M5-1延伸"),
]

# ============ 通用章节 ============
WORKFLOW = """
## 四、软件工程流程（每组必须走完，缺项扣分）

| 阶段 | 产出物 | 检查点 |
|---|---|---|
| 1 需求分析 | 《需求规格.md》：用户故事≥5条（作为…我要…以便…）+验收标准 | 组内评审签字 |
| 2 方案设计 | 《设计说明.md》：架构图1张+数据流+模块划分+接口约定 | 技术负责人主讲15分钟组会 |
| 3 任务分解 | 分工表（见第五章模板）+里程碑（≥3个） | 每人认领写进commit |
| 4 编码实现 | 代码+单元测试≥5个+requirements.txt锁定版本 | CI或本地pytest全绿 |
| 5 测试验证 | 《测试报告.md》：用例表（输入/预期/实际/结论）≥10条 | 交叉测试（非本人写的模块） |
| 6 部署演示 | README含一键运行命令+演示脚本 | 现场克隆→装依赖→跑通 |
| 7 复盘答辩 | 《复盘.md》：踩坑3条+改进假设+贡献表 | 答辩当天提交 |

**Git规范**：feat/fix/docs/refactor/test前缀；每周≥3次commit；main分支保护+feature分支PR合并；
**仓库必含**：README（简介/架构图/运行步骤/截图）/ docs（上述全部md）/ data或README说明数据来源 /
tests / .gitignore。**缺README或不能一键运行 = 答辩直接扣20%**。
"""

TEAMWORK = """
## 五、小组分工模板（3-4人，角色可兼）

| 角色 | 职责 | 交付证据 |
|---|---|---|
| 组长/产品 | 需求与验收标准、进度与里程碑、对外沟通 | 需求规格.md、里程碑打卡记录 |
| 技术/后端 | 核心算法与数据管线、单元测试 | 代码+tests+commit史 |
| 数据/测试 | 数据准备与质检、用例设计与交叉测试 | 数据说明、测试报告.md |
| 展示/文档 | 架构图、PPT、演示脚本、复盘 | 设计说明.md、答辩PPT |

- 分工表冻结在README（姓名+角色+模块+commit比例），Git记录即铁证（69轮口径：git shortlog可查）；
- 允许双人结对一人多角，但**每人必须有可指认的模块与commit**——"一起做的"=答辩追问第一靶。

## 六、评分标准（100分，对应Z工单口径）

| 维度 | 分 | 评分要点 |
|---|---|---|
| 功能完成 | 30 | 需求逐条验收；一键运行；无崩溃 |
| 工程规范 | 20 | 目录结构/Git史/测试覆盖/requirements锁定 |
| 技术深度 | 20 | 决策有依据（对比实验/消融），不是"能跑就行" |
| 文档质量 | 15 | 需求/设计/测试/复盘四件套完整且互洽 |
| 答辩表现 | 15 | 四段论讲清+评委三问接得住+人人能讲自己模块 |
| 加分 | ±5 | 创新点（组合创新/场景创新）/真数据/超额完成 |

**难度红线**：所有项目CPU离线可跑（ai48环境），禁止依赖外网API付费服务（LLM用工具/mock_llm_server.py）。
"""


def render_project(p):
    no, name, star, story, reqs, tech, tips, src = p
    L = [f"### {no} {name}（难度{'★'*star}{'☆'*(3-star)}｜源起：任务块{src}）", ""]
    L.append(f"**场景**：{story}")
    L.append("")
    L.append("**需求清单**（验收以此逐条核对）：")
    for i, r in enumerate(reqs, 1):
        L.append(f"{i}. {r}")
    L.append("")
    L.append(f"**关键技术**：{'；'.join(tech)}")
    L.append("")
    L.append(f"**技能提醒（踩坑预警）**：{'；'.join(tips)}")
    L.append("")
    L.append("**环境**：conda activate ai48｜数据：包内脱敏数据集或自行生成（种子固定）｜**交付仓库**：GitHub或Gitee（二选一，提交仓库链接）")
    return "\n".join(L)


def main():
    out = []
    out.append("# 《AI应用基础（48课时版）》期末小组项目册（20选1）")
    out.append("")
    out.append("> 重庆两江智造集团·设备智能运维中心 期末实战选题册（71号轮编制）")
    out.append("> 3-4人一组·每组一题·先到先得（组长群内接龙锁定）·第13周选题·第15周答辩")
    out.append("> 全部项目CPU离线可跑（conda activate ai48）；**代码仓库上传GitHub或Gitee，仓库即档案袋**")
    out.append("")
    out.append("## 一、选题总览（难度★1=入门 ★2=标准 ★3=进阶；建议：拿过B层以上选★3）")
    out.append("")
    out.append("| 编号 | 项目名 | 难度 | 主技术域 | 源起任务块 |")
    out.append("|---|---|---|---|---|")
    dom = {"P01": "数据质量", "P02": "特征工程", "P03": "机器学习", "P04": "调参",
           "P05": "深度学习", "P06": "视觉", "P07": "时序", "P08": "迁移学习",
           "P09": "目标检测", "P10": "NLP", "P11": "LLM", "P12": "RAG",
           "P13": "强化学习", "P14": "无监督", "P15": "业务建模", "P16": "自动化",
           "P17": "数据工具", "P18": "服务化", "P19": "知识工程", "P20": "决策支持"}
    for (no, name, star, *_rest) in PROJECTS:
        src = _rest[-1]
        out.append(f"| {no} | {name} | {'★'*star} | {dom[no]} | {src} |")
    out.append("")
    out.append("## 二、选题三问（写进开题页）")
    out.append("")
    out.append("1. **数据从哪来？**（包内数据集/自行生成种子固定/公开数据集——三者必居其一且README说明）")
    out.append("2. **CPU跑得动吗？**（模型规模/输入尺寸/时长预算——超了就降配，不要硬扛）")
    out.append("3. **评分怎么算？**（先定评估指标与及格线，再动手写代码）")
    out.append("")
    out.append("## 三、20个项目详单")
    out.append("")
    for p in PROJECTS:
        out.append(render_project(p))
    out.append(WORKFLOW)
    out.append(TEAMWORK)
    out.append("## 七、答辩安排（第15周，与Z工单合流）")
    out.append("")
    out.append("- 每组8+5分钟（≤6组）或5+3分钟+视频预收（>6组）；双评委（教师+企业师傅）")
    out.append("- 答辩四段论：问题→方法→演示（现场克隆仓库跑通）→复盘")
    out.append("- 评委三问预演：数据哪来/指标可信吗/怎么落地")
    out.append("- **仓库现场克隆演示是硬要求**——只带PPT不带可运行仓库=演示0分")

    md = "\n".join(out)
    outdir = os.path.join(MAT, "05-AI应用基础48课时版")
    md_path = os.path.join(outdir, "期末小组项目册-20选1.md")
    open(md_path, "w", encoding="utf-8").write(md)
    print("md:", md_path, len(md), "chars")

    # docx
    from docx import Document
    from docx.shared import Pt, RGBColor, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    NAVY, ORANGE, GRAY = "14477D", "E8611A", "5D6D7E"

    def para(doc, text, size=10.5, bold=False, color=None, font="宋体",
             align=None, after=3, before=None):
        p_ = doc.add_paragraph()
        if align:
            p_.alignment = align
        p_.paragraph_format.space_after = Pt(after)
        if before is not None:
            p_.paragraph_format.space_before = Pt(before)
        r = p_.add_run(text)
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = font
        r._element.rPr.rFonts.set(qn('w:eastAsia'), font)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
        return p_

    def heading(doc, text, color=NAVY):
        para(doc, text, size=13, bold=True, color=color, font="黑体", after=4)

    def hline(doc, text, size=16):
        p_ = para(doc, text, size=size, bold=True, color=NAVY, font="黑体",
                  align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
        return p_

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    sec.left_margin = sec.right_margin = Cm(1.9)
    hline(doc, "《AI应用基础（48课时版）》期末小组项目册")
    para(doc, "20选1 · 3-4人/组 · GitHub或Gitee仓库交付 · 现场答辩",
         size=11, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    para(doc, "重庆两江智造集团·设备智能运维中心（71号轮编制）｜第13周选题·第15周答辩",
         size=9, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)

    heading(doc, "一、选题总览")
    t = doc.add_table(rows=len(PROJECTS) + 1, cols=5)
    t.style = "Table Grid"
    for ci, h in enumerate(("编号", "项目名", "难度", "主技术域", "源起")):
        r = t.cell(0, ci).paragraphs[0].add_run(h)
        r.font.bold = True
        r.font.size = Pt(9)
    for ri, (no, name, star, *_x) in enumerate(PROJECTS, 1):
        for ci, v in enumerate((no, name, "★" * star, dom[no], _x[-1])):
            r = t.cell(ri, ci).paragraphs[0].add_run(v)
            r.font.size = Pt(9)
    para(doc, "建议：拿过B层以上（含）的组选★3进阶题；★1题完成度要求更高（工程规范满分导向）。",
         size=9.5, color=GRAY, before=4)

    heading(doc, "二、选题三问（开题必答，写进README）")
    para(doc, "1. 数据从哪来？（包内数据集/自行生成种子固定/公开数据集，README必须说明）", size=10)
    para(doc, "2. CPU跑得动吗？（模型规模/输入尺寸/时长预算，超了降配不硬扛）", size=10)
    para(doc, "3. 评分怎么算？（先定指标与及格线再动手）", size=10)

    heading(doc, "三、项目详单（20个）")
    for (no, name, star, story, reqs, tech, tips, src) in PROJECTS:
        para(doc, f"{no} {name}（难度{'★'*star}｜源起：{src}）", size=12, bold=True,
             color=ORANGE, font="黑体", before=6, after=2)
        para(doc, "场景：" + story, size=10)
        para(doc, "需求清单（验收逐条核对）：", size=10, bold=True, after=1)
        for i, r_ in enumerate(reqs, 1):
            para(doc, f"  {i}. {r_}", size=10, after=0)
        para(doc, "关键技术：" + "；".join(tech), size=10, after=0)
        para(doc, "技能提醒：" + "；".join(tips), size=10, color="B9770E", after=0)
        para(doc, "环境：conda activate ai48｜交付：GitHub或Gitee仓库链接", size=9, color=GRAY)

    heading(doc, "四、软件工程流程（缺项扣分）")
    t2 = doc.add_table(rows=8, cols=3)
    t2.style = "Table Grid"
    rows = [("阶段", "产出物", "检查点"),
            ("1 需求分析", "需求规格.md（用户故事≥5+验收标准）", "组内评审签字"),
            ("2 方案设计", "设计说明.md（架构图+数据流+接口）", "组会主讲15分钟"),
            ("3 任务分解", "分工表+里程碑≥3个", "每人认领写进commit"),
            ("4 编码实现", "代码+单测≥5+requirements锁定", "pytest全绿"),
            ("5 测试验证", "测试报告.md（用例≥10）", "交叉测试"),
            ("6 部署演示", "README一键运行+演示脚本", "现场克隆跑通"),
            ("7 复盘答辩", "复盘.md（踩坑3+贡献表）", "答辩提交")]
    for ri, row in enumerate(rows):
        for ci, v in enumerate(row):
            r = t2.cell(ri, ci).paragraphs[0].add_run(v)
            r.font.size = Pt(9)
            r.font.bold = ri == 0
    para(doc, "Git规范：feat/fix/docs前缀；每周≥3次commit；main保护+PR合并。仓库必含README/docs/tests/.gitignore。缺README或不能一键运行=扣20%。",
         size=9.5, color="C0392B", before=4)

    heading(doc, "五、分工模板（3-4人）")
    para(doc, "组长/产品（需求+里程碑）· 技术后端（算法+单测）· 数据/测试（数据+交叉测试）· 展示/文档（架构图+PPT+复盘）。"
              "分工表冻结在README，Git记录即铁证；每人必须有可指认的模块与commit。", size=10)

    heading(doc, "六、评分标准（100分）")
    for k, v in [("功能完成30", "逐条验收/一键运行/无崩溃"), ("工程规范20", "结构/Git史/测试/依赖锁定"),
                 ("技术深度20", "对比实验与决策依据"), ("文档质量15", "四件套完整互洽"),
                 ("答辩表现15", "四段论+三问接得住+人人能讲"), ("加分±5", "创新点/真数据/超额")]:
        para(doc, f"{k}：{v}", size=10, after=1)

    heading(doc, "七、答辩安排（第15周·与Z工单合流）")
    para(doc, "8+5分钟（≤6组）/5+3+视频预收（>6组）；双评委；四段论；评委三问预演。"
              "现场克隆仓库演示是硬要求——只带PPT不带可运行仓库=演示0分。", size=10)

    docx_path = os.path.join(outdir, "期末小组项目册-20选1.docx")
    doc.save(docx_path)
    print("docx:", docx_path)


if __name__ == "__main__":
    main()
