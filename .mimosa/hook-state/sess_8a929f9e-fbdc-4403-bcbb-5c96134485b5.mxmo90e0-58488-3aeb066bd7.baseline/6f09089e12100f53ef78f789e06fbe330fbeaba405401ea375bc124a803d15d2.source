# -*- coding: utf-8 -*-
"""V1.2 工单任务书md同步：详解节升级为深度版（每B块追加 原理/判断依据/逐行解释/进阶优化 四行）
运行：python v1_sync_md.py  （三包33份，幂等：已含'原理：'行则跳过该块）
"""
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
sys.path.insert(0, _HERE)
import v1_content as VC
import v1_deep as VD

MAT = VC.MAT

PP_ORDER = {1: "P1.1", 2: "P1.2", 3: "P2.1", 4: "P2.2", 5: "P3",
            6: "P4", 7: "P5", 8: "P6"}
AI48_ORDER = ["M1-1a", "M1-1b", "M2-1a", "M2-2", "M2-3a", "M2-3b",
              "M3-1", "M3-2", "M4-1", "M4-2", "M5-1", "Z"]


def md_week(course, fname):
    """md文件名 → (course, week_idx)"""
    if course == "py":
        m = re.match(r"W(\d{2})工单", fname)
        return ("py", int(m.group(1))) if m else None
    if course == "pp":
        for wk, pref in PP_ORDER.items():
            if fname.startswith(pref + "工单"):
                return ("pp", wk)
        return None
    for idx, pref in enumerate(AI48_ORDER, 1):
        if fname.startswith(pref + "工单"):
            return ("ai48", idx)
    return None


_BHEAD = re.compile(r"^\*\*(B\d+)\s+(.+?)\*\*\s*$")
_BFIELD = re.compile(r"^-\s*(定义|使用场景|应用实例|扩展与误区)\s*[：:]")


def sync_md(course, path, week_idx):
    deep = VD.DEEP.get((course, week_idx), {})
    if not deep:
        return 0
    lines = open(path, encoding="utf-8").read().splitlines(keepends=True)
    out = []
    cur_bid = None
    pending_ext = False
    added = 0
    for ln in lines:
        out.append(ln)
        m = _BHEAD.match(ln.strip())
        if m:
            cur_bid = m.group(1)
            pending_ext = False
            continue
        if cur_bid and _BFIELD.match(ln.strip()):
            if ln.strip().startswith("- 扩展与误区"):
                dp = deep.get(cur_bid)
                if dp and len(dp) == 4:
                    # 幂等：检查本块是否已有deep行（往后看2行内）
                    nxt = "".join(lines[lines.index(ln) + 1: lines.index(ln) + 3])
                    if "原理：" in nxt or "判断依据：" in nxt:
                        cur_bid = None
                        continue
                    out.append(f"- 原理：{dp[0]}\n")
                    out.append(f"- 判断依据：{dp[1]}\n")
                    out.append(f"- 逐行解释：{dp[2]}\n")
                    out.append(f"- 进阶优化：{dp[3]}\n")
                    added += 1
                cur_bid = None
    if added:
        text = "".join(out)
        text = text.replace("### 知识四要素详解（66号轮·与授课PPT同源）",
                            "### 知识四要素详解（V1.2深度版·与授课PPT同源）")
        text = text.replace("### 知识四要素详解（与授课PPT同源）",
                            "### 知识四要素详解（V1.2深度版·与授课PPT同源）")
        open(path, "w", encoding="utf-8").write(text)
    return added


def main():
    total = files = 0
    for course in ["py", "pp", "ai48"]:
        folder = os.path.join(MAT, VC.PACK[course]["folder"], "工单任务书")
        for f in sorted(os.listdir(folder)):
            if not f.endswith(".md"):
                continue
            r = md_week(course, f)
            if not r:
                continue
            n = sync_md(r[0], os.path.join(folder, f), r[1])
            if n:
                files += 1
                total += n
                print(f"  [{course}] {f[:34]} +{n}条deep")
    print(f"synced files={files} deep_blocks={total}")


if __name__ == "__main__":
    main()
