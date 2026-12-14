import os
# -*- coding: utf-8 -*-
"""Stage 2（html-template）：教材正文.md → 单个完整 HTML（合规 html_rules.md）。
- A4、封面节（无页码家具）+ 目录节（nav.doc-toc 两级）+ 正文节（页码重起 1）
- 全量 CSS 变量；宋体正文 12pt 首字缩进 2em；黑体标题；表格 thead/tbody
"""
import re
import html as H

import sys
SRC = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('TEXTBOOK_WORKSPACE', '/Users/joelgong/PycharmProjects/ai-course-teaching-resources') + '/教材书稿/教材正文.md'
DST = sys.argv[2] if len(sys.argv) > 2 else os.environ.get('TEXTBOOK_WORKSPACE', '/Users/joelgong/PycharmProjects/ai-course-teaching-resources') + '/教材书稿/output/txtbook101/stage2/formatted-Python编程基础新形态教材.html'
TITLE = sys.argv[3] if len(sys.argv) > 3 else None
SUB = sys.argv[4] if len(sys.argv) > 4 else None
BY = sys.argv[5] if len(sys.argv) > 5 else None

md = open(SRC, encoding='utf-8').read()
lines = md.split('\n')

# ---------- 提取书名区（封面用），正文从 内容提要 开始 ----------
i0 = next(i for i, l in enumerate(lines) if l.startswith('## 内容提要'))
title = TITLE or lines[0].lstrip('# ').strip()
sub = SUB or lines[2].strip('*').strip()
by = BY or lines[4].lstrip('> ').strip()

# ---------- 内联格式 ----------
def inline(s):
    s = H.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'`([^`]+)`',
               r'<span style="font-family:var(--ff-mono);font-size:var(--fs-code);color:var(--color-code)">\1</span>', s)
    return s

def table_html(rows):
    head = rows[0]
    body = [r for r in rows[1:] if not all(re.match(r'^:?-{2,}:?$', c.strip()) for c in r)]
    o = ['<table class="dt">']
    o.append('<thead><tr>' + ''.join(
        '<th style="font-family:var(--ff-heading);font-size:var(--fs-small);color:var(--color-table-head);background:var(--color-head-bg);text-align:left;padding:var(--spacing-cell);border:1px solid var(--color-border)">%s</th>'
        % inline(c) for c in head))
    o.append('</tr></thead><tbody>')
    for r in body:
        o.append('<tr>' + ''.join(
            '<td style="font-family:var(--ff-body);font-size:var(--fs-body);color:var(--color-text);padding:var(--spacing-cell);border:1px solid var(--color-border);text-align:left;vertical-align:top">%s</td>'
            % inline(c) for c in r))
        o.append('</tr>')
    o.append('</tbody></table>')
    return '\n'.join(o)

def para(s):
    return '<p style="font-family:var(--ff-body);font-size:var(--fs-body);color:var(--color-text);line-height:var(--lh-body);text-indent:2em;margin:0 0 var(--spacing-paragraph) 0">%s</p>' % inline(s)

def li_item(s, numbered):
    return '<li style="font-family:var(--ff-body);font-size:var(--fs-body);color:var(--color-text);line-height:var(--lh-body);margin:0 0 var(--spacing-li) 0">%s</li>' % inline(s)

def h1(s, sid):
    return '<h1 id="%s" style="font-family:var(--ff-heading);font-size:var(--fs-h1);font-weight:var(--fw-bold);color:var(--color-primary);line-height:var(--lh-heading);margin:var(--spacing-section) 0 var(--spacing-block) 0;text-indent:0">%s</h1>' % (sid, inline(s))

def h2(s):
    return '<h2 style="font-family:var(--ff-heading);font-size:var(--fs-h2);font-weight:var(--fw-bold);color:var(--color-h2);line-height:var(--lh-heading);margin:var(--spacing-block) 0 var(--spacing-paragraph) 0;text-indent:0">%s</h2>' % inline(s)

def h3(s):
    return '<h3 style="font-family:var(--ff-heading);font-size:var(--fs-h3);font-weight:var(--fw-bold);color:var(--color-text);line-height:var(--lh-heading);margin:var(--spacing-block) 0 var(--spacing-paragraph) 0;text-indent:0">%s</h3>' % inline(s)

# ---------- 解析正文 ----------
body = lines[i0:]
out = []
toc = []          # (level, text, id)
sec_no = 0
h2_count = 0
cur_list = None
i = 0
CN = '一二三四五六七八九十'
while i < len(body):
    ln = body[i].rstrip()
    if not ln.strip() or ln.strip() == '---':
        i += 1
        continue
    if ln.startswith('# '):
        sec_no += 1
        h2_count = 0
        sid = 'section-%d' % sec_no
        txt = ln[2:].strip()
        out.append(h1(txt, sid))
        toc.append((1, txt, sid))
        i += 1
        continue
    if ln.startswith('## '):
        h2_count += 1
        txt = ln[3:].strip()
        num = CN[h2_count - 1] if h2_count <= 10 else str(h2_count)
        numbered = '%s、%s' % (num, txt)
        sid = 'section-%d-%d' % (sec_no, h2_count)
        out.append(h2(numbered))
        toc.append((2, numbered, sid))
        i += 1
        continue
    if ln.startswith('### '):
        out.append(h3(ln[4:].strip()))
        i += 1
        continue
    if ln.startswith('|'):
        rows = []
        while i < len(body) and body[i].startswith('|'):
            cells = [c.strip() for c in body[i].strip().strip('|').split('|')]
            rows.append(cells)
            i += 1
        out.append(table_html(rows))
        continue
    if ln.startswith('> '):
        out.append('<p style="font-family:var(--ff-body);font-size:var(--fs-body);color:var(--color-muted);line-height:var(--lh-body);text-indent:2em;margin:0 0 var(--spacing-paragraph) 0">%s</p>' % inline(ln[2:].strip()))
        i += 1
        continue
    mnum = re.match(r'^(\d+)\.\s+(.*)', ln)
    if mnum:
        if cur_list != 'ol':
            if cur_list:
                out.append('</%s>' % cur_list)
            out.append('<ol style="margin:0 0 var(--spacing-paragraph) 0;padding-left:2em">')
            cur_list = 'ol'
        out.append(li_item(mnum.group(2), True))
        i += 1
        continue
    if ln.startswith('- '):
        if cur_list != 'ul':
            if cur_list:
                out.append('</%s>' % cur_list)
            out.append('<ul style="margin:0 0 var(--spacing-paragraph) 0;padding-left:2em">')
            cur_list = 'ul'
        out.append(li_item(ln[2:].strip(), False))
        i += 1
        continue
    if cur_list:
        out.append('</%s>' % cur_list)
        cur_list = None
    out.append(para(ln.strip()))
    i += 1
