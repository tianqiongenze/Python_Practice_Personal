# -*- coding: utf-8 -*-
"""金教材交互层：从两册书稿 md 解析项目数据，生成每项目交互式学习页 + 总索引。
交互：知识卡点击翻面（定义→误区）、实施步骤勾选进度、自测点击显示要点并自评、
工作页六单文本域（localStorage 保存）。产物：教材书稿/交互学习资料/。
"""
import html
import json
import os
import re

ROOT = os.environ.get('TEXTBOOK_WORKSPACE', os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '教材书稿', '交互学习资料')
os.makedirs(OUT, exist_ok=True)


def parse_volume(md_path, vol):
    md = open(md_path, encoding='utf-8').read()
    projects = []
    for chunk in re.split(r'\n# ', md)[1:]:
        lines = chunk.split('\n')
        title = lines[0].strip()
        if not re.match(r'项目[一二三四五六七八九十]+', title):
            continue
        wk = re.search(r'第 (\d+) 周单元', chunk)
        wk = 'W%02d' % int(wk.group(1)) if wk else ''
        cards = []
        for m in re.finditer(r'### (B\d\d [^\n]+)\n\n(\| 栏目 \|.*?\n(?:\|.*\n)+)', chunk):
            head, tbl = m.group(1), m.group(2)
            get = lambda label: (re.search(r'\| \*\*%s\*\* \| (.*?) \|' % label, tbl) or [None, ''])[1]
            cards.append({'head': head.strip(), 'define': get('定义'), 'scene': get('使用场景'),
                          'mis': get('误区自检')})
        steps = re.search(r'### 实施步骤\n\n((?:\d+\. .*\n)+)', chunk)
        steps = re.findall(r'\d+\. (.*)', steps.group(1)) if steps else []
        quiz = []
        qz = re.search(r'## 项目自测[^\n]*\n\n(.*?)## 拓展提升', chunk, re.S)
        if qz:
            for qm in re.finditer(r'\d+\. ([^\n]+)\n\n   > \*\*要点\*\*：([^\n]+)', qz.group(1)):
                quiz.append({'q': qm.group(1), 'a': qm.group(2)})
        ext = re.search(r'## 拓展提升[^\n]*\n\n([^\n]+)', chunk)
        slug = re.search(r'工程化项目仓库：`?([a-z0-9_]+)`?', chunk)
        projects.append({'vol': vol, 'title': title, 'wk': wk, 'cards': cards,
                         'steps': steps, 'quiz': quiz,
                         'extend': ext.group(1).strip() if ext else '',
                         'slug': slug.group(1) if slug else ''})
    return projects


def esc(s):
    return html.escape(s, quote=False)


