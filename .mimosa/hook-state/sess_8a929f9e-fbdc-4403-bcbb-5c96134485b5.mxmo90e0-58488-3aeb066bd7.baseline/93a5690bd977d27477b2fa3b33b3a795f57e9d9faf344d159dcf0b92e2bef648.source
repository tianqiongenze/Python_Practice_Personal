# -*- coding: utf-8 -*-
"""把 document.xml 按顶层 body 子元素截断生成若干测试文档，找出让 LibreOffice 拒绝加载的元素。"""
import os
import re
import shutil
import subprocess
import sys
import zipfile

SRC = sys.argv[1] if len(sys.argv) > 1 else "tmpconv/ls31.docx"
WORK = "tmpconv/split"
SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"


def body_children(xml):
    """返回 body 内顶层子元素的 (start, end) 列表。"""
    m = re.search(r"<w:body>(.*)</w:body>", xml, re.S)
    inner_off = m.start(1)
    inner = m.group(1)
    spans = []
    i = 0
    n = len(inner)
    while i < n:
        if inner[i] != "<":
            i += 1
            continue
        # 找匹配的顶层元素
        mm = re.match(r"<([\w:]+)([^>]*?)(/?)>", inner[i:])
        if not mm:
            i += 1
            continue
        tag = mm.group(1)
        selfclose = mm.group(3) == "/"
        if selfclose:
            spans.append((i + inner_off, i + mm.end() + inner_off, tag))
            i += mm.end()
            continue
        depth = 1
        j = i + mm.end()
        pat = re.compile(rf"<(/?){re.escape(tag)}([ >/])")
        while j < n:
            m2 = pat.search(inner, j)
            if not m2:
                break
            if m2.group(0).startswith("</"):
                depth -= 1
                if depth == 0:
                    end = m2.end()
                    if end < n and inner[end] == ">":
                        end += 1
                    spans.append((i + inner_off, end + inner_off, tag))
                    i = end
                    break
            else:
                if m2.group(2) != "/":
                    depth += 1
            j = m2.end()
        else:
            break
    return spans


def make_doc(src, xml_bytes, out, keep_spans=None):
    """复制 zip，替换 document.xml。keep_spans: 保留的顶层 spans（含 sectPr）。"""
    if keep_spans is None:
        new = xml_bytes
    else:
        text = xml_bytes.decode("utf-8")
        spans = body_children(text)
        sect = [s for s in spans if s[2] == "w:sectPr"]
        keep = [s for s in spans if s in keep_spans] + sect
        keep.sort()
        seg = "".join(text[a:b] for a, b, _ in keep)
        pre = text[: text.index("<w:body>") + len("<w:body>")]
        post = text[text.index("</w:body>"):]
        new = (pre + seg + post).encode("utf-8")
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                data = new
            zout.writestr(item, data)


def try_load(path):
    outdir = os.path.dirname(path)
    r = subprocess.run(
        [SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_bisect",
         "--headless", "--norestore", "--convert-to", "pdf", "--outdir", outdir, path],
        capture_output=True, timeout=300,
    )
    pdf = os.path.splitext(path)[0] + ".pdf"
    return os.path.exists(pdf)


def main():
    os.makedirs(WORK, exist_ok=True)
    with zipfile.ZipFile(SRC) as z:
        xml = z.read("word/document.xml")
    text = xml.decode("utf-8")
    spans = body_children(text)
    print("顶层子元素数:", len(spans))

    # 第一步：只保留 sectPr 的空文档能否加载？
    test = os.path.join(WORK, "t_empty.docx")
    make_doc(SRC, xml, test, keep_spans=[])
    ok = try_load(test)
    print("空 body + sectPr 加载:", ok)
    if not ok:
        print("→ 问题在 sectPr / 头部之外（styles/fonts/settings）")
        return

    # 第二步：累加元素，找到第一个失败的索引
    for k in range(1, len(spans) + 1):
        test = os.path.join(WORK, "t_cum.docx")
        make_doc(SRC, xml, test, keep_spans=spans[:k])
        ok = try_load(test)
        if not ok:
            a, b, tag = spans[k - 1]
            print(f"第一个失败于第 {k} 个顶层元素 (tag={tag}, 长度={b-a})")
            print("片段首 400 字:", text[a:a + 400].replace("\n", " "))
            return
    print("全部累加均能加载 → 非内容元素问题")


if __name__ == "__main__":
    main()
