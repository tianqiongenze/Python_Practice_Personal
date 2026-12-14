# -*- coding: utf-8 -*-
"""V1 图表工厂：matplotlib 静态图（按内容哈希缓存），三包配色注入。

设计原则（easyslides 视觉模板规范）：
- 一图一结论：图题写结论不写话题
- 数据墨水比优先：去冗余网格、留关键标注
- 中文坐标轴/单位齐全
"""
import os
import hashlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle

_HERE = os.path.dirname(os.path.abspath(__file__))
_MAT = os.path.dirname(_HERE)
_ROOT = os.path.dirname(_MAT)


def _pick_font():
    cands = [os.path.join(_MAT, "02-程序设计基础", "fonts", "ZH_Font.ttf"),
             os.path.join(_HERE, "..", "_local_only", "ZH_Font.ttf"),
             "/System/Library/Fonts/PingFang.ttc",
             "/System/Library/Fonts/STHeiti Light.ttc"]
    for c in cands:
        if os.path.exists(c):
            return c
    return None


_FP = _pick_font()
ZH = font_manager.FontProperties(fname=_FP).get_name() if _FP else "Heiti SC"

CACHE = os.path.join(_HERE, "_chart_cache")
os.makedirs(CACHE, exist_ok=True)

RNG = np.random.default_rng(2026)


def _style(T):
    return dict(fc_primary="#" + T["primary"], fc_accent="#" + T["accent"],
                fc_pdark="#" + T["pdark"], fc_soft="#" + T["soft"],
                ink="#" + T["ink"], sub="#" + T["sub"])


def _newfig(w=7.6, h=4.3, dpi=170):
    fig, ax = plt.subplots(figsize=(w, h), dpi=dpi)
    ax.set_facecolor("white")
    return fig, ax


def _finish(fig, ax, title, note=None, xlabel=None, ylabel=None):
    ax.set_title(title, fontsize=13, fontweight="bold", color="#1C2833", pad=10)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=10)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=10)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#B9C2CC")
    ax.tick_params(colors="#4A5866", labelsize=9)
    if note:
        ax.annotate(note, xy=(0.99, -0.13), xycoords="axes fraction",
                    ha="right", fontsize=8, color="#8A97A4")
    fig.tight_layout()


