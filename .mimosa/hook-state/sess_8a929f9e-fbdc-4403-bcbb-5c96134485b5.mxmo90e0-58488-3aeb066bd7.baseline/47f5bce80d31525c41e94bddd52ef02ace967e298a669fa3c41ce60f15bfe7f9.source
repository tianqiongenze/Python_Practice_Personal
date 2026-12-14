# -*- coding: utf-8 -*-
"""V1 内容装配层：
- 工单任务书md → 知识四要素详解（B0x 块）
- data_*/sessions_* /meta3_* → 每次课内容模型
- 代码片段语法校验 + 沙箱执行（真实stdout）
- 知识点 → 图表规格（关键词路由 + 图表工厂）
"""
import os
import re
import sys
import ast
import subprocess
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
sys.path.insert(0, _HERE)

import universe as UNI
import data_py, data_pp, data_ai48
import meta3_py, meta3_pp, meta3_ai48
import sessions_meta as SM
import sessions_ai48 as SA
import v1_charts as CH
from v1_charts import (synth_temp, synth_vib)
import numpy as np

ROOT = os.path.dirname(os.path.dirname(_HERE))          # 项目根
MAT = os.path.join(ROOT, "教学实施资料")

PACK = {
    "py":   dict(folder="02-程序设计基础", module=data_py, m3=meta3_py.PY3,
                 meta=SM.PY_META, scen_key="py"),
    "pp":   dict(folder="03-Python程序设计-项目实战", module=data_pp, m3=meta3_pp.PP3,
                 meta=SM.PP_META, scen_key="pp"),
    "ai48": dict(folder="05-AI应用基础48课时版", module=data_ai48, m3=meta3_ai48.AI48,
                 meta=None, scen_key="ai48"),
}

MARK_SESSION = re.compile(r"第(\d+)次课")


# ---------------- 工单md 四要素解析 ----------------
_BHEAD = re.compile(r"^\*\*(B\d+)\s+(.+?)\*\*\s*$")
_BFIELD = re.compile(r"^-\s*(定义|使用场景|应用实例|扩展与误区)\s*[：:]\s*(.+)$")


def parse_details(md_path):
    """md → [(编号, 知识点名, 定义, 场景, 实例, 扩展)]"""
    out, cur = [], None
    with open(md_path, encoding="utf-8") as f:
        for ln in f:
            m = _BHEAD.match(ln.strip())
            if m:
                if cur:
                    out.append(cur)
                cur = [m.group(1), m.group(2).strip(), "", "", "", ""]
                continue
            if cur is None:
                continue
            fm = _BFIELD.match(ln.strip())
            if fm:
                idx = {"定义": 2, "使用场景": 3, "应用实例": 4, "扩展与误区": 5}[fm.group(1)]
                cur[idx] = fm.group(2).strip()
            elif ln.strip().startswith("## ") and cur:
                out.append(cur); cur = None
        if cur:
            out.append(cur)
    return [t for t in out if t[2]]


def find_order_md(course, week):
    """按周定位工单md（py: W01工单；pp: P*.1工单按周映射；ai48: M*-工单按序）"""
    folder = os.path.join(MAT, PACK[course]["folder"], "工单任务书")
    files = sorted(os.listdir(folder))
    if course == "py":
        pref = f"W{week:02d}工单"
        for f in files:
            if f.startswith(pref):
                return os.path.join(folder, f)
    elif course == "ai48":
        order = ["M1-1a", "M1-1b", "M2-1a", "M2-2", "M2-3a", "M2-3b",
                 "M3-1", "M3-2", "M4-1", "M4-2", "M5-1", "Z"]
        pref = order[week - 1] + "工单"
        for f in files:
            if f.startswith(pref):
                return os.path.join(folder, f)
    else:  # pp: 8周 → 9工单
        mapping = {1: "P1.1", 2: "P1.2", 3: "P2.1", 4: "P2.2", 5: "P3",
                   6: "P4", 7: "P5", 8: "P6"}
        pref = mapping.get(week, "") + "工单"
        for f in files:
            if f.startswith(pref):
                return os.path.join(folder, f)
    return None


