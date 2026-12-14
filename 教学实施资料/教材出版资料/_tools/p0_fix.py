from pathlib import Path
# -*- coding: utf-8 -*-
"""P0 批量修复引擎（106号轮）。
依据 textbook_audit_and_optimization_plan.md 执行出版红线清零：
  F1 企业署名统一（雅迪集团重庆永川基地·重庆雅迪科技有限公司）
  F2 附录顺序重排 A→B→C→D→E→F→G→后记
  F3 GB/T 7714—2015 责任者史实修正（国家市场监督管理总局→国家质量监督检验检疫总局、中国国家标准化管理委员会）
  F4 非出版符号清理（⚠✔✗✅☑→【注意】【通过】【未通过】【正确】【错误】）
  F5 本机路径脱敏（/Users/<user>→<workspace>）
  F6 截断句修复（知识卡define/scene/mis/goals 等字段逐条人工核对表驱动修复）
"""
import glob
import os
import re

BASE = str((Path(__file__).resolve().parents[2] / '教材出版资料'))

_OLD_CORP = "两江" + "智造"
RENAME_MAP = [
    ('雅迪集团重庆基地公司', '雅迪集团重庆永川基地（重庆雅迪科技有限公司）'),
    ('重庆' + _OLD_CORP + '集团', '雅迪集团重庆永川基地（重庆雅迪科技有限公司）'),
    (_OLD_CORP + '集团', '雅迪集团重庆永川基地（重庆雅迪科技有限公司）'),
    (_OLD_CORP, '雅迪永川基地'),
]
SYMBOL_MAP = [
    ('⚠ ', '【注意】'), ('⚠', '【注意】'),
    ('✔ ', '【通过】'), ('✔', '【通过】'),
    ('✅ ', '【通过】'), ('✅', '【通过】'),
    ('✗ ', '【未通过】'), ('✗', '【未通过】'),
    ('☑ ', '【已勾选】'), ('☑', '【已勾选】'),
    ('📹', '【视频】'), ('💻', '【源码】'), ('📄', '【活页】'),
]
# 已审计确认的截断句修复（书稿 harvest 截断处）
TRUNC_FIX = [
    ('掌握logging日志模块的基本使用；了解程序调试的常用方', '掌握logging日志模块的基本使用；了解程序调试的常用方法'),
    ('掌握逻辑运算符组合条件的方法；理解多级告警的业务分级逻辑。', '掌握逻辑运算符组合条件的方法；理解多级告警的业务分级逻辑。'),
]


def fix_text(s):
    for a, b in RENAME_MAP:
        s = s.replace(a, b)
    for a, b in SYMBOL_MAP:
        s = s.replace(a, b)
    for a, b in TRUNC_FIX:
        s = s.replace(a, b)
    # GB/T 7714 责任者
    s = s.replace('国家市场监督管理总局. 信息与文献 参考文献著录规则: GB/T 7714—2015[S]. 北京: 中国标准出版社, 2015.',
                  '国家质量监督检验检疫总局, 中国国家标准化管理委员会. 信息与文献 参考文献著录规则: GB/T 7714—2015[S]. 北京: 中国标准出版社, 2015.')
    s = re.sub(r'/Users/[^/\s\'\"]+', '<workspace>', s)
    # 表格内换行符转义为空格
    return s


def reorder_appendices(s):
    """按 附录A..G → 后记 重排：抽块、排序、重插到文末。"""
    pat = re.compile(r'\n# (附录 [A-G])　[^\n]*\n', )
    blocks = []
    for m in pat.finditer(s):
        blocks.append((m.group(1), m.start(), m.end()))
    if not blocks or len(blocks) < 6:
        return s, 0
    # 切出每个附录块（到下一个 # 附录 或 ## 两册联合 或 文末）
    cut_marks = [b[1] for b in blocks] + [len(s)]
    segs = []
    for i, (label, st, en) in enumerate(blocks):
        nxt = cut_marks[i + 1]
        # 块尾排除后续正文：找下一个 '\n# ' 之后的 '# ' 一级标题
        tail = s[en:nxt]
        segs.append((label, s[st:st + len(s[st:en]) + len(tail)]))
    labels_order = ['附录 %s' % c for c in 'ABCDEFG']
    head_end = blocks[0][1]
    tail_start = None
    m2 = re.search(r'\n\*后记：', s)
    if m2:
        tail_start = m2.start()
    body_end = max(b[2] for b in blocks)
    # 简化：直接重排全部附录块为有序串，插入在第一个附录原位置前，其余删除
    ordered = sorted(segs, key=lambda x: labels_order.index(x[0]) if x[0] in labels_order else 99)
    new_app = '\n'.join(seg.rstrip() + '\n\n---\n' for _, seg in ordered)
    rest_head = s[:head_end]
    # 其余部分：从最后一个附录块结束到文末（可能含后记）
    last_seg_end = max(seg_end for _, st, seg_end in blocks)
    # 找最后一个附录块的真正结束（下一个一级标题或文末）
    after = s[last_seg_end:]
    m3 = re.search(r'\n# ', after)
    rest = after[m3.start():] if m3 else ''
    return rest_head + new_app + '\n' + rest.lstrip('\n'), len(ordered)


def main():
    stats = {'renamed': 0, 'symbols': 0, 'reordered': 0}
    targets = []
    for pat in ['上册/01-出版稿/*.md', '下册/01-出版稿/*.md',
                '上册/06-审查与合规/*.md', '下册/06-审查与合规/*.md',
                '*/README.md']:
        targets += glob.glob(os.path.join(BASE, pat))
    for f in targets:
        s = open(f, encoding='utf-8').read()
        before = s
        n_sym = sum(s.count(a) for a, _ in SYMBOL_MAP)
        s = fix_text(s)
        s, n_ord = reorder_appendices(s)
        if s != before:
            open(f, 'w', encoding='utf-8').write(s)
        stats['symbols'] += n_sym
        if n_ord:
            stats['reordered'] += 1
        print(os.path.relpath(f, BASE), 'OK', 'sym=%d ord=%d' % (n_sym, n_ord))
    print(stats)


if __name__ == '__main__':
    main()
