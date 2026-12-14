#!/usr/bin/env python3
"""
《Python 编程基础》《Python 项目实战》上下册套系教材
v3 一键全量自动化验收脚本（零假闭环 · 无本机绝对路径）

用法：
  python3 教材出版资料/_tools/verify_all.py                 # 全量验收（含 22 项工程化项目隔离复测）
  python3 教材出版资料/_tools/verify_all.py --skip-projects # 快速复检（跳过 22 项工程化项目隔离运行）
"""

from __future__ import annotations

import argparse
import html.parser
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

# 动态定位目录（零硬编码绝对路径）
PUB_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PUB_ROOT.parent

# Unicode Emoji / 非出版符号正则（覆盖常见 Emoji、警示符号、勾选符号等）
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "\uFE0F"
    "]"
)

# 拼接构造敏感词，避免脚本自身命中全仓扫描
FORBIDDEN_USER_PATH = "/Users/" + "joelgong"
FORBIDDEN_OLD_CORP = "两江" + "智造"
FORBIDDEN_TODO_CORP = "待企业" + "确认"


class CheckCollector:
    def __init__(self) -> None:
        self.results: list[dict[str, Any]] = []

    def add(self, category: str, name: str, passed: bool, detail: str) -> None:
        self.results.append(
            {
                "category": category,
                "name": name,
                "passed": passed,
                "detail": detail,
            }
        )
        tag = "[PASS]" if passed else "[FAIL]"
        print(f"  {tag} {name}: {detail}")

    def summary(self) -> tuple[int, int]:
        total = len(self.results)
        passed = sum(1 for r in self.results if r["passed"])
        return passed, total


# ---------------------------------------------------------------------------
# 1. 出版稿 .docx 核查
# ---------------------------------------------------------------------------
def check_docx(checks: CheckCollector) -> None:
    print("\n=== 1. 出版稿 .docx 核查（2 册） ===")
    targets = [
        (
            "上册 DOCX",
            PUB_ROOT / "上册/01-出版稿/Python编程基础（工业数据采集与应用）新形态教材.docx",
            21,
        ),
        (
            "下册 DOCX",
            PUB_ROOT / "下册/01-出版稿/Python项目实战（工业数据分析与应用）新形态教材.docx",
            15,
        ),
    ]
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    twip_per_mm = 56.6929133858

    for label, path, min_imgs in targets:
        if not path.exists():
            checks.add("DOCX", f"{label} 存在性", False, f"文件缺失: {path.relative_to(REPO_ROOT)}")
            continue

        with zipfile.ZipFile(path, "r") as zf:
            names = zf.namelist()
            doc_xml = zf.read("word/document.xml")
            settings_xml = zf.read("word/settings.xml") if "word/settings.xml" in names else b""

            # 页面尺寸与装订线
            root = ET.fromstring(doc_xml)
            pg_szs = root.findall(".//w:pgSz", ns)
            pg_mars = root.findall(".//w:pgMar", ns)
            w_mm_list, h_mm_list, gutter_mm_list = [], [], []
            for sz in pg_szs:
                w = sz.attrib.get(f"{{{ns['w']}}}w")
                h = sz.attrib.get(f"{{{ns['w']}}}h")
                if w and h:
                    w_mm_list.append(round(int(w) / twip_per_mm, 1))
                    h_mm_list.append(round(int(h) / twip_per_mm, 1))
            for mar in pg_mars:
                g = mar.attrib.get(f"{{{ns['w']}}}gutter")
                if g:
                    gutter_mm_list.append(round(int(g) / twip_per_mm, 1))

            size_ok = bool(w_mm_list) and all(
                abs(w - 185.0) <= 0.6 and abs(h - 260.0) <= 0.6
                for w, h in zip(w_mm_list, h_mm_list)
            )
            checks.add(
                "DOCX",
                f"{label} 页面尺寸(185x260mm)",
                size_ok,
                f"实测 {list(zip(w_mm_list, h_mm_list))} mm",
            )

            gutter_ok = bool(gutter_mm_list) and all(abs(g - 10.0) <= 0.6 for g in gutter_mm_list)
            checks.add(
                "DOCX",
                f"{label} 装订线(10mm)",
                gutter_ok,
                f"实测 {gutter_mm_list} mm",
            )

            # 奇偶页眉
            has_even_odd = b"evenAndOddHeaders" in settings_xml
            header_files = [n for n in names if n.startswith("word/header") and n.endswith(".xml")]
            checks.add(
                "DOCX",
                f"{label} 奇偶页眉",
                has_even_odd and len(header_files) >= 2,
                f"evenAndOddHeaders={has_even_odd}, header XML 数={len(header_files)}",
            )

            # word/media/ 图片数
            media_imgs = [
                n
                for n in names
                if n.startswith("word/media/")
                and n.lower().endswith((".png", ".jpg", ".jpeg", ".emf", ".wmf", ".svg"))
            ]
            checks.add(
                "DOCX",
                f"{label} word/media/ 图片数(≥{min_imgs})",
                len(media_imgs) >= min_imgs,
                f"实测 {len(media_imgs)} 张",
            )

            # 全 XML 文本扫描：旧虚构企名 & Emoji
            all_texts = []
            for n in names:
                if n.startswith("word/") and n.endswith(".xml"):
                    try:
                        r = ET.fromstring(zf.read(n))
                        all_texts.append("".join(r.itertext()))
                    except ET.ParseError:
                        pass
            joined = "\n".join(all_texts)
            old_corp_cnt = joined.count(FORBIDDEN_OLD_CORP)
            emoji_matches = EMOJI_RE.findall(joined)
            checks.add(
                "DOCX",
                f"{label} 旧企名与 Emoji 归零",
                old_corp_cnt == 0 and len(emoji_matches) == 0,
                f"旧企名={old_corp_cnt}, Emoji={len(emoji_matches)}",
            )


