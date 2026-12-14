# -*- coding: utf-8 -*-
"""修复教学设计文档：用标准根元素声明替换不完整的 w:document 头，使 LibreOffice/严格解析器可加载。"""
import os
import shutil
import subprocess
import sys
import zipfile

SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
GOOD = r"tmpconv/good.docx"
BK = r"D:\Python编程实战\教学实施资料\_工作区\_clean1206"

STD_HEAD = (
    '<w:document '
    'xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
    'xmlns:o="urn:schemas-microsoft-com:office:office" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
    'xmlns:v="urn:schemas-microsoft-com:vml" '
    'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:w10="urn:schemas-microsoft-com:office:word" '
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
    'xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml" '
    'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
    'xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk" '
    'xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml" '
    'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
    'mc:Ignorable="w14 w15 wp14">'
)


def build(src, newdoc_bytes, out):
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zin.infolist():
            d = zin.read(it.filename)
            if it.filename == "word/document.xml":
                d = newdoc_bytes
            zo.writestr(it, d)


def test(path):
    subprocess.run(
        [SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_fix",
         "--headless", "--norestore", "--convert-to", "pdf",
         "--outdir", os.path.dirname(path), path],
        capture_output=True, timeout=300,
    )
    return os.path.exists(os.path.splitext(path)[0] + ".pdf")


def main():
    apply = "--apply" in sys.argv
    targets = [
        r"D:\工业互联网应用2026~2027第一学期（前八周）\2026级\《程序设计基础》\《程序设计基础》-教学设计\LS3.1工业数据采集与处理程序开发教学方案（第1-12周）v3.0.docx",
        r"D:\工业互联网应用2026~2027第一学期（前八周）\2026级\《AI技术应用基础》\《AI技术应用基础》-教学设计\LS3.2X工业智能应用AI系统开发教学方案v1.0.docx",
    ]
    for src in targets:
        fn = os.path.basename(src)
        with zipfile.ZipFile(src) as z:
            t = z.read("word/document.xml").decode("utf-8")
        a = t.find("<w:document")
        b = t.find(">", a) + 1
        old_head = t[a:b]
        if 'xmlns:wpc' in old_head and 'xmlns:wps' in old_head:
            print("已标准，跳过:", fn)
            continue
        new_t = STD_HEAD + t[b:]
        tmp = os.path.join("tmpconv", "chk_" + fn.replace(".docx", "")[:20] + ".docx")
        build(src, new_t.encode("utf-8"), tmp)
        ok = test(tmp)
        print(("✔ " if ok else "✘ ") + fn, "| 原头部长度", len(old_head), "→", len(STD_HEAD))
        if apply and ok:
            bk = os.path.join(BK, "xmlhead_backup_" + fn)
            if not os.path.exists(bk):
                shutil.copy2(src, bk)
            tmpout = src + ".new"
            build(src, new_t.encode("utf-8"), tmpout)
            os.replace(tmpout, src)
            print("   已写回（备份:", os.path.basename(bk) + "）")


if __name__ == "__main__":
    main()