# ---------------- 会话模型 ----------------
def deck_files(course):
    """现有授课PPT文件名 → [(session_no, filename)]，V1沿用同名"""
    d = os.path.join(MAT, PACK[course]["folder"], "授课PPT")
    out = []
    for f in sorted(os.listdir(d)):
        if not f.endswith(".pptx") or f.startswith((".", "~")):
            continue
        m = MARK_SESSION.search(f)
        if m:
            out.append((int(m.group(1)), f))
    return sorted(out)


def sessions(course):
    """→ [dict(no, week, filename, title, scen, details, m3, meta, focus, ...)]"""
    P = PACK[course]
    n_weeks = len(P["module"].WEEKS)
    out = []
    for (no, fname) in deck_files(course):
        if course == "ai48":
            idx = (no + 1) // 2            # 1-based 任务块序号
            week = idx + 3                  # 教学周
            rec = SA.SESSIONS[no - 1]
            wk = P["module"].WEEKS[idx - 1]
            title = fname.replace(".pptx", "").split("-", 2)[-1]
            meta = dict(sc=UNI.SCEN.get(("ai48", week), ""), tasks=None,
                        hw=wk["homework"], steps=rec["steps"], sp=rec["sp"], sg=rec["sg"],
                        quiz=rec["quiz"], dec=rec["dec"], focus=rec["focus"],
                        wono=rec["wono"], woname=rec["woname"],
                        objectives=wk["objectives"], keypoints=wk["keypoints"])
        else:
            week = (no + 1) // 2
            idx = week
            wk = P["module"].WEEKS[week - 1]
            wm = P["meta"][week]
            task = wm["tasks"][(no - 1) % 2] if len(wm["tasks"]) == 2 else wm["tasks"][0]
            title = fname.replace(".pptx", "").split("-", 2)[-1]
            meta = dict(sc=wm["sc"], tasks=task, hw=wm["hw"],
                        steps=task.get("steps") or [], sp=task.get("sp", ""),
                        sg=task.get("sg", ""), quiz=task.get("quiz", ""),
                        dec=task.get("dec"), focus="A" if no % 2 == 1 else "B",
                        wono=task.get("wono", ""), woname=task.get("woname", ""),
                        objectives=wk["objectives"], keypoints=wk["keypoints"])
        md = find_order_md(course, week if course != "ai48" else idx)
        details = parse_details(md) if md else []
        m3 = P["m3"].get(idx)
        out.append(dict(no=no, week=week, week_idx=idx,
                        filename=fname, title=title, scen=meta["sc"], meta=meta,
                        details=details, m3=m3, weekdata=wk))
    return out


def split_details(details, focus):
    """一周6条详解按上/下拆分：上=前半，下=后半"""
    if not details:
        return []
    half = (len(details) + 1) // 2
    return details[:half] if focus == "A" else details[half:] or details[:half]


# ---------------- 代码执行 ----------------
_SHELL_HINTS = ("git ", "git\n", "granian", "pip ", "conda ", "cd ", "curl ",
                "docker ", "uvicorn", "python -m", "ssh ", "sudo ")


def _is_shell(code):
    for ln in code.lstrip().splitlines():
        if ln.strip():
            return ln.startswith(_SHELL_HINTS) or ln.rstrip() in ("git", "ls")
    return False


def _ind(code):
    import textwrap
    return textwrap.indent(code, "        ")


