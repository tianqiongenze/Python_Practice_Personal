# -*- coding: utf-8 -*-
"""16 周实训总生成器：
① 脚本落盘 07-每周Python代码/
② pp03 真跑捕获输出 → 终端风格截图 PNG
③ notebook 三件套（学生版/教师版/教师版_executed）
④ 工程化项目目录 08-工程化项目/
用法：/opt/anaconda3/envs/pp03/bin/python build.py
"""
import os, sys, io, json, base64, re, subprocess, contextlib, traceback
import json as _json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # 工具/ 目录（gen_weekdocs）
from kit_a import META_A, SCRIPTS_A
from kit_b import META_B, SCRIPTS_B

BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DIR_CODE = os.path.join(BASE, "07-每周Python代码")
DIR_NB = os.path.join(BASE, "06-Jupyter实训")
DIR_PROJ = os.path.join(BASE, "08-工程化项目")
DIR_SHOT = os.path.join(BASE, "05-PPT素材图", "runshots")
PY = "/opt/anaconda3/envs/pp03/bin/python"
for d in (DIR_CODE, DIR_NB, DIR_PROJ, DIR_SHOT):
    os.makedirs(d, exist_ok=True)

META = {**META_A, **META_B}
SCRIPTS = {**SCRIPTS_A, **SCRIPTS_B}


# ---------- ① 落盘 ----------
def write_scripts():
    for wk in range(1, 17):
        p = os.path.join(DIR_CODE, f"W{wk:02d}_{META[wk]['proj']}.py")
        open(p, "w", encoding="utf-8").write(SCRIPTS[wk])
    print(f"[1] 已落盘 {len(SCRIPTS)} 个实训脚本 → 07-每周Python代码/")


# ---------- ② 真跑 + 终端截图 ----------
def render_shot(week, text, savefig_hint=False):
    """把 stdout 渲染成终端风格 PNG"""
    lines = text.splitlines()
    if len(lines) > 42:
        lines = lines[:40] + ["……（后略，完整输出见 notebook executed 版）"]
    text = "\n".join(lines)
    fig_h = max(2.2, 0.21 * len(lines) + 0.5)
    fig = plt.figure(figsize=(10.8, fig_h), facecolor="#0F172A")
    fig.text(0.012, 0.985, f"● ● ●  W{week:02d} 实训真实运行记录 — pp03 环境实测", color="#7DD3FC",
             fontsize=8.5, family="PingFang SC", va="top")
    fig.text(0.016, 0.955, text, color="#E2E8F0", fontsize=8.3, family=["Menlo", "PingFang SC"], va="top",
             linespacing=1.42)
    out = os.path.join(DIR_SHOT, f"W{week:02d}_run.png")
    fig.savefig(out, dpi=140, facecolor="#0F172A", bbox_inches="tight")
    plt.close(fig)
    return out


def run_scripts():
    outs = {}
    for wk in range(1, 17):
        name = f"W{wk:02d}_{META[wk]['proj']}.py"
        p = os.path.join(DIR_CODE, name)
        r = subprocess.run([PY, name], cwd=DIR_CODE, capture_output=True, text=True, timeout=300)
        log = r.stdout + ("\n[stderr] " + r.stderr if r.returncode != 0 else "")
        outs[wk] = dict(rc=r.returncode, log=log)
        render_shot(wk, log if log.strip() else "(无输出)")
        flag = "OK " if r.returncode == 0 else "ERR"
        print(f"[2] {flag} W{wk:02d} rc={r.returncode} 输出 {len(r.stdout.splitlines())} 行")
        if r.returncode != 0:
            print("    ---- stderr 前 12 行 ----")
            print("\n".join(r.stderr.splitlines()[:12]))
    return outs


# ---------- ③ notebook ----------
def split_cells(script_text):
    """按 jupytext 分隔符切 cell → [(type, source)]"""
    cells, cur_type, cur = [], None, []
    for line in script_text.splitlines():
        if line.startswith("# %% [markdown]"):
            if cur: cells.append((cur_type, "\n".join(cur)))
            cur_type, cur = "markdown", []
            continue
        if line.startswith("# %%"):
            if cur: cells.append((cur_type, "\n".join(cur)))
            cur_type, cur = "code", []
            continue
        cur.append(line)
    if cur: cells.append((cur_type, "\n".join(cur)))
    out = []
    for t, s in cells:
        s = s.strip("\n")
        if t == "markdown":
            s = "\n".join(l[2:] if l.startswith("# ") else (l[1:] if l.startswith("#") else l)
                          for l in s.splitlines())
        if s.strip():
            out.append((t, s))
    return out


