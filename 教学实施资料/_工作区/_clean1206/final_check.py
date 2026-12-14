# -*- coding: utf-8 -*-
"""九份核心文件终验 v2：单进程批量转换（共享一次 soffice 会话），逐份校验。"""
import os
import shutil
import subprocess
import sys

BASE = r"D:\工业互联网应用2026~2027第一学期（前八周）"
OUT = r"D:\Python编程实战\教学实施资料\_工作区\_clean1206\pdfcheck"

FILES = [
    ("02 课程标准", r"2026级\《程序设计基础》\《程序设计基础》-课程标准\工业互联网应用专业《程序设计基础》课程标准.docx"),
    ("02 教学设计", r"2026级\《程序设计基础》\《程序设计基础》-教学设计\LS3.1工业数据采集与处理程序开发教学方案（第1-12周）v3.0.docx"),
    ("02 授课计划", r"2026级\《程序设计基础》\《程序设计基础》-授课计划\工业互联网应用专业《程序设计基础》授课计划表v3.0.docx"),
    ("03 课程标准", r"2025级\《Python程序设计》\《Python程序设计》-课程标准\工业互联网应用专业《Python程序设计》课程标准.docx"),
    ("03 教学设计", r"2025级\《Python程序设计》\《Python程序设计》-教学设计\LS3.3工业互联网数据工程教学方案（第1-8周）v3.0.docx"),
    ("03 授课计划", r"2025级\《Python程序设计》\《Python程序设计》-授课计划\工业互联网应用专业《Python程序设计》授课计划表v3.0.docx"),
    ("05 课程标准", r"2026级\《AI技术应用基础》\《AI技术应用基础》-课程标准\工业互联网应用专业《AI技术应用基础》课程标准.docx"),
    ("05 教学设计", r"2026级\《AI技术应用基础》\《AI技术应用基础》-教学设计\LS3.2X工业智能应用AI系统开发教学方案v1.0.docx"),
    ("05 授课计划", r"2026级\《AI技术应用基础》\《AI技术应用基础》-授课计划\工业互联网应用专业《AI技术应用基础》授课计划表v1.0.docx"),
]

SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"


def convert_all(srcs):
    os.makedirs(OUT, exist_ok=True)
    profile = os.path.join(OUT, "_lo_profile").replace("\\", "/")
    cmd = [SOFFICE, f"-env:UserInstallation=file:///{profile}",
           "--headless", "--convert-to", "pdf", "--outdir", OUT] + srcs
    subprocess.run(cmd, check=False, timeout=900,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    import pymupdf

    srcs = []
    for label, rel in FILES:
        p = os.path.join(BASE, rel)
        if os.path.exists(p):
            srcs.append(p)
        else:
            print("缺失:", rel)
    convert_all(srcs)

    print(f"{'文件':<14}{'页数':>6}{'目录链接':>9}{'封面':>7}{'目录页码抽查':>14}")
    for label, rel in FILES:
        src = os.path.join(BASE, rel)
        if not os.path.exists(src):
            print(f"{label:<14}{'缺失':>6}")
            continue
        pdf = os.path.join(OUT, os.path.splitext(os.path.basename(src))[0] + ".pdf")
        if not os.path.exists(pdf):
            print(f"{label:<14}{'转换失败':>6}")
            continue
        doc = pymupdf.open(pdf)
        pages = doc.page_count
        links = 0
        for p in doc:
            links += sum(1 for l in p.get_links() if l.get("kind") == pymupdf.LINK_GOTO)
        p1 = doc[0].get_text().replace(" ", "").replace("\n", "")
        cover = "有" if "重庆现代制造职业学院" in p1 else ("无单位" if p1.strip() else "空白")
        # 目录页码抽查：找含 leader dots 的页面
        toc_sample = ""
        for p in doc:
            t = p.get_text()
            if "...." in t:
                first = [x for x in t.split("\n") if "...." in x][:1]
                if first:
                    toc_sample = first[0].strip()[:40]
                break
        print(f"{label:<14}{pages:>6}{links:>9}{cover:>7}   {toc_sample}")
        doc.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