def _save(fig, key):
    h = hashlib.md5(key.encode("utf-8")).hexdigest()[:16]
    p = os.path.join(CACHE, h + ".png")
    if not os.path.exists(p):
        fig.savefig(p, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    return p


def _ctx(T):
    return matplotlib.rc_context({"font.sans-serif": [ZH, "Arial Unicode MS"],
                                  "axes.unicode_minus": False,
                                  "font.family": "sans-serif"})


# ================= 数据类图表 =================

def c_trend(T, title, ys, threshold=None, thr_label="危险阈值", xlabel="采样点（每5分钟）",
            ylabel="温度（℃）", labels=None, note=None):
    with _ctx(T):
        fig, ax = _newfig()
        xs = np.arange(len(ys))
        if labels:
            for y, lb in zip(ys, labels):
                ax.plot(xs, y, lw=2.2, label=lb)
            ax.legend(fontsize=9, frameon=False)
        else:
            ax.plot(xs, ys, lw=2.2, color=_style(T)["fc_primary"])
        if threshold is not None:
            ax.axhline(threshold, color="#E8611A", ls="--", lw=1.6)
            ax.annotate(thr_label, xy=(0.02, threshold), xytext=(0, 6),
                        textcoords="offset points", fontsize=9, color="#E8611A")
        ax.grid(axis="y", color="#E3E8EE", lw=0.7)
        _finish(fig, ax, title, note, xlabel, ylabel)
        return _save(fig, "trend|" + title + str(threshold) + str(len(ys)))


def c_bars(T, title, cats, vals, hl=None, unit="", note=None, ylabel=None, horizontal=False):
    with _ctx(T):
        fig, ax = _newfig()
        S = _style(T)
        cols = [S["fc_soft"]] * len(cats)
        edge = ["#9FB3CC"] * len(cats)
        for i in (hl if hl is not None else []):
            cols[i] = S["fc_accent"]; edge[i] = S["fc_accent"]
        if horizontal:
            ax.barh(cats, vals, color=[S["fc_primary"] if i in (hl or []) else S["fc_soft"]
                                       for i in range(len(cats))],
                    edgecolor="white", height=0.62)
            for i, v in enumerate(vals):
                ax.text(v, i, f" {v:g}{unit}", va="center", fontsize=9,
                        color=S["ink"], fontweight="bold")
            ax.invert_yaxis()
        else:
            ax.bar(cats, vals, color=cols, edgecolor=edge, width=0.58)
            for i, v in enumerate(vals):
                ax.text(i, v, f"{v:g}{unit}", ha="center", va="bottom",
                        fontsize=9, color=S["ink"])
        ax.grid(axis="x" if horizontal else "y", color="#E3E8EE", lw=0.7)
        _finish(fig, ax, title, note, ylabel=ylabel)
        return _save(fig, "bars|" + title + str(vals))


def c_box(T, title, data, labels, note=None, ylabel="振动幅值（mm/s）"):
    with _ctx(T):
        fig, ax = _newfig()
        bp = ax.boxplot(data, labels=labels, patch_artist=True, widths=0.5,
                        medianprops=dict(color="#E8611A", lw=2),
                        flierprops=dict(marker="o", ms=4, mfc="#B9C2CC", mec="none"))
        for p in bp["boxes"]:
            p.set_facecolor("#" + T["soft"]); p.set_edgecolor("#" + T["primary"])
        ax.grid(axis="y", color="#E3E8EE", lw=0.7)
        _finish(fig, ax, title, note, ylabel=ylabel)
        return _save(fig, "box|" + title + str([len(d) for d in data]))


def c_scatter(T, title, x, y, groups=None, xlabel="", ylabel="", note=None, sizes=None):
    with _ctx(T):
        fig, ax = _newfig()
        S = _style(T)
        if groups is None:
            ax.scatter(x, y, s=28, c=S["fc_primary"], alpha=.75, edgecolors="white")
        else:
            palette = [S["fc_primary"], S["fc_accent"], "#8E44AD", "#1E8449"]
            for gi, g in enumerate(np.unique(groups)):
                m = groups == g
                ax.scatter(np.asarray(x)[m], np.asarray(y)[m], s=30, alpha=.8,
                           c=palette[gi % 4], edgecolors="white", label=str(g))
            ax.legend(fontsize=9, frameon=False)
        ax.grid(color="#EDF1F5", lw=0.7)
        _finish(fig, ax, title, note, xlabel, ylabel)
        return _save(fig, "scat|" + title + str(len(x)))


def c_heatmap(T, title, mat, xt, yt, fmt="{:.0f}", cmap="Blues", note=None):
    with _ctx(T):
        fig, ax = _newfig(6.6, 4.6)
        mat = np.asarray(mat)
        im = ax.imshow(mat, cmap=cmap, aspect="auto")
        ax.set_xticks(range(len(xt))); ax.set_xticklabels(xt, fontsize=9)
        ax.set_yticks(range(len(yt))); ax.set_yticklabels(yt, fontsize=9)
        vmax = mat.max() if mat.max() else 1
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                v = mat[i, j]
                ax.text(j, i, fmt.format(v), ha="center", va="center", fontsize=9,
                        color="white" if v > vmax * .6 else "#33404D",
                        fontweight="bold")
        fig.colorbar(im, ax=ax, shrink=.82)
        _finish(fig, ax, title, note)
        return _save(fig, "heat|" + title + str(mat.shape))


def c_confusion(T, title, mat, labels, note=None):
    return c_heatmap(T, title, mat, labels, labels, fmt="{:.0f}", cmap="Blues", note=note)


def c_importance(T, title, names, vals, note=None, xlabel="特征重要性得分"):
    return c_bars(T, title, names, [round(float(v), 3) for v in vals],
                  hl=[int(np.argmax(vals))], note=note, ylabel=xlabel, horizontal=True)


def c_learning_curve(T, title, tr, va, metric="F1", note=None, ann="过拟合区：训练↑验证↓"):
    with _ctx(T):
        fig, ax = _newfig()
        S = _style(T)
        ep = np.arange(1, len(tr) + 1)
        ax.plot(ep, tr, lw=2.4, color=S["fc_primary"], label=f"训练集{metric}")
        ax.plot(ep, va, lw=2.4, ls="--", color=S["fc_accent"], label=f"验证集{metric}")
        gap = np.argmax(np.abs(np.array(tr) - np.array(va)))
        if len(tr) > 4 and abs(tr[gap] - va[gap]) > 0.08:
            ax.axvspan(gap + 1, len(tr), color="#FDEBD0", alpha=.55, zorder=0)
            ax.annotate(ann, xy=(len(tr) * .72, (min(va) + max(tr)) / 2),
                        fontsize=9, color="#B9770E")
        ax.legend(fontsize=9, frameon=False, loc="lower right")
        ax.grid(color="#EDF1F5", lw=0.7)
        _finish(fig, ax, title, note, xlabel="轮次 epoch")
        return _save(fig, "lc|" + title + str(tr[:3]))


def c_radar(T, title, dims, series, note=None):
    with _ctx(T):
        fig = plt.figure(figsize=(6.4, 4.6), dpi=170)
        ax = fig.add_subplot(polar=True)
        S = _style(T)
        ang = np.linspace(0, 2 * np.pi, len(dims), endpoint=False).tolist()
        ang += ang[:1]
        cols = [S["fc_primary"], S["fc_accent"]]
        for i, (nm, vals) in enumerate(series):
            v = list(vals) + [vals[0]]
            ax.plot(ang, v, lw=2, color=cols[i % 2], label=nm)
            ax.fill(ang, v, color=cols[i % 2], alpha=.16)
        ax.set_xticks(ang[:-1]); ax.set_xticklabels(dims, fontsize=9)
        ax.set_yticklabels([])
        ax.legend(fontsize=9, frameon=False, loc="lower right", bbox_to_anchor=(1.16, -0.06))
        ax.set_title(title, fontsize=13, fontweight="bold", pad=18)
        fig.tight_layout()
        return _save(fig, "radar|" + title + str(dims))


def c_donut(T, title, parts, note=None, unit="%"):
    with _ctx(T):
        fig, ax = plt.subplots(figsize=(6.2, 4.4), dpi=170)
        S = _style(T)
        labels = [p[0] for p in parts]; vals = [p[1] for p in parts]
        cols = [S["fc_primary"], S["fc_accent"], "#7E9CC6", "#C9D6E8", "#8E44AD"]
        w, _ = ax.pie(vals, colors=cols[:len(vals)], startangle=90,
                      wedgeprops=dict(width=.42, edgecolor="white"))
        ax.legend(w, [f"{l} {v}{unit}" for l, v in parts], fontsize=9.5,
                  frameon=False, loc="center left", bbox_to_anchor=(1.0, .5))
        ax.set_title(title, fontsize=13, fontweight="bold")
        fig.tight_layout()
        return _save(fig, "donut|" + title + str(vals))


def c_tradeoff(T, title, pts, xlabel, ylabel, labels=None, note=None, best=None):
    """散点权衡图（如 FPS vs 精度）"""
    with _ctx(T):
        fig, ax = _newfig()
        S = _style(T)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        ax.scatter(xs, ys, s=110, c=S["fc_primary"], edgecolors="white", zorder=3)
        if best is not None:
            ax.scatter([xs[best]], [ys[best]], s=210, facecolors="none",
                       edgecolors=S["fc_accent"], lw=2.2, zorder=4)
        for i, p in enumerate(pts):
            lb = labels[i] if labels else str(i + 1)
            ax.annotate(lb, (p[0], p[1]), xytext=(6, 6), textcoords="offset points",
                        fontsize=9, color=S["ink"])
        ax.grid(color="#EDF1F5", lw=0.7)
        _finish(fig, ax, title, note, xlabel, ylabel)
        return _save(fig, "trade|" + title + str(pts))


# ================= 结构类示意图 =================

def _box(ax, x, y, w, h, text, fc, tc="white", fs=10, ec="none", bold=True):
    b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.018",
                       fc=fc, ec=ec, lw=1.2)
    ax.add_patch(b)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=tc, fontweight="bold" if bold else "normal")