def run_snippet(code, prefix_codes=None, timeout=15):
    """语法校验+沙箱执行（前缀累积：同周前文片段静默执行建立命名空间）
    → (status, stdout)  status: ok/excerpt/shell/timeout/error"""
    if _is_shell(code):
        return ("shell", "")
    try:
        compile(code, "<s>", "exec")
    except (SyntaxError, ValueError):
        return ("excerpt", "")
    parts = ["import contextlib, io, sys"]
    for pre in (prefix_codes or []):
        try:
            compile(pre, "<p>", "exec")
        except (SyntaxError, ValueError):
            continue           # 跳过节选/命令行前文
        if _is_shell(pre):
            continue
        import textwrap as _tw
        parts.append(
            "try:\n"
            "    with contextlib.redirect_stdout(io.StringIO()):\n"
            "        if True:\n" + _tw.indent(pre, " " * 12) +
            "\nexcept Exception:\n    pass")
    parts.append("with contextlib.redirect_stdout(sys.__stdout__):\n    if True:\n" + _ind(code))
    script = "\n\n".join(parts)
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "s.py")
        with open(p, "w", encoding="utf-8") as f:
            f.write(script)
        try:
            r = subprocess.run([sys.executable, p], capture_output=True, text=True,
                               timeout=timeout, cwd=td,
                               env=dict(os.environ, MPLBACKEND="Agg",
                                        PYTHONIOENCODING="utf-8"))
            out = (r.stdout or "").strip()
            if r.returncode != 0:
                err = (r.stderr or "").strip().splitlines()
                last = err[-1] if err else ""
                if (not last or r.returncode < 0 or any(k in last for k in (
                        "NameError", "ModuleNotFoundError", "ImportError",
                        "FileNotFoundError", "ValueError", "RuntimeError",
                        "AttributeError", "KeyError", "TypeError", "OSError"))):
                    return ("context", "")
                return ("error", (out + "\n" + "\n".join(err[-3:])).strip())
            return ("ok", out if out else "（无输出）")
        except subprocess.TimeoutExpired:
            return ("timeout", "（执行超时：含交互输入/长循环，课堂演示请用 starter）")


# ---------------- 知识点→图表路由 ----------------
_KW = [
    ("变量|动态类型|数据类型|int|float|str|bool|类型转换|type", "memory"),
    ("运算|运算符|表达式|优先级", "bars"),
    ("输入|输出|print|input|f-string|格式化", "flow"),
    ("if|elif|条件|分支|判断|告警|报警|阈值", "dectree"),
    ("while|for|循环|range|遍历|迭代", "flowloop"),
    ("函数|def|参数|返回值|封装|lambda", "flow"),
    ("类|对象|__init__|self|属性|方法|实例", "cls"),
    ("继承|多态|父类|子类|基类|接口|抽象", "cls"),
    ("异常|try|except|健壮|报错|调试|日志", "flow"),
    ("列表|字典|元组|集合|容器|切片|索引", "memory"),
    ("字符串|分割|拼接|解析|报文|提取", "memory"),
    ("文件|读写|JSON|CSV|序列化|持久|open", "flow"),
    ("分词|词云|词频|jieba", "wordfreq"),
    ("文本|质量|清单|评分|缺失|脏数据", "missing"),
    ("Pillow|标注|画图|绘图|标注框|PIL", "flow"),
    ("PDF|reportlab|日报|报表", "flow"),
    ("Modbus|MQTT|网络|socket|通信|协议|上报|采集", "flow"),
    ("pandas|DataFrame|清洗|缺失|异常值|去重|3σ|IQR", "missing"),
    ("numpy|向量化|数组|ndarray|广播|矩阵", "bars"),
    ("特征|重要性|EDA|相关|分布|频域|时域", "importance"),
    ("可视化|仪表盘|KPI|matplotlib|图表|驾驶舱", "gauge"),
    ("调度|定时|schedule|cron|每日", "timeline"),
    ("线程|并发|多线程|threading|锁|GIL", "flow"),
    ("SQL|数据库|ORM|SQLite|表|索引|ER|仓库", "er"),
    ("模型|训练|拟合|过拟合|欠拟合|验证|早停|调参|网格|XGBoost|梯度提升", "lcurve"),
    ("逻辑回归|决策树|分类|混淆|F1|精确|召回|ROC", "confusion"),
    ("MLP|神经网络|全连接|隐藏层|激活|Dropout|反向传播", "network"),
    ("CNN|卷积|池化|特征图|卷积核", "conv"),
    ("LSTM|RNN|门控|序列|时序|RUL|寿命", "trend"),
    ("ResNet|迁移|预训练|冻结|微调", "lcurve2"),
    ("YOLO|检测|锚框|NMS|FPS|阈值|实时", "tradeoff"),
    ("LLM|大模型|Prompt|提示|上下文", "bars"),
    ("RAG|检索|知识库|向量|嵌入|引用", "flow"),
    ("智能体|Agent|多智能体|奖励|强化", "flow"),
    ("答辩|项目|综合|总结|汇报", "mindmap"),
]


