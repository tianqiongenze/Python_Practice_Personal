# -*- coding: utf-8 -*-
"""一次性修复 build_final_projects_pp.py 的元组闭合问题"""
import ast

p = "build_final_projects_pp.py"
lines = open(p, encoding="utf-8").read().splitlines(keepends=True)

starts = [i for i, ln in enumerate(lines) if ln.strip().startswith('("G')]
end_idx = next(i for i, ln in enumerate(lines) if ln.strip() == "]" and i > starts[-1])

T1 = '"]),'
T2 = '")],'
fixed = 0
for si, start in enumerate(starts):
    nxt = starts[si + 1] if si + 1 < len(starts) else end_idx
    last = nxt - 1
    while lines[last].strip() == "":
        last -= 1
    tail = lines[last].rstrip()
    if tail.endswith(T1) or tail.endswith(T2):
        continue
    if tail.endswith('"],'):
        lines[last] = tail + ")\n"
        fixed += 1
        print("fixed line", last + 1)

open(p, "w", encoding="utf-8").write("".join(lines))
try:
    ast.parse(open(p, encoding="utf-8").read())
    print("ALL syntax OK, fixed:", fixed)
except SyntaxError as e:
    print("still:", e.lineno, e.msg)