def _arrow(ax, x1, y1, x2, y2, color="#7E8B99", lw=1.6, style="-|>"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=13, color=color, lw=lw))


def c_flow(T, title, steps, note=None, vertical=False, loop=None):
    """流程/管道图：steps=[(名, 副注)]"""
    with _ctx(T):
        S = _style(T)
        n = len(steps)
        if vertical:
            fig, ax = plt.subplots(figsize=(5.6, 4.6), dpi=170)
            W, H = .74, .72 / max(n - 1, 1)
            for i, (nm, sub) in enumerate(steps):
                y = .92 - i * H
                fc = S["fc_primary"] if i % 2 == 0 else S["fc_pdark"]
                _box(ax, .13, y - .10, W, .105, nm, fc, fs=10)
                if sub:
                    ax.text(.13 + W + .02, y - .048, sub, fontsize=8.5,
                            va="center", color=S["sub"])
                if i < n - 1:
                    _arrow(ax, .5, y - .105, .5, y - .105 - (H - .105) + .002)
        else:
            fig, ax = plt.subplots(figsize=(7.8, 2.9), dpi=170)
            gap = .92 / n
            for i, (nm, sub) in enumerate(steps):
                x = .04 + i * gap
                _box(ax, x, .46, gap * .78, .30, nm,
                     S["fc_accent"] if i == n - 1 else S["fc_primary"],
                     fs=9.5 if len(nm) <= 8 else 8.8)
                if sub:
                    ax.text(x + gap * .39, .40, sub, ha="center", fontsize=7.8,
                            color=S["sub"])
                if i < n - 1:
                    _arrow(ax, x + gap * .78 + .004, .61, x + gap - .004, .61)
            if loop:
                ax.annotate("", xy=(.06, .34), xytext=(.90, .34),
                            arrowprops=dict(arrowstyle="-|>", color="#B9770E",
                                            lw=1.4, connectionstyle="arc3,rad=.12"))
                ax.text(.48, .185, loop, ha="center", fontsize=8.8, color="#B9770E")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=8)
        fig.tight_layout()
        return _save(fig, "flow|" + title + str(steps))


