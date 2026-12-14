# -*- coding: utf-8 -*-
"""用 good.docx 的 part 逐一替换 ls31/ls32x 的同名 part，定位不可加载的原因。"""
import os
import shutil
import subprocess
import sys
import zipfile

SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
WORK = "tmpconv/swap"


def try_load(path):
    r = subprocess.run(
        [SOFFICE, "-env:UserInstallation=file:///C:/Temp/lo_swap",
         "--headless", "--norestore", "--convert-to", "pdf",
         "--outdir", os.path.dirname(path), path],
        capture_output=True, timeout=300,
    )
    if not os.path.exists(os.path.splitext(path)[0] + ".pdf"):
        err = (r.stdout + r.stderr).decode("utf-8", "ignore").strip()
        return False, err[:200]
    return True, ""


def swap(src, dst, replace_parts):
    with zipfile.ZipFile(src) as zin:
        names = zin.namelist()
        keep = {n: zin.read(n) for n in names}
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for n in names:
            data = keep[n]
            if n in replace_parts:
                data = replace_parts[n]
            zout.writestr(n, data)


def main():
    src = sys.argv[1]
    good = "tmpconv/good.docx"
    os.makedirs(WORK, exist_ok=True)
    with zipfile.ZipFile(good) as g:
        gnames = set(g.namelist())
    with zipfile.ZipFile(src) as s:
        snames = set(s.namelist())

    print("源 parts:", len(snames), "参考 parts:", len(gnames))
    cand = ["word/styles.xml", "word/settings.xml", "word/fontTable.xml",
            "word/theme/theme1.xml", "word/header1.xml", "word/footer1.xml",
            "word/_rels/document.xml.rels", "_rels/.rels", "[Content_Types].xml",
            "docProps/core.xml", "docProps/app.xml", "docProps/custom.xml"]
    cand = [c for c in cand if c in gnames and c in snames]

    # 基线
    out = os.path.join(WORK, "base.docx")
    shutil.copy2(src, out)
    ok, err = try_load(out)
    print("基线加载:", ok, err)

    for c in cand:
        with zipfile.ZipFile(good) as g:
            data = g.read(c)
        out = os.path.join(WORK, "swap_" + c.replace("/", "_").replace(".", "_") + ".docx")
        swap(src, out, {c: data})
        ok, err = try_load(out)
        print(f"替换 {c}: {'✔ 可加载' if ok else '✘ ' + err}")


if __name__ == "__main__":
    main()