# ---------------------------------------------------------------------------
# 2. 出版稿 .md 核查
# ---------------------------------------------------------------------------
def _read_png_dimensions(png_path: Path) -> tuple[int, int] | None:
    try:
        with png_path.open("rb") as f:
            sig = f.read(24)
        if len(sig) < 24 or sig[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        w, h = struct.unpack(">II", sig[16:24])
        return w, h
    except OSError:
        return None


def _extract_fenced_python(md_text: str) -> list[tuple[int, str]]:
    blocks: list[tuple[int, str]] = []
    lines = md_text.splitlines()
    in_py = False
    start_line = 0
    buf: list[str] = []
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if not in_py:
            if stripped.startswith("```python") or stripped == "```py":
                in_py = True
                start_line = idx
                buf = []
        else:
            if stripped.startswith("```"):
                blocks.append((start_line, "\n".join(buf)))
                in_py = False
            else:
                buf.append(line)
    return blocks


def _extract_card_python_examples(md_text: str) -> list[tuple[int, str]]:
    """提取知识卡表格中 `| **示例** | ... |` 行的反引号代码片段（支持 <br> 换行）。"""
    examples: list[tuple[int, str]] = []
    lines = md_text.splitlines()
    in_code = False

    for idx, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if re.match(r"^\|\s*\*\*示例\*\*\s*\|", s):
            parts = s.strip("|").split("|", 1)
            if len(parts) < 2:
                continue
            cell = parts[1].strip()
            if cell.startswith("见下方代码块"):
                continue
            cell_norm = re.sub(r"<br\s*/?>", "\n", cell, flags=re.IGNORECASE)
            code_parts = re.findall(r"`([^`]+)`", cell_norm)
            if code_parts:
                code_str = "\n".join(code_parts).strip()
                # 排除纯命令行/非 Python 代码指令
                if code_str and not code_str.startswith(
                    ("python ", "pytest ", "pip ", "git ", "uvicorn ", "streamlit ", "curl ", "docker ")
                ):
                    examples.append((idx, code_str))
    return examples


def _check_markdown_tables(md_text: str) -> list[tuple[int, str]]:
    broken: list[tuple[int, str]] = []
    lines = md_text.splitlines()
    in_code = False
    expected_cols: int | None = None
    for idx, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            expected_cols = None
            continue
        if in_code:
            continue
        if s.startswith("|"):
            # 统计未转义的竖线
            unescaped = re.sub(r"\\\|", "", s)
            if not unescaped.endswith("|"):
                broken.append((idx, "行尾缺少 '|'"))
                continue
            cols = len(unescaped.split("|")) - 2
            if expected_cols is None:
                expected_cols = cols
            elif cols != expected_cols:
                broken.append((idx, f"列数不一致: 期望 {expected_cols}, 实测 {cols}"))
        else:
            expected_cols = None
    return broken


def check_markdown(checks: CheckCollector) -> None:
    print("\n=== 2. 出版稿 .md 核查（2 册） ===")
    targets = [
        ("上册 MD", PUB_ROOT / "上册/01-出版稿/教材正文.md", 20),
        ("下册 MD", PUB_ROOT / "下册/01-出版稿/教材正文_下册.md", 14),
    ]

    for label, path, expected_figs in targets:
        if not path.exists():
            checks.add("MD", f"{label} 存在性", False, f"文件缺失: {path.relative_to(REPO_ROOT)}")
            continue

        txt = path.read_text(encoding="utf-8")

        # 1) 围栏 Python 代码块 compile()
        fenced = _extract_fenced_python(txt)
        fenced_fail = []
        for ln, code in fenced:
            try:
                compile(code, f"{path.name}:L{ln}", "exec")
            except SyntaxError as e:
                fenced_fail.append(f"L{ln}:{e.msg}")
        checks.add(
            "MD",
            f"{label} 围栏 Python compile()",
            len(fenced) > 0 and len(fenced_fail) == 0,
            f"{len(fenced) - len(fenced_fail)}/{len(fenced)} 通过"
            + (f" (失败: {fenced_fail[:3]})" if fenced_fail else ""),
        )

        # 2) 知识卡内联 Python 示例 compile()
        cards = _extract_card_python_examples(txt)
        card_fail = []
        for ln, code in cards:
            try:
                compile(code, f"{path.name}:card:L{ln}", "exec")
            except SyntaxError as e:
                card_fail.append(f"L{ln}:{e.msg}")
        checks.add(
            "MD",
            f"{label} 知识卡示例 compile()",
            len(cards) > 0 and len(card_fail) == 0,
            f"{len(cards) - len(card_fail)}/{len(cards)} 通过"
            + (f" (失败: {card_fail[:3]})" if card_fail else ""),
        )

        # 3) 破表数
        broken_tables = _check_markdown_tables(txt)
        checks.add(
            "MD",
            f"{label} 破表数=0",
            len(broken_tables) == 0,
            f"实测 {len(broken_tables)} 处"
            + (f" ({broken_tables[:3]})" if broken_tables else ""),
        )

        # 4) Emoji & 旧企名
        emoji_cnt = len(EMOJI_RE.findall(txt))
        old_corp_cnt = txt.count(FORBIDDEN_OLD_CORP)
        checks.add(
            "MD",
            f"{label} Emoji=0 且旧企名=0",
            emoji_cnt == 0 and old_corp_cnt == 0,
            f"Emoji={emoji_cnt}, 旧企名={old_corp_cnt}",
        )

        # 5) 截断句核查（排除代码块内注释/字符串，检查行尾省略号截断）
        trunc_hits = []
        in_code = False
        for idx, line in enumerate(txt.splitlines(), 1):
            s = line.strip()
            if s.startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            # 检查以单省略号 `…` 结尾的残缺句（排除合理中文双省略号 `……` 或表格留白）
            if re.search(r"[^…]…$", s) or re.search(r"(?:学习目标|避坑锦囊|任务实施|步骤).{0,80}…\s*$", s):
                trunc_hits.append(f"L{idx}")
        checks.add(
            "MD",
            f"{label} 截断句=0",
            len(trunc_hits) == 0,
            f"实测 {len(trunc_hits)} 处" + (f" ({trunc_hits[:5]})" if trunc_hits else ""),
        )

        # 6) 附录顺序 A→B→C→D→E→F→G→后记
        headings = re.findall(r"^#{1,2}\s+(附录\s*[A-G]|后记).*$", txt, flags=re.MULTILINE)
        norm_headings = [re.sub(r"\s+", "", h) for h in headings]
        expected_order = ["附录A", "附录B", "附录C", "附录D", "附录E", "附录F", "附录G", "后记"]
        checks.add(
            "MD",
            f"{label} 附录严格 A→G→后记",
            norm_headings == expected_order,
            f"实测序列: {'→'.join(norm_headings)}",
        )

        # 7) 插图引用与高清 PNG 实测
        img_refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", txt)
        missing_imgs = []
        low_res_imgs = []
        unique_imgs = []
        for rel in img_refs:
            rel_clean = rel.strip()
            if rel_clean not in unique_imgs:
                unique_imgs.append(rel_clean)
            full = (path.parent / rel_clean).resolve()
            if not full.exists():
                missing_imgs.append(rel_clean)
            else:
                dims = _read_png_dimensions(full)
                if dims is None or max(dims) < 1000:
                    low_res_imgs.append(f"{full.name}({dims})")
        figs_ok = (
            len(unique_imgs) == expected_figs
            and len(missing_imgs) == 0
            and len(low_res_imgs) == 0
        )
        checks.add(
            "MD",
            f"{label} 插图引用({expected_figs} 幅高清 PNG)",
            figs_ok,
            f"引用 {len(unique_imgs)} 幅, 缺失={len(missing_imgs)}, 非高清={len(low_res_imgs)}",
        )


# ---------------------------------------------------------------------------
# 3. HTML 排版、24 份交互页与课程门户核查
# ---------------------------------------------------------------------------
class _HTMLInspector(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.external_assets: list[str] = []
        self.visible_text_chunks: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_l = tag.lower()
        if tag_l in ("script", "style", "code", "pre"):
            self._skip_depth += 1
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        for key in ("href", "src"):
            val = attr_map.get(key, "").strip()
            if not val:
                continue
            if val.startswith(("http://", "https://", "//")):
                if tag_l in ("script", "link", "img", "iframe"):
                    self.external_assets.append(f"<{tag_l} {key}={val}>")
            elif not val.startswith(("#", "javascript:", "mailto:", "data:", "blob:")):
                self.links.append(val)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in ("script", "style", "code", "pre") and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            self.visible_text_chunks.append(data)


def _check_html_links(html_path: Path) -> tuple[list[str], list[str], int]:
    content = html_path.read_text(encoding="utf-8")
    parser = _HTMLInspector()
    parser.feed(content)
    dead = []
    for raw_link in parser.links:
        clean = urllib.parse.unquote(raw_link.split("#", 1)[0].split("?", 1)[0])
        if not clean:
            continue
        target = (html_path.parent / clean).resolve()
        if not target.exists():
            dead.append(raw_link)
    visible_text = "".join(parser.visible_text_chunks)
    bare_backticks = visible_text.count("`")
    return dead, parser.external_assets, bare_backticks


def check_html_and_interactive(checks: CheckCollector) -> None:
    print("\n=== 3. HTML 排版、24 份交互页与门户核查 ===")

    # 3.1 formatted-上册/下册.html
    for label, rel in [
        ("formatted-上册.html", "上册/02-生成源与素材/formatted-上册.html"),
        ("formatted-下册.html", "下册/02-生成源与素材/formatted-下册.html"),
    ]:
        p = PUB_ROOT / rel
        if not p.exists():
            checks.add("HTML", label, False, "文件缺失")
            continue
        txt = p.read_text(encoding="utf-8")
        bad_ol = txt.count("</ol></li>")
        old_corp = txt.count(FORBIDDEN_OLD_CORP)
        checks.add(
            "HTML",
            f"{label} 结构与企名",
            bad_ol == 0 and old_corp == 0,
            f"畸形</ol></li>={bad_ol}, 旧企名={old_corp}",
        )

    # 3.2 24 份交互页
    inter_files = sorted(
        list((PUB_ROOT / "上册/03-交互式学习资料").glob("*.html"))
        + list((PUB_ROOT / "下册/03-交互式学习资料").glob("*.html"))
    )
    checks.add(
        "HTML",
        "交互页总数(=24)",
        len(inter_files) == 24,
        f"实测 {len(inter_files)} 份（上册 {len(list((PUB_ROOT / '上册/03-交互式学习资料').glob('*.html')))} + 下册 {len(list((PUB_ROOT / '下册/03-交互式学习资料').glob('*.html')))}）",
    )

    quote_bugs, bare_bt_pages, empty_shells, dead_links, ext_cdns = [], [], [], [], []
    for p in inter_files:
        txt = p.read_text(encoding="utf-8")
        if "'__V__'" in txt:
            quote_bugs.append(p.name)
        dead, ext, bt_cnt = _check_html_links(p)
        if bt_cnt > 0:
            bare_bt_pages.append(f"{p.name}({bt_cnt})")
        if dead:
            dead_links.append(f"{p.name}:{dead[:2]}")
        if ext:
            ext_cdns.append(f"{p.name}:{ext[:2]}")
        # 检查非 index 项目页非空壳（至少 8KB 且含自测/知识卡/工作页元素）
        if p.name != "index.html":
            if len(txt) < 8000 or ("工作页" not in txt and "知识卡" not in txt):
                empty_shells.append(p.name)

    checks.add(
        "HTML",
        "24 份交互页零缺陷核查",
        not (quote_bugs or bare_bt_pages or empty_shells or dead_links or ext_cdns),
        f"'__V__'Bug={len(quote_bugs)}, 裸反引号={len(bare_bt_pages)}, 空壳={len(empty_shells)}, 死链={len(dead_links)}, 外部CDN={len(ext_cdns)}",
    )

    # 3.3 课程门户
    portal = PUB_ROOT / "智慧职教课程门户_原型.html"
    if not portal.exists():
        checks.add("HTML", "智慧职教课程门户_原型.html", False, "文件缺失")
    else:
        ptxt = portal.read_text(encoding="utf-8")
        pdead, pext, _ = _check_html_links(portal)
        pct_bug = ptxt.count("100%%")
        old_corp = ptxt.count(FORBIDDEN_OLD_CORP)
        checks.add(
            "HTML",
            "课程门户零死链/零100%%/零CDN",
            len(pdead) == 0 and pct_bug == 0 and len(pext) == 0 and old_corp == 0,
            f"死链={len(pdead)}, '100%%'={pct_bug}, 外部CDN={len(pext)}, 旧企名={old_corp}",
        )


# ---------------------------------------------------------------------------
# 4. 微课视频（28 个）ffprobe 核查
# ---------------------------------------------------------------------------
def check_videos(checks: CheckCollector) -> None:
    print("\n=== 4. 微课视频核查（28 个） ===")
    upper_vids = sorted((PUB_ROOT / "上册/04-微课视频").glob("*.mp4"))
    lower_vids = sorted((PUB_ROOT / "下册/04-微课视频").glob("*.mp4"))
    all_vids = upper_vids + lower_vids

    legacy_dirs = [p for p in PUB_ROOT.rglob("_legacy") if p.is_dir()]
    checks.add(
        "Video",
        "视频数量(上15+下13=28)与0 _legacy/",
        len(upper_vids) == 15 and len(lower_vids) == 13 and len(legacy_dirs) == 0,
        f"上册={len(upper_vids)}, 下册={len(lower_vids)}, 合计={len(all_vids)}, _legacy={len(legacy_dirs)}",
    )

    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        for cand in ("/opt/homebrew/bin/ffprobe", "/usr/local/bin/ffprobe", "/usr/bin/ffprobe"):
            if Path(cand).exists():
                ffprobe = cand
                break
    if not ffprobe:
        checks.add("Video", "ffprobe 规格核查", False, "未找到 ffprobe 可执行文件")
        return

    bad_specs = []
    durations = []
    for vp in all_vids:
        cmd = [
            ffprobe,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_streams",
            "-show_format",
            str(vp),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            bad_specs.append(f"{vp.name}:ffprobe失败")
            continue
        info = json.loads(res.stdout)
        v_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
        a_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        if not v_streams or not a_streams:
            bad_specs.append(f"{vp.name}:缺音视频轨")
            continue
        vs, as_ = v_streams[0], a_streams[0]
        w, h = vs.get("width"), vs.get("height")
        fps = vs.get("r_frame_rate")
        acodec = as_.get("codec_name")
        sr = str(as_.get("sample_rate"))
        dur = float(info.get("format", {}).get("duration", 0.0))
        durations.append(dur)
        if not (w == 1920 and h == 1080 and fps == "30/1" and acodec == "aac" and sr == "48000"):
            bad_specs.append(f"{vp.name}({w}x{h},{fps},{acodec},{sr}Hz)")

    dur_range = f"{min(durations):.1f}s–{max(durations):.1f}s" if durations else "N/A"
    checks.add(
        "Video",
        "28 个视频 1920x1080/30fps/AAC 48000Hz",
        len(all_vids) == 28 and len(bad_specs) == 0,
        f"{len(all_vids) - len(bad_specs)}/{len(all_vids)} 通过 (时长 {dur_range})"
        + (f" 异常: {bad_specs[:3]}" if bad_specs else ""),
    )


# ---------------------------------------------------------------------------
# 5. 工程化项目（22 项）隔离复测 + 全仓库扫描
# ---------------------------------------------------------------------------
def _discover_projects() -> list[tuple[str, Path]]:
    projs: list[tuple[str, Path]] = []
    for vol, sub in [("上册", "上册/05-工程化项目"), ("下册", "下册/05-工程化项目")]:
        base = PUB_ROOT / sub
        for d in sorted(base.iterdir()):
            if d.is_dir() and not d.name.startswith(("_", ".")):
                projs.append((f"{vol}/{d.name}", d))
    return projs


def check_projects_and_repo(checks: CheckCollector, skip_projects: bool) -> None:
    print("\n=== 5. 工程化项目（22 项）与全仓库洁净度扫描 ===")
    projs = _discover_projects()
    checks.add(
        "Projects",
        "工程化项目总数(=22)",
        len(projs) == 22,
        f"实测 {len(projs)} 项（上册 13 + 下册 9）",
    )

    if not skip_projects:
        from concurrent.futures import ThreadPoolExecutor

        iso_root = Path(tempfile.gettempdir()) / "v3_final_check"
        tmp_root = Path(tempfile.gettempdir()) / "v3_final_pytest_tmp"
        for d in (iso_root, tmp_root, tmp_root / "tmp", tmp_root / "cache"):
            if d in (iso_root, tmp_root) and d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True, exist_ok=True)
        # 拷贝共享字体与目录结构（保持与上册/下册相对层级一致）
        for vol in ("上册", "下册"):
            src_dir = PUB_ROOT / vol / "05-工程化项目"
            dst_dir = iso_root / vol / "05-工程化项目"
            shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)

        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["MPLBACKEND"] = "Agg"

        def _test_one(item: tuple[str, Path]) -> dict[str, Any]:
            label, orig_path = item
            rel = orig_path.relative_to(PUB_ROOT)
            iso_proj = iso_root / rel

            # 1) 先独立运行 run.py
            run_py = iso_proj / "run.py"
            run_ok = False
            run_err = ""
            if run_py.exists():
                r_res = subprocess.run(
                    [sys.executable, "run.py"],
                    cwd=iso_proj,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=120,
                    check=False,
                )
                run_ok = r_res.returncode == 0
                if not run_ok:
                    run_err = f"{label}(rc={r_res.returncode})"
            else:
                run_err = f"{label}(缺run.py)"

            # 2) 再运行 pytest（缓存与临时目录完全隔离在项目外）
            basetemp = tmp_root / "tmp" / orig_path.name
            cachedir = tmp_root / "cache" / orig_path.name
            p_res = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    "-o",
                    "addopts=",
                    "-o",
                    f"cache_dir={cachedir}",
                    f"--basetemp={basetemp}",
                ],
                cwd=iso_proj,
                env=env,
                capture_output=True,
                text=True,
                timeout=240,
                check=False,
            )
            out = (p_res.stdout + "\n" + p_res.stderr).strip()
            m_pass = re.search(r"(\d+)\s+passed", out)
            m_skip = re.search(r"(\d+)\s+skipped", out)
            passed_n = int(m_pass.group(1)) if m_pass else 0
            skipped_n = int(m_skip.group(1)) if m_skip else 0
            pytest_ok = p_res.returncode == 0 and passed_n > 0
            pytest_err = "" if pytest_ok else f"{label}(rc={p_res.returncode})"
            return {
                "label": label,
                "run_ok": run_ok,
                "run_err": run_err,
                "pytest_ok": pytest_ok,
                "pytest_err": pytest_err,
                "passed": passed_n,
                "skipped": skipped_n,
            }

        with ThreadPoolExecutor(max_workers=4) as ex:
            proj_results = list(ex.map(_test_one, projs))

        total_passed_tests = sum(r["passed"] for r in proj_results)
        total_skipped_tests = sum(r["skipped"] for r in proj_results)
        pytest_fails = [r["pytest_err"] for r in proj_results if not r["pytest_ok"]]
        runpy_fails = [r["run_err"] for r in proj_results if not r["run_ok"]]
        per_proj = ", ".join(f"{r['label'].split('/')[-1]}={r['passed']}" for r in proj_results)
        print(f"  [INFO] 各项目 pytest passed 明细: {per_proj}")

        checks.add(
            "Projects",
            "22 项隔离副本 run.py 独立运行",
            len(runpy_fails) == 0,
            f"{len(projs) - len(runpy_fails)}/{len(projs)} 通过"
            + (f" (失败: {runpy_fails})" if runpy_fails else ""),
        )
        checks.add(
            "Projects",
            "22 项隔离副本 pytest 全量实测",
            len(pytest_fails) == 0,
            f"22/22 项通过, 累计 {total_passed_tests} passed, {total_skipped_tests} skipped, 0 failed"
            if not pytest_fails
            else f"失败项: {pytest_fails}",
        )
    else:
        print("  [SKIP] 已指定 --skip-projects，跳过 22 项隔离副本运行。")

    # 全仓库扫描 教材出版资料/
    text_exts = {
        ".md", ".py", ".html", ".htm", ".yaml", ".yml", ".json", ".txt",
        ".toml", ".cfg", ".ini", ".csv", ".plist", ".sh", ".css", ".js",
    }
    user_path_hits = []
    old_corp_hits = []
    todo_corp_hits = []
    pytest_caches = []
    pycaches = []
    runtime_dirs = []

    for dirpath, dirnames, filenames in os.walk(PUB_ROOT):
        # 跳过 .git
        if ".git" in dirnames:
            dirnames.remove(".git")
        for d in list(dirnames):
            full_d = Path(dirpath) / d
            rel_d = str(full_d.relative_to(PUB_ROOT))
            if d == ".pytest_cache":
                pytest_caches.append(rel_d)
            elif d == "__pycache__":
                pycaches.append(rel_d)
            elif d == "runtime":
                runtime_dirs.append(rel_d)
        for f in filenames:
            full_f = Path(dirpath) / f
            if full_f.suffix.lower() not in text_exts:
                continue
            try:
                content = full_f.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            rel_f = str(full_f.relative_to(PUB_ROOT))
            if FORBIDDEN_USER_PATH in content:
                user_path_hits.append(rel_f)
            if FORBIDDEN_OLD_CORP in content:
                old_corp_hits.append(rel_f)
            if FORBIDDEN_TODO_CORP in content:
                todo_corp_hits.append(rel_f)

    checks.add(
        "Repo",
        "全仓库本机路径泄露=0",
        len(user_path_hits) == 0,
        f"命中 {len(user_path_hits)} 个文件" + (f": {user_path_hits[:5]}" if user_path_hits else ""),
    )
    checks.add(
        "Repo",
        "全仓库旧企名残留=0",
        len(old_corp_hits) == 0,
        f"命中 {len(old_corp_hits)} 个文件" + (f": {old_corp_hits[:5]}" if old_corp_hits else ""),
    )
    checks.add(
        "Repo",
        "全仓库旧口径占位=0",
        len(todo_corp_hits) == 0,
        f"命中 {len(todo_corp_hits)} 个文件" + (f": {todo_corp_hits[:5]}" if todo_corp_hits else ""),
    )
    checks.add(
        "Repo",
        "全仓库缓存/运行期目录=0",
        len(pytest_caches) == 0 and len(pycaches) == 0 and len(runtime_dirs) == 0,
        f".pytest_cache={len(pytest_caches)}, __pycache__={len(pycaches)}, runtime/={len(runtime_dirs)}",
    )