def c_decision_tree(T, title, rules, note=None):
    """if/elif 判定树：rules=[(条件, 结果, 是否危险)] 最多4条"""
    with _ctx(T):
        S = _style(T)
        fig, ax = plt.subplots(figsize=(7.8, 4.1), dpi=170)
        _box(ax, .02, .80, .20, .13, "读取\ntemp/press", S["fc_pdark"], fs=9.5)
        n = len(rules)
        for i, (cond, res, danger) in enumerate(rules):
            y = .64 - i * (.64 / n)
            fc = "#C0392B" if danger else ("#B9770E" if i == 1 else S["fc_primary"])
            ax.text(.30, y + .045, cond, fontsize=9.2, va="center", color=S["ink"])
            _arrow(ax, .235, .865, .28, y + .045)
            _box(ax, .55, y, .40, .095, res, fc, fs=9.2)
            _arrow(ax, .505, y + .045, .545, y + .048)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=6)
        fig.tight_layout()
        return _save(fig, "dt|" + title + str(rules))


def c_memory(T, title, binds, note=None):
    """变量-值 标签示意图：binds=[(变量名, 值, 类型)]"""
    with _ctx(T):
        S = _style(T)
        fig, ax = plt.subplots(figsize=(7.6, 3.4), dpi=170)
        n = len(binds)
        w = .88 / n
        for i, (k, v, tp) in enumerate(binds):
            x = .06 + i * w
            _box(ax, x, .60, w * .86, .16, k, S["fc_primary"], fs=11)
            _box(ax, x, .30, w * .86, .18, str(v), "white", tc=S["ink"], fs=10.5,
                 ec=S["fc_accent"], bold=False)
            ax.text(x + w * .43, .22, tp, ha="center", fontsize=8.6, color=S["sub"])
            ax.text(x + w * .43, .52, "贴标签", ha="center", fontsize=8, color="#B9770E")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=6)
        fig.tight_layout()
        return _save(fig, "mem|" + title + str(binds))


