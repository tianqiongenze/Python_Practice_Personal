# -*- coding: utf-8 -*-
"""统计 02/03/05 课程的 V1/V2/授课PPT 页数，输出超过 80 页的文件。"""
import glob
import os

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
COURSES = [
    ("02", r"2026级\《程序设计基础》"),
    ("03", r"2025级\《Python程序设计》"),
    ("05", r"2026级\《AI技术应用基础》"),
]

from pptx import Presentation  # noqa: E402


def main():
    exceed = 0
    total = 0
    for code, rel in COURSES:
        d = os.path.join(BASE, rel)
        for f in glob.glob(os.path.join(d, "*PPT", "*.pptx")):
                fn = os.path.basename(f)
                if fn.startswith("~$"):
                    continue
                try:
                    prs = Presentation(f)
                except Exception:
                    continue
                n = len(prs.slides)
                total += 1
                if n > 80:
                    exceed += 1
                    print(f"{code} {n:3d} {fn}")
    print(f"PPT 文件总数: {total}, 超过 80 页: {exceed}")


if __name__ == "__main__":
    main()