# ---------------------------------------------------------------------------
# 6. 历史归档核查
# ---------------------------------------------------------------------------
def check_archive(checks: CheckCollector) -> None:
    print("\n=== 6. 历史归档目录核查 ===")
    legacy_root = REPO_ROOT / "教材书稿"
    archive_dir = legacy_root / "_archive_deprecated"
    stray_docs = [
        p.name
        for p in legacy_root.glob("*")
        if p.is_file()
        and (p.suffix.lower() == ".docx" or (p.suffix.lower() == ".md" and not p.name.startswith("_ARCHIVED_")))
    ]
    archived_files = sorted(p.name for p in archive_dir.glob("*")) if archive_dir.exists() else []
    has_docx = any(f.endswith(".docx") for f in archived_files)
    has_md = any(f.endswith(".md") for f in archived_files)
    checks.add(
        "Archive",
        "教材书稿/ 旧 .docx/.md 已封存于 _archive_deprecated/",
        archive_dir.exists() and len(stray_docs) == 0 and has_docx and has_md,
        f"根目录散落旧稿={len(stray_docs)}, 封存文件数={len(archived_files)}",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="教材出版资料 v3 全量自动化验收脚本")
    parser.add_argument("--skip-projects", action="store_true", help="跳过 22 项工程化项目隔离副本运行")
    args = parser.parse_args()

    print(f"验收根目录: {PUB_ROOT.name}/")
    checks = CheckCollector()

    check_docx(checks)
    check_markdown(checks)
    check_html_and_interactive(checks)
    check_videos(checks)
    check_projects_and_repo(checks, skip_projects=args.skip_projects)
    check_archive(checks)

    passed, total = checks.summary()
    print("\n============================================================")
    print(f"终极验收汇总: {passed}/{total} PASS ({passed / total * 100:.1f}%)")
    print("============================================================")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