def c_class_diagram(T, title, parent, children, note=None):
    """UML 风格类图：parent=(名,[属性],[方法])；children=[(名,[新增])]"""
    with _ctx(T):
        S = _style(T)
        fig, ax = plt.subplots(figsize=(7.8, 4.2), dpi=170)
        _box(ax, .34, .74, .32, .15, parent[0], S["fc_pdark"], fs=11)
        body = "属性: " + "、".join(parent[1]) + "\n方法: " + "、".join(parent[2])
        ax.text(.50, .66, body, ha="center", fontsize=8.4, color=S["ink"])
        n = len(children)
        w = .88 / n
        for i, (nm, adds) in enumerate(children):
            x = .06 + i * w
            _box(ax, x, .30, w * .84, .13, nm, S["fc_primary"], fs=9.5)
            ax.text(x + w * .42, .20, "新增: " + "、".join(adds), ha="center",
                    fontsize=7.8, color=S["sub"])
            _arrow(ax, .50, .60, x + w * .42, .445)
        ax.text(.50, .05, "继承：子类自动拥有父类全部属性与方法（is-a 关系）",
                ha="center", fontsize=9, color="#B9770E")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=6)
        fig.tight_layout()
        return _save(fig, "cls|" + title + str(parent) + str(children))


def c_network(T, title, layers, note=None):
    """MLP 结构示意：layers=[(层名, 节点数)]"""
    with _ctx(T):
        S = _style(T)
        fig, ax = plt.subplots(figsize=(7.6, 4.2), dpi=170)
        n = len(layers)
        xs = np.linspace(.12, .88, n)
        maxn = max(l[1] for l in layers)
        pos = {}
        for li, (nm, k) in enumerate(layers):
            ys = np.linspace(.22, .78, k)
            pos[li] = [(xs[li], y) for y in ys]
            for (px, py) in pos[li]:
                ax.add_patch(Circle((px, py), .017, fc=S["fc_primary"], ec="white", lw=.8, zorder=3))
            ax.text(xs[li], .88, f"{nm}\n{k}节点", ha="center", fontsize=8.8, color=S["ink"])
        for li in range(n - 1):
            for (x1, y1) in pos[li]:
                for (x2, y2) in pos[li + 1][:14]:
                    ax.plot([x1, x2], [y1, y2], color=S["fc_soft"], lw=.6, zorder=1)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=4)
        fig.tight_layout()
        return _save(fig, "net|" + title + str(layers))


def c_conv_arch(T, title, shapes, note=None):
    """卷积流水线：shapes=[(层, 尺寸标签)]"""
    return c_flow(T, title, shapes, note=note)


def c_er(T, title, tables, note=None):
    """ER 图：tables=[(表名, [字段...], 关联说明)] 最多4表"""
    with _ctx(T):
        S = _style(T)
        fig, ax = plt.subplots(figsize=(7.8, 4.0), dpi=170)
        n = len(tables)
        w = .9 / n
        for i, (nm, fields, rel) in enumerate(tables):
            x = .05 + i * w
            _box(ax, x, .68, w * .84, .13, nm, S["fc_pdark"], fs=10)
            fy = .60
            for f in fields[:5]:
                ax.text(x + .02, fy, "· " + f, fontsize=8.2, va="center", color=S["ink"])
                fy -= .085
            if rel:
                ax.text(x + w * .42, .05, rel, ha="center", fontsize=7.8, color="#B9770E")
            if i < n - 1:
                _arrow(ax, x + w * .84 + .004, .745, x + w - .004, .745, color=S["fc_accent"])
                ax.text(x + w * .42, .785, "1:N", ha="center", fontsize=8, color=S["fc_accent"])
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=6)
        fig.tight_layout()
        return _save(fig, "er|" + title + str(tables))