if cur_list:
    out.append('</%s>' % cur_list)
body_html = '\n'.join(out)

# ---------- 目录 ----------
toc_html = []
for lv, txt, sid in toc:
    if lv == 1:
        if toc_html and toc_html[-1] != '</li>':
            pass
        toc_html.append('<li><a href="#%s">%s</a>' % (sid, H.escape(txt)))
        toc_html.append('<ol class="toc-sub">')
        opened = True
    else:
        toc_html.append('<li><a href="#%s">%s</a></li>' % (sid, H.escape(txt)))
# 闭合未闭合的 h1 li
fixed = []
open_li = False
for item in toc_html:
    if item.startswith('<li><a') and 'toc-sub' not in item:
        if open_li:
            fixed.append('</ol></li>')
        open_li = item.startswith('<li><a') and True
        fixed.append(item)
    else:
        fixed.append(item)
if open_li:
    fixed.append('</ol></li>')
toc_list = '\n'.join(fixed)

html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="docx-page-size" content="A4">
<title>%s</title>
<style>
:root {
  --fs-h1: var(--typography-fontSize-h1, 18pt);
  --fs-h2: var(--typography-fontSize-h2, 15pt);
  --fs-h3: var(--typography-fontSize-h3, 13pt);
  --fs-body: var(--typography-fontSize-body, 12pt);
  --fs-small: var(--typography-fontSize-small, 10.5pt);
  --fs-code: 10.5pt;
  --fs-cover-title: 26pt;
  --ff-heading: var(--typography-fontFamily-heading, "SimHei");
  --ff-body: var(--typography-fontFamily-body, "SimSun");
  --ff-mono: "Courier New", monospace;
  --lh-body: 1.6;
  --lh-heading: 1.4;
  --fw-bold: 700;
  --color-primary: #1B4F72;
  --color-h2: #2874A6;
  --color-text: #212121;
  --color-muted: #5D6D7E;
  --color-border: #D5DBDB;
  --color-head-bg: #EBF1F7;
  --color-table-head: #1B4F72;
  --color-code: #B03A2E;
  --color-cover-sub: #566573;
  --spacing-paragraph: 0.7em;
  --spacing-block: 1.1em;
  --spacing-section: 2em;
  --spacing-cell: 6px 8px;
  --spacing-li: 0.35em;
  --page-content-width: 15.6cm;
}
body { max-width: var(--page-content-width); margin-left: auto; margin-right: auto; }
@page { @bottom-center { content: counter(page); } }
@page cover { @bottom-center { content: none; } }
section[role="cover"] { page: cover; }
.toc-list, .toc-list ol, .toc-list ul { list-style: none; }
.toc-sub { padding-left: 2em; }
nav.doc-toc a { text-decoration: none; color: var(--color-text); font-family: var(--ff-body); font-size: var(--fs-body); }
p.toc-title { font-family: var(--ff-heading); font-size: var(--fs-h1); font-weight: var(--fw-bold); color: var(--color-primary); text-align: center; }
.cover-title { font-family: var(--ff-heading); font-size: var(--fs-cover-title); font-weight: var(--fw-bold); color: var(--color-primary); text-align: center; }
.cover-sub { font-family: var(--ff-body); font-size: var(--fs-h3); color: var(--color-cover-sub); text-align: center; }
</style>
</head>
<body>
<section role="cover">
<p class="cover-title">%s</p>
<p class="cover-sub">%s</p>
<p class="cover-sub">&nbsp;</p>
<p class="cover-sub">%s</p>
<p class="cover-sub">&nbsp;</p>
<p class="cover-sub">重庆现代制造职业学院 智能控制学院</p>
<p class="cover-sub">重庆两江智造集团 精密制造事业部</p>
<p class="cover-sub">联合编写</p>
</section>
<section role="cover">
<nav class="doc-toc" aria-label="教材目录">
<p class="toc-title">目录</p>
<ol class="toc-list">
%s
</ol>
</nav>
</section>
<section role="body" data-page-restart="1">
%s
</section>
</body>
</html>
''' % (H.escape(title), H.escape(title), H.escape(sub), H.escape(by), toc_list, body_html)

open(DST, 'w', encoding='utf-8').write(html)
print('HTML 生成:', DST, len(html), '字符；目录条目', len(toc))