def hollow(cells):
    """学生版挖空：#@ANS 提示 ... #@END → TODO 注释"""
    out = []
    for t, s in cells:
        if t != "code":
            out.append((t, s)); continue
        lines, res, i = s.splitlines(), [], 0
        while i < len(lines):
            m = re.match(r"\s*#@ANS\s*(.*)", lines[i])
            if m:
                hint = m.group(1).strip() or "完成该步骤"
                i += 1
                block = []
                while i < len(lines) and not re.match(r"\s*#@END", lines[i]):
                    block.append(lines[i]); i += 1
                i += 1  # skip #@END
                res.append(f"# TODO(学生)：{hint}（参考实现见教师版）")
                res.append("...  # 请在此完成")
            else:
                res.append(lines[i]); i += 1
        out.append((t, "\n".join(res)))
    return out


def nb_json(cells, executed=False):
    def src(s):
        return [l + "\n" for l in s.splitlines()]
    nb_cells = []
    for t, s in cells:
        if t == "markdown":
            nb_cells.append({"cell_type": "markdown", "metadata": {}, "source": src(s)})
        else:
            nb_cells.append({"cell_type": "code", "execution_count": None, "metadata": {},
                             "outputs": [], "source": src(s)})
    return {"cells": nb_cells,
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python", "version": "3.12.11"}},
            "nbformat": 4, "nbformat_minor": 5}


def exec_cells(cells, cwd, file_hint):
    """执行 code cells：捕获 stdout + matplotlib 图 → outputs"""
    import matplotlib
    matplotlib.use("Agg")
    g = {"__file__": file_hint, "__name__": "__main__"}
    nb_cells = []
    exec_count = 0
    for t, s in cells:
        if t == "markdown":
            nb_cells.append(("markdown", s, None)); continue
        exec_count += 1
        buf_out = io.StringIO()
        # 移除 jupytext/ANS 标记行
        code = "\n".join(l for l in s.splitlines() if not l.startswith("#@ANS") and not l.startswith("#@END"))
        plt.close("all")
        err = None
        try:
            with contextlib.redirect_stdout(buf_out):
                exec(compile(code, file_hint, "exec"), g)
        except Exception:
            err = traceback.format_exc(limit=3)
        outputs = []
        if buf_out.getvalue():
            outputs.append({"output_type": "stream", "name": "stdout",
                            "text": [l + "\n" for l in buf_out.getvalue().splitlines()]})
        figs = [plt.figure(n) for n in plt.get_fignums()]
        for f in figs:
            bio = io.BytesIO()
            f.savefig(bio, format="png", dpi=110, bbox_inches="tight")
            outputs.append({"output_type": "display_data",
                            "data": {"image/png": base64.b64encode(bio.getvalue()).decode()},
                            "metadata": {}})
        plt.close("all")
        if err:
            outputs.append({"output_type": "error", "ename": "Exception", "evalue": err.splitlines()[-1],
                            "traceback": err.splitlines()})
        nb_cells.append(("code", s, (exec_count, outputs)))
    return nb_cells