def c_mindmap(T, title, center, branches, note=None):
    """小结脑图：branches=[(分支, [叶...])]"""
    with _ctx(T):
        S = _style(T)
        fig, ax = plt.subplots(figsize=(8.0, 4.3), dpi=170)
        _box(ax, .38, .44, .24, .13, center, S["fc_pdark"], fs=11.5)
        n = len(branches)
        side_n = (n + 1) // 2
        for i, (br, leaves) in enumerate(branches):
            left = i < side_n
            col_i = i % side_n
            y = .88 - col_i * (.78 / max(side_n - 1, 1)) if side_n > 1 else .5
            x = .05 if left else .72
            _box(ax, x, y - .055, .21, .11, br, S["fc_primary"], fs=9.5)
            _arrow(ax, (x + .21) if left else x, y, .38 if left else .62, .505,
                   color=S["fc_accent"], lw=1.8)
            ax.text(x + .105, y - .115, " / ".join(leaves[:3]), ha="center",
                    fontsize=7.4, color=S["sub"], wrap=True)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        ax.set_title(title, fontsize=13.5, fontweight="bold", pad=6)
        fig.tight_layout()
        return _save(fig, "mm|" + title + str(center) + str(branches))


def c_gauge(T, title, value, vmax=100, unit="%", bands=None, note=None):
    """仪表盘单值"""
    with _ctx(T):
        S = _style(T)
        fig, ax = plt.subplots(figsize=(5.8, 3.6), dpi=170)
        ax.axis("equal"); ax.axis("off")
        bands = bands or [(0.7, "#C0392B"), (0.85, "#B9770E"), (1.0, "#1E8449")]
        start = 180
        prev = 0
        for frac, col in bands:
            ax.pie([frac - prev, 1 - (frac - prev)], startangle=start,
                   colors=[col, "#EDF1F5"], counterclock=False,
                   wedgeprops=dict(width=.26, edgecolor="white"))
            prev = frac
        ax.text(0, .05, f"{value:g}{unit}", ha="center", fontsize=26,
                fontweight="bold", color=S["fc_primary"])
        ax.set_title(title, fontsize=13, fontweight="bold")
        fig.tight_layout()
        return _save(fig, "gauge|" + title + str(value))


def c_missing_bar(T, title, cols, rates, note=None):
    """缺失率条形（清洗课专用）"""
    return c_bars(T, title, cols, rates, hl=[int(np.argmax(rates))], unit="%",
                  note=note or "缺失率>50%的列建议整列处理（删除或插补策略需写入报告）",
                  ylabel="缺失率（%）")


def c_word_freq(T, title, words, counts, note=None):
    """分词词频（词云课替代：横向条形）"""
    return c_bars(T, title, words, counts, hl=[0], note=note,
                  ylabel="出现次数", horizontal=True)


def c_compare(T, title, rows, cols, note=None):
    """对比矩阵表：rows=[[...] xlable=cols"""
    with _ctx(T):
        S = _style(T)
        nr, nc = len(rows) + 1, len(cols)
        fig, ax = plt.subplots(figsize=(7.8, 0.52 * (nr + 1) + 0.7), dpi=170)
        ax.set_xlim(0, nc); ax.set_ylim(0, nr); ax.axis("off")
        for j, c in enumerate(cols):
            ax.add_patch(Rectangle((j, nr - 1), 1, 1, fc=S["fc_pdark"], ec="white"))
            ax.text(j + .5, nr - .5, c, ha="center", va="center", fontsize=9.5,
                    color="white", fontweight="bold")
        for i, row in enumerate(rows):
            fc = "white" if i % 2 == 0 else "#F4F7FB"
            for j, v in enumerate(row):
                ax.add_patch(Rectangle((j, nr - 2 - i), 1, 1, fc=fc, ec="#E3E8EE"))
                bold = j == 0
                ax.text(j + .5, nr - 1.5 - i, str(v), ha="center", va="center",
                        fontsize=8.8, color=S["ink"], fontweight="bold" if bold else "normal")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=8)
        fig.tight_layout()
        return _save(fig, "cmp|" + title + str(rows))


# ================= 合成工业数据（种子固定可复现） =================

def synth_temp(n=48, base=72, drift=0.35, noise=1.2, seed=7):
    r = np.random.default_rng(seed)
    return np.round(base + np.cumsum(np.concatenate([[0], r.normal(drift, .16, n - 1)]))
                    + r.normal(0, noise, n), 1).tolist()


def synth_vib(n=60, base=2.4, seed=11):
    r = np.random.default_rng(seed)
    return np.round(base + r.normal(0, .5, n).cumsum() * .02 + r.normal(0, .35, n), 2).tolist()