def page_html(p):
    cards = '\n'.join('''
<div class="card" onclick="this.classList.toggle('flip')">
  <div class="face front"><div class="tag">%s</div><p>%s</p><p class="scene">%s</p><p class="hint">点击看误区自检 →</p></div>
  <div class="face back"><div class="tag">误区自检</div><p>%s</p><p class="hint">点击返回</p></div>
</div>''' % (esc(c['head'].split(' ')[0]), esc(' '.join(c['head'].split(' ')[1:])),
             esc(c['define']), esc(c['mis'])) for c in p['cards'])
    steps = '\n'.join('<li><label><input type="checkbox" onchange="prog()">%s</label></li>' % esc(s)
                      for s in p['steps'])
    quiz = '\n'.join('''
<div class="quiz">
  <p><b>Q%d.</b> %s</p>
  <button onclick="this.nextElementSibling.style.display='block';this.style.display='none'">显示要点</button>
  <p class="ans" style="display:none">%s</p>
  <div class="selfgrade">自评：
    <label><input type="radio" name="g%d" onchange="grade(this,'A')">会</label>
    <label><input type="radio" name="g%d" onchange="grade(this,'B')">基本会</label>
    <label><input type="radio" name="g%d" onchange="grade(this,'C')">需复习</label>
  </div>
</div>''' % (i + 1, esc(q['q']), esc(q['a']), i, i, i) for i, q in enumerate(p['quiz']))
    wp_rows = ''.join('''
<tr><td class="wp-name">%s</td><td class="wp-q">%s</td>
<td><textarea placeholder="随堂填写…" oninput="saveWP('%s',this)"></textarea></td></tr>'''
                     % (n, esc(q), '%s-%d' % (p['wk'] or p['title'][:2], k))
                     for k, (n, q) in enumerate([
        ('① 信息单', '本项目要解决什么问题？用到哪些知识？'),
        ('② 计划单', '打算怎么做？分几步？'),
        ('③ 决策单', '方案可行吗/值吗/谁拍板？'),
        ('④ 实施单', '做了什么？证据在哪（截图/commit）？'),
        ('⑤ 检查单', '对照避坑锦囊，逐项打钩结果？'),
        ('⑥ 评价单', '自评档位与理由；互评/教师意见。')]))
    return '''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s · 交互学习页</title>
<style>
:root{--p:#1B4F72;--a:#E67E22;--ink:#212121;--bg:#F7F9FC;--bd:#D5DBDB;--ok:#2E7D46}
body{font-family:"PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink);max-width:960px;margin:0 auto;padding:16px}
h1{color:var(--p);font-size:1.5em;border-bottom:3px solid var(--p);padding-bottom:8px}
h2{color:var(--p);font-size:1.15em;margin-top:1.6em}
.meta{color:#5D6D7E;font-size:.9em}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}
.card{perspective:900px;min-height:170px;cursor:pointer}
.face{position:absolute;backface-visibility:hidden;transition:transform .4s;background:#fff;border:1px solid var(--bd);border-radius:10px;padding:12px;width:100%%;box-sizing:border-box}
.front{transform:rotateY(0)}.back{transform:rotateY(180deg);background:#FDF3E7}
.card.flip .front{transform:rotateY(180deg)}.card.flip .back{transform:rotateY(0)}
.grid{display:grid;position:relative}
.card{position:relative;height:185px}
.face{position:absolute;height:100%%;overflow:auto}
.tag{display:inline-block;background:var(--p);color:#fff;border-radius:6px;padding:2px 8px;font-size:.8em}
.scene{color:#5D6D7E;font-size:.9em}.hint{color:var(--a);font-size:.8em;text-align:right}
ol.steps li{margin:.5em 0}.prog{color:var(--ok);font-weight:700}
.ans{background:#EEF4FB;border-left:4px solid var(--p);padding:8px}
button{background:var(--p);color:#fff;border:0;border-radius:6px;padding:6px 14px;cursor:pointer}
.selfgrade label{margin-right:12px;font-size:.9em}
table.wp{width:100%%;border-collapse:collapse}
table.wp td,table.wp th{border:1px solid var(--bd);padding:6px;vertical-align:top}
.wp-name{white-space:nowrap;font-weight:700;background:var(--head,#EBF1F7)}
.wp-q{color:#5D6D7E;font-size:.9em}
textarea{width:98%%;min-height:44px;font-family:inherit}
.note{background:#FFF9EC;border:1px solid #E3D5A8;padding:8px;border-radius:8px;font-size:.9em}
</style></head><body>
<h1>%s</h1>
<p class="meta">套书：%s｜周次：%s｜工程化项目：%s｜载体：雅迪集团重庆基地公司（人物虚构·数值教学改编）</p>
<h2>① 知识卡（点击翻面自检）</h2>
<div class="grid">%s</div>
<h2>② 任务实施核对清单（勾选计进度）</h2>
<ol class="steps" id="steps">%s</ol>
<p class="prog" id="prog"></p>
<h2>③ 项目自测（先作答，再显示要点并自评）</h2>
%s
<h2>④ 拓展提升（A 层）</h2><p>%s</p>
<h2>⑤ 工作页（六步法·填写自动保存在本机）</h2>
<table class="wp">%s</table>
<p class="note">使用说明：本页为随堂交互资料，勾选/填写内容仅保存在本机浏览器；教材正文与工单为提交与评价依据。资源：工程化项目仓库 <code>%s</code>。</p>
<script>
function prog(){var b=document.querySelectorAll('#steps input');var n=0;b.forEach(function(x){if(x.checked)n++});
document.getElementById('prog').textContent='实施进度：'+n+' / '+b.length;localStorage.setItem('__V__'+'%s-steps',JSON.stringify(Array.from(b).map(x=>x.checked)));}
(function(){var s=localStorage.getItem('__V__'+'%s-steps');if(s){var a=JSON.parse(s);var b=document.querySelectorAll('#steps input');a.forEach(function(v,i){if(b[i])b[i].checked=v});prog();}})();
function grade(el,g){el.closest('.selfgrade').querySelectorAll('label').forEach(l=>l.style.background='');el.parentElement.style.background='#D5E8D4';localStorage.setItem('__V__'+'%s-g'+el.name,g);}
function saveWP(k,ta){localStorage.setItem('wp-'+k,ta.value);}
(function(){document.querySelectorAll('textarea[oninput^="saveWP"]').forEach(function(ta){var m=ta.getAttribute('oninput').match(/'([^']+)'/);var v=localStorage.getItem('wp-'+m[1]);if(v)ta.value=v;});})();
</script></body></html>''' % (esc(p['title']), esc(p['title']), '上册' if p['vol'] == 'shang' else '下册',
                              esc(p['wk']), esc(p['slug']), cards, steps, quiz, esc(p['extend']),
                              wp_rows, esc(p['slug']), esc(p['wk'] or p['title'][:2]),
                              esc(p['wk'] or p['title'][:2]), esc(p['title'][:3]))


def main():
    allp = []
    for vol, path in (('shang', '教材书稿/教材正文.md'), ('xia', '教材书稿/教材正文_下册.md')):
        allp += parse_volume(os.path.join(ROOT, path), vol)
    links = []
    for i, p in enumerate(allp, 1):
        fn = '项目%02d_%s.html' % (i, re.sub(r'[^\u4e00-\u9fffa-zA-Z0-9]', '', p['title'])[:18])
        open(os.path.join(OUT, fn), 'w', encoding='utf-8').write(page_html(p))
        links.append('<li><a href="%s">%s（%s·%s）</a></li>' % (fn, esc(p['title']),
                     '上册' if p['vol'] == 'shang' else '下册', esc(p['wk'])))
        print('✓', fn)
    idx = '''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<title>交互学习资料总索引</title><style>body{font-family:"PingFang SC",sans-serif;max-width:860px;margin:30px auto;color:#212121}
h1{color:#1B4F72}li{margin:.4em 0}a{color:#1B4F72}</style></head><body>
<h1>交互学习资料总索引（金教材·新形态配套）</h1>
<p>覆盖套书上下册 %d 个项目。每页含：知识卡翻面自检｜实施步骤核对清单｜项目自测即时反馈与自评｜六步法工作页（本机保存）。载体：雅迪集团重庆基地公司（人物虚构·数值教学改编）。</p>
<ol>%s</ol>
<p style="color:#5D6D7E">配套：教材正文（docx）· 分层工单（活页）· 工程化项目仓库 · 微课视频。正式出版时由平台方统一生成二维码活码。</p>
</body></html>''' % (len(allp), '\n'.join(links))
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(idx)
    print('== 交互页', len(allp), '个 + index.html')


if __name__ == '__main__':
    main()