def save_nb(path, cells_built):
    nb = {"cells": [], "metadata": nb_json([("markdown", "x")])["metadata"],
          "nbformat": 4, "nbformat_minor": 5}
    for item in cells_built:
        if item[0] == "markdown":
            nb["cells"].append({"cell_type": "markdown", "metadata": {},
                                "source": [l + "\n" for l in item[1].splitlines()]})
        else:
            _, s, ec = item
            nb["cells"].append({"cell_type": "code", "execution_count": ec[0] if ec else None,
                                "metadata": {}, "outputs": ec[1] if ec else [],
                                "source": [l + "\n" for l in s.splitlines()]})
    _json.dump(nb, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def build_notebooks(run_logs):
    from gen_weekdocs import WK
    for wk in range(1, 17):
        m = META[wk]
        wkdoc = WK[wk]
        head_md = (f"## 本周国标与架构衔接（软件工程流程）\n"
                   f"- **GB/T 8566 过程**：{wkdoc['gbt']}\n"
                   f"- **TOGAF ADM 阶段**：{wkdoc['togaf']}\n"
                   f"- **工程文档四件套**：`08-工程化项目/W{wk:02d}-{wkdoc['proj']}/docs/`"
                   f"（D1 需求规格 GB/T 9385 · D2 设计说明 · D3 测试用例与报告 GB/T 9386 · D4 交付验收单 GB/T 25000.10）\n"
                   f"- **实训分层**：基础层（必做）→ 进阶层（参数实验，+5 分内）→ 挑战层（创新 ≤+3，须先更新 D2 设计说明）\n"
                   f"- **治理规则**：需求/接口变更走 CR 流程；决策留痕升级 ADR（治理手册第 8 章）")
        cells = [("markdown", head_md)] + split_cells(SCRIPTS[wk])
        stu = hollow(cells)
        name_stu = f"W{wk:02d}_{m['name']}_学生版.ipynb"
        name_tea = f"W{wk:02d}_{m['name']}_教师版.ipynb"
        name_exe = f"W{wk:02d}_{m['name']}_教师版_executed.ipynb"
        # 学生版 / 教师版（未执行）
        _json.dump(nb_json(stu), open(os.path.join(DIR_NB, name_stu), "w", encoding="utf-8"),
                   ensure_ascii=False, indent=1)
        _json.dump(nb_json(cells), open(os.path.join(DIR_NB, name_tea), "w", encoding="utf-8"),
                   ensure_ascii=False, indent=1)
        # 教师版 executed：真跑
        built = exec_cells(cells, DIR_CODE, os.path.join(DIR_CODE, f"W{wk:02d}_{m['proj']}.py"))
        save_nb(os.path.join(DIR_NB, name_exe), built)
        print(f"[3] W{wk:02d} notebook ×3（学生版/教师版/教师版_executed）")


# ---------- ④ 工程化项目 ----------
def build_projects():
    for wk in range(1, 17):
        m = META[wk]
        d = os.path.join(DIR_PROJ, f"W{wk:02d}-{m['proj']}")
        os.makedirs(d, exist_ok=True)
        readme = f"""# W{wk:02d} 工程化实训项目：{m['name']}

> 贯穿项目里程碑对应：第 {wk} 周 ｜ 工程名：`{m['proj']}`

## 一、工程目标
{m['desc']}

## 二、目录结构
```
W{wk:02d}-{m['proj']}/
├── README.md          # 本文件（工程说明与验收）
├── main.py            # 工程入口（python main.py 直接运行）
├── config.json        # 配置分离（参数改动不动代码）
└── requirements.txt   # 依赖清单
```

## 三、运行方式
```bash
pip install -r requirements.txt
python main.py            # 默认运行
python main.py --verbose  # 详细输出（如适用）
```

## 四、验收标准（对照六步法检查清单）
1. 程序一次运行成功且输出完整；
2. 关键参数已抽离 config.json，修改配置不需改代码；
3. 输出结果与课程基准线一致（见 06-Jupyter实训 教师版 executed）；
4. 六步法任务单本周页完成并双签字。

## 五、与课程的衔接
- 单文件脚本版：`07-每周Python代码/W{wk:02d}_{m['proj']}.py`
- Notebook 版：`06-Jupyter实训/W{wk:02d}_{m['name']}_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。
"""
        open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(readme)
        open(os.path.join(d, "requirements.txt"), "w", encoding="utf-8").write(
            "pandas>=2.0\nnumpy>=1.24\nmatplotlib>=3.8\nPyYAML>=6.0\n" if wk in (1, 2, 8, 9, 10, 11)
            else "pandas>=2.0\nnumpy>=1.24\nmatplotlib>=3.8\n")
        cfg = {"week": wk, "project": m["proj"], "data_dir": "../../01-贯穿项目工程-数控机加车间预测性维护/analysis/output",
               "params": {"vib_max": 8.0, "alarm_temp": 70.0, "hold_points": 12, "hysteresis": 65.0}}
        open(os.path.join(d, "config.json"), "w", encoding="utf-8").write(
            json.dumps(cfg, ensure_ascii=False, indent=2))
        body = SCRIPTS[wk]
        # 工程版 main.py 位于 08-工程化项目/Wxx-*/（比 07 单文件版深一层），
        # 需把 ROOT 中的 ".." 升级为 "..", ".."，否则 docker-compose.yml / sql 等相对路径解析失败
        body = body.replace(
            'os.path.join(HERE, "..", "01-贯穿项目工程-数控机加车间预测性维护"',
            'os.path.join(HERE, "..", "..", "01-贯穿项目工程-数控机加车间预测性维护"')
        main_py = (f'# -*- coding: utf-8 -*-\n'
                   f'# W{wk:02d} {m["name"]} —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）\n'
                   f'# 配置见 config.json（工程化要求：参数与代码分离）\n\n' + body)
        open(os.path.join(d, "main.py"), "w", encoding="utf-8").write(main_py)
    print(f"[4] 已生成 {16} 个工程化项目目录 → 08-工程化项目/")


if __name__ == "__main__":
    write_scripts()
    run_scripts()
    build_notebooks(None)
    build_projects()
    print("\n全部完成：07 脚本 ×16 ｜ 运行截图 ×16 ｜ notebook ×48 ｜ 工程化项目 ×16")
