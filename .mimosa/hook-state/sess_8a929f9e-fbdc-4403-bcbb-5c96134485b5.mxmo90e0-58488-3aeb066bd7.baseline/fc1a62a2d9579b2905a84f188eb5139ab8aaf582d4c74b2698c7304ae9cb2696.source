# -*- coding: utf-8 -*-
"""二分定位：逐个 part 与结构点检查为何 LibreOffice 拒绝加载教学设计文档。"""
import re
import sys
import zipfile

f = sys.argv[1] if len(sys.argv) > 1 else r"tmpconv/ls31.docx"
z = zipfile.ZipFile(f)

doc = z.read("word/document.xml").decode("utf-8")
print("document.xml 长度:", len(doc))
print("sectPr 数:", doc.count("<w:sectPr"))
print("tbl 数:", doc.count("<w:tbl>"))
print("tr 数:", doc.count("<w:tr "))
print("drawing 数:", doc.count("<w:drawing>"))
print("pict 数:", doc.count("<w:pict>"))
print("object 数:", doc.count("<w:object>"))
print("AltChunk:", doc.count("altChunk"))
print("fldSimple:", doc.count("fldSimple"))
print("instrText:", doc.count("instrText"))
print("fldChar:", doc.count("fldChar"))
print("hyperlink:", doc.count("<w:hyperlink"))
print("bookmarkStart:", doc.count("bookmarkStart"))

# 检查 tbl 结构完整性：每个 tbl 内 tr 是否被 tc 包裹
body = doc
issues = []
for m in re.finditer(r"<w:tbl>", body):
    start = m.start()
    end = body.find("</w:tbl>", start)
    seg = body[start:end]
    if seg.count("<w:tr ") != seg.count("</w:tr>"):
        issues.append(("tr 不配对", start))
print("表格结构疑点:", issues[:5])

# 查找非法控制字符
ctrl = [(i, repr(ch)) for i, ch in enumerate(doc) if ord(ch) < 0x20 and ch not in "\t\n\r"]
print("控制字符:", ctrl[:5])

# 样式 / 编号引用
print("numPr 数:", doc.count("<w:numPr>"))
print("numbering.xml 存在:", "word/numbering.xml" in z.namelist())
print("rels:", z.read("word/_rels/document.xml.rels").decode("utf-8")[:1500])