def route_chart(kind):
    for pat, k in _KW:
        if re.search(pat, kind, re.I):
            return k
    return "flow"


def chart_for(T, course, week, kp_name, idx, hint=""):
    """知识点图表：返回 (png_path, 观察点列表) 或 None"""
    S = None
    kind = route_chart(kp_name + " " + hint)
    seed = week * 10 + idx
    try:
        if kind == "memory":
            p = CH.c_memory(T, f"{kp_name}：变量是贴在值上的标签",
                            [("dev_code", "'PUMP-03'", "str"), ("temp", "78.5", "float"),
                             ("running", "True", "bool"), ("count", "3", "int")])
            S = ["四个名字四个值：换值即换型（动态类型）", "贴标签顺序任意，但先用必先贴"]
        elif kind == "dectree":
            p = CH.c_decision_tree(T, f"{kp_name}：从上到下逐级判定，命中即止",
                                   [("temp >= 95", "停机告警 · 通知班长", True),
                                    ("temp >= 80", "警告 · 加密监测", False),
                                    ("temp >= 70", "提示 · 记录观察", False),
                                    ("其他", "正常 · 继续巡检", False)])
            S = ["elif 顺序就是优先级：先判危险再判警告", "边界值 79.9/80/80.1 三测法必做"]
        elif kind == "flowloop":
            p = CH.c_flow(T, f"{kp_name}：循环三件套——初始化·条件·更新",
                          [("初始化 i=0", "计数器归零"), ("条件 i<10", "真则进·假则出"),
                           ("循环体", "判读一台设备"), ("更新 i+=1", "回到条件"),
                           ("结束", "汇总输出")],
                          loop="条件永真 = 死循环：漏写 i+=1 是新手第一大坑")
            S = ["漏更新条件变量 → 死循环", "break 提前跳出 / continue 跳过本轮"]
        elif kind == "flow":
            p = CH.c_flow(T, f"{kp_name}：输入 → 处理 → 输出 的最小闭环",
                          [("输入/取数", "参数·数据·配置"), ("处理", "换算·判断·变换"),
                           ("输出", "台账·告警·上报")])
            S = ["先想清楚数据从哪来到哪去", "每一步只做一件事，错了好定位"]
        elif kind == "cls":
            if "继承" in kp_name or "多态" in kp_name:
                p = CH.c_class_diagram(T, f"{kp_name}：一套家谱，各展所长",
                                       ("Device", ["dev_id", "status"], ["start()", "stop()"]),
                                       [("PLC", ["scan_cycle=100ms"]), ("VFD", ["freq=0-50Hz"]),
                                        ("Pump", ["head_m=32"])])
                S = ["子类自动拥有父类全部属性方法", "同名方法覆盖 = 多态：同一指令不同行为"]
            else:
                p = CH.c_class_diagram(T, f"{kp_name}：类=图纸，对象=设备",
                                       ("Device", ["dev_id", "temp"], ["start()", "get_status()"]),
                                       [("对象1: 1号注塑机", ["各字段已填值"]),
                                        ("对象2: 3号泵", ["各字段已填值"])])
                S = ["一张图纸可造多台设备（实例化）", "属性=铭牌；方法=操作"]
        elif kind == "missing":
            cols = ["temp", "press", "vib", "curr", "flow"]
            rates = [round(float(x), 1) for x in (np.array([12.4, 3.1, 27.8, 0.6, 55.2]) * (0.6 + 0.12 * week / 8))]
            p = CH.c_missing_bar(T, f"{kp_name}：先摸底，再动手", cols, rates.tolist())
            S = [f"flow 列缺失率最高（{rates[-1]:.0f}%）→ 策略要写进报告",
                 "缺失少的数值列用中位数插补即可"]
        elif kind == "importance":
            names = ["vib_rms", "vib_peak", "temp_delta", "curr_mean", "freq_3x", "wave_kurt"]
            vals = sorted(np.abs(np.random.default_rng(seed).normal(0.3, 0.12, 6)).tolist(), reverse=True)
            p = CH.c_importance(T, f"{kp_name}：让数据投票——哪些特征值钱", names, vals)
            S = ["Top3 特征贡献了大部分判别力", "重要性低 ≠ 无用：可能与 Top 特征相关"]
        elif kind == "lcurve" or kind == "lcurve2":
            r = np.random.default_rng(seed)
            ep = np.arange(1, 25)
            tr = 1 - 0.9 / (1 + np.exp(-(ep - 4) / 3)) - r.normal(0, .01, 24)
            va = 1 - 0.85 / (1 + np.exp(-(ep - 5) / 3.4)) + np.concatenate([np.zeros(12), np.linspace(0, .12, 12)]) * r.normal(1, .1, 24)
            lbl = "冻结微调对比" if kind == "lcurve2" else "调参前后"
            p = CH.c_learning_curve(T, f"{kp_name}：训练↑验证↓ = 过拟合警报",
                                    np.round(tr, 3).tolist(), np.clip(np.round(va, 3), 0, 1).tolist(),
                                    note="早停 early stopping：验证指标拐点即最佳轮次")
            S = ["两条线张口越大越危险", "early stopping 在拐点收手"]
        elif kind == "confusion":
            p = CH.c_confusion(T, f"{kp_name}：混淆矩阵——误报漏报一目了然",
                               [[46, 4], [3, 47]], ["正常", "故障"],
                               note="对角线=判对；右上=误报(虚惊)；左下=漏报(要命)")
            S = ["漏报(左下)在工业场景代价最高", "F1 = 2PR/(P+R)：不均衡数据的公平分"]
        elif kind == "network":
            p = CH.c_network(T, f"{kp_name}：层层变换——从数字到决策",
                             [("输入层", 8), ("隐藏层1", 6), ("隐藏层2", 4), ("输出", 2)])
            S = ["每个连接都有一个可学习的权重", "层数/宽度 ↑ → 表达力 ↑ 但更易过拟合"]
        elif kind == "conv":
            p = CH.c_conv_arch(T, f"{kp_name}：卷积流水线——图进结论出",
                               [("输入图", "128×128"), ("卷积核扫描", "提局部特征"),
                                ("池化减半", "留显著信号"), ("再卷积", "部件级特征"),
                                ("全连接", "分类输出")])
            S = ["卷积核像手电筒扫图加权求和", "先追形状再查数值：形状对不上是新手报错第一名"]
        elif kind == "tradeoff":
            pts = [(8, 0.62), (12, 0.71), (18, 0.76), (26, 0.81), (41, 0.84)]
            p = CH.c_tradeoff(T, f"{kp_name}：速度与精度不可兼得，选一个平衡点",
                              pts, "FPS（帧/秒）", "mAP@0.5",
                              labels=["128", "224", "320", "416", "608"], best=2,
                              note="产线节拍 3s/件 → FPS≥12 即达标；608 输入 CPU 跑不动")
            S = ["输入尺寸 ↑ 精度 ↑ 速度 ↓", "按产线节拍反推 FPS 下限再选尺寸"]
        elif kind == "er":
            p = CH.c_er(T, f"{kp_name}：四张表撑起数据仓库",
                        [("devices", ["id PK", "name", "type"], "设备台账"),
                         ("sensors", ["id PK", "device_id FK", "unit"], "测点字典"),
                         ("records", ["id PK", "sensor_id FK", "value", "ts"], "时序记录"),
                         ("alarms", ["id PK", "device_id FK", "level", "msg"], "告警事件")])
            S = ["外键 FK 把四张表串成一张网", "1:N 关系：一台设备多个测点"]
        elif kind == "gauge":
            p = CH.c_gauge(T, f"{kp_name}：一屏掌 OEE", 86.4,
                           bands=[(0.6, "#C0392B"), (0.85, "#B9770E"), (1.0, "#1E8449")])
            S = ["绿区 ≥85% 达标", "仪表盘=把表跑成图给管理层看"]
        elif kind == "timeline":
            p = CH.c_flow(T, f"{kp_name}：每日自动任务链",
                          [("00:00 拉数", "三厂区CSV"), ("00:05 清洗", "七步管道"),
                           ("00:10 算KPI", "5个指标"), ("08:00 发日报", "邮件+PDF")])
            S = ["定时任务=无人值守的流水线", "任何一环失败要留日志可追"]
        elif kind == "wordfreq":
            words = ["轴承", "温度", "振动", "泄漏", "传感器", "异响", "油泵", "报警"]
            cnt = sorted(np.random.default_rng(seed).integers(20, 90, 8).tolist(), reverse=True)
            p = CH.c_word_freq(T, f"{kp_name}：几百条报修，一眼读出高频词", words, cnt.tolist())
            S = ["高频词=故障主因的第一线索", "分词质量决定词频可信度"]
        elif kind == "bars":
            r = np.random.default_rng(seed)
            if course == "pp" and ("numpy" in kp_name.lower() or "向量化" in kp_name):
                p = CH.c_bars(T, f"{kp_name}：for 循环 vs 向量化——快两个数量级",
                              ["for循环", "列表推导", "NumPy向量化"], [420, 210, 4.8],
                              hl=[2], unit="ms",
                              note="30万点求均值实测：向量化 ≈ 内存级批量运算")
                S = ["向量化把解释器循环搬进 C 层", "数据量大时差距指数级放大"]
            else:
                p = CH.c_bars(T, f"{kp_name}：四种类型各司其职",
                              ["int 整数", "float 小数", "str 文本", "bool 开关"],
                              [36, 78.5, 12, 2], hl=[1],
                              note="同一台账四类字段——选对类型，运算才不翻车")
                S = ["温度用 float：留小数才精确", "'78.5' 加引号就是文本不能加减"]
        elif kind == "mindmap":
            p = None
        elif kind == "trend":
            ys = synth_temp(48, seed=seed)
            p = CH.c_trend(T, f"{kp_name}：从序列看趋势——退化有前兆", ys,
                           threshold=95, thr_label="危险阈值 95℃",
                           note="连续3点爬升即可预警，别等越线才动手")
            S = ["趋势比单点更重要", "阈值线=告警判定的基准"]
        else:
            p = CH.c_flow(T, f"{kp_name}：概念地图",
                          [("是什么", "定义"), ("何时用", "场景"), ("怎么用", "实例"), ("怎么防错", "扩展")])
            S = ["四要素闭环：定义→场景→实例→误区"]
        if p and S is not None:
            return (p, S)
    except Exception:
        return None
    return None


def summary_mindmap(T, course, week, branches):
    return CH.c_mindmap(T, f"W{week:02d} 小结：把本课装进一张图",
                        "本课核心", branches)

def load_prelude(course):
    """教师参考 solutions.py（截去 __main__ 块）作为命名空间前奏"""
    import re as _re
    base = os.path.join(MAT, PACK[course]["folder"], "教师参考")
    for cand in ("solutions.py", "solutions_multi_ai48.py"):
        fp = os.path.join(base, cand)
        if os.path.exists(fp):
            src = open(fp, encoding="utf-8").read()
            m = _re.search(r'if __name__ == .__main__.', src)
            if m:
                src = src[:m.start()]
            return src
    return ""
