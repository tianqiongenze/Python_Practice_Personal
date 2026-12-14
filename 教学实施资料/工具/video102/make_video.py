# -*- coding: utf-8 -*-
"""微课视频生成器 v2（雅迪场景重难点重制版）。
配方与课程既定管线一致：matplotlib 帧 PNG → say 中文旁白（分卡对齐）→ ffmpeg 合成 H.264+AAC 1280x720。
用法：python3 make_video.py   （生成 1 个修复 + 3 个雅迪场景重难点微视频）
"""
import os
import subprocess
import tempfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = '/Users/joelgong/PycharmProjects/ai-course-teaching-resources'
# 中文字体
CN_FONT = None
for cand in ['/System/Library/Fonts/PingFang.ttc', '/System/Library/Fonts/STHeiti Light.ttc',
             '/System/Library/Fonts/Hiragino Sans GB.ttc']:
    if os.path.exists(cand):
        CN_FONT = cand
        break
if CN_FONT:
    font_manager.fontManager.addfont(CN_FONT)
plt.rcParams['font.family'] = ['Hiragino Sans GB', 'PingFang SC', 'Heiti TC', 'sans-serif']

PRIMARY, ACCENT, BG, INK = '#1B4F72', '#E67E22', '#F7F9FC', '#212121'


def draw_card(title, bullets, foot, out_png, code=None):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.add_patch(plt.Rectangle((0, 0.86), 1, 0.14, color=PRIMARY))
    ax.text(0.04, 0.93, title, color='white', fontsize=30, fontweight='bold', va='center')
    ax.text(0.96, 0.93, foot, color='#BDC3C7', fontsize=14, ha='right', va='center')
    y = 0.76
    for b in bullets:
        ax.text(0.05, y, b, color=INK, fontsize=21, va='center')
        y -= 0.115
    if code:
        ax.add_patch(plt.Rectangle((0.04, 0.04), 0.92, y + 0.02, color='#2C3E50', alpha=0.97))
        ax.text(0.06, y - 0.05, code, color='#A9DFBF', fontsize=15,
                family='monospace', va='top')
    fig.savefig(out_png, facecolor=BG)
    plt.close(fig)


def synth(title, slides, out_mp4):
    """slides: [(title, bullets, narration, code|None)]"""
    tmp = tempfile.mkdtemp(prefix='weike_')
    parts = []
    for i, (t, bs, nar, code) in enumerate(slides):
        png = os.path.join(tmp, f'c{i:02d}.png')
        draw_card(t, bs, '雅迪集团重庆基地公司 · 校企共建微课', png, code)
        wav = os.path.join(tmp, f'c{i:02d}.aiff')
        m4a = os.path.join(tmp, f'c{i:02d}.m4a')
        subprocess.run(['say', '-v', 'Tingting', '-o', wav, nar], check=True, timeout=120)
        subprocess.run(['ffmpeg', '-y', '-v', 'quiet', '-i', wav, '-c:a', 'aac', m4a],
                       check=True, timeout=120)
        dur = float(subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries',
                                    'format=duration', '-of', 'csv=p=0', m4a],
                                   capture_output=True, text=True).stdout.strip() or 5)
        dur = max(4.0, min(dur + 1.2, 60.0))
        seg = os.path.join(tmp, f's{i:02d}.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'quiet', '-loop', '1', '-i', png,
                        '-i', m4a, '-t', f'{dur:.2f}', '-c:v', 'libx264', '-r', '24',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', seg],
                       check=True, timeout=180)
        parts.append(seg)
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as f:
        for seg in parts:
            f.write(f"file '{seg}'\n")
    subprocess.run(['ffmpeg', '-y', '-v', 'quiet', '-f', 'concat', '-safe', '0',
                    '-i', lst, '-c', 'copy', out_mp4], check=True, timeout=300)
    print('生成:', out_mp4, '%.1fMB' % (os.path.getsize(out_mp4) / 1048576))


V = os.path.join(ROOT, '03-Python程序设计-项目实战', '微课视频')

# ① 修复：向量化加速赛跑（原视频无音轨）——雅迪场景重制
synth('向量化加速赛跑：从循环到向量（雅迪场景）', [
 ('为什么慢？——Python 层的 for',
  ['逐点计算：解释器每步都有开销', '10 万点信号 ≈ 10 万次装箱循环', '雅迪总装线振动采集：1 天就是上亿点'],
  '同学们好。在雅迪基地的车架焊装线上，振动采集一天就是上亿个数据点。如果用 Python 的 for 循环逐点计算特征，慢到没法用。我们先看看它为什么慢。',
  "import numpy as np\nfor i in range(len(x)):\n    s += x[i] * x[i]"),
 ('向量化：循环下沉到 C',
  ['`x*x` 整段数组一次算完', '内存连续 + C 级批量执行', '代码更短，速度更快，Bug 更少'],
  '向量化把循环下沉到 C 实现，整段数组一次算完。同样的均值方差，代码从五行变一行，速度提升百倍。',
  "mu = x.mean()\nsigma = x.std()\nk = ((x-mu)**4).mean()/sigma**4-3"),
 ('赛跑实测：100 倍不是神话',
  ['1 万点信号：循环 5.2ms，向量化 0.05ms', '数据越大，差距越大', '结论：先向量化，再谈硬件'],
  '实测一万点信号：循环五点二毫秒，向量化零点零五毫秒，一百倍。结论记住一句话：先向量化，再谈硬件。下课。',
  None),
], os.path.join(V, '向量化加速赛跑_雅迪场景重制.mp4'))

# ② 雅迪场景·W06 多源采集三要素
synth('多源采集三要素：超时·重试·跳过（雅迪场景）', [
 ('场景：焊装/涂装/总装三线同采',
  ['三个车间 PLC 一并接入', '一台卡死，全线停摆？', '采集中枢必须"保节拍"'],
  '在雅迪基地，焊装、涂装、总装三个车间的 PLC 要同时接入采集中枢。最怕什么？一台设备网络卡住，整个采集循环被拖死。所以每个点位必须有三件事：超时、重试、跳过。',
  "resp = read(addr, timeout=3)"),
 ('超时：3 秒等不到就按失败处理',
  ['不设超时 = 无限等待', '节拍被打乱，后面的点位全饿着', '超时是采集的第一道保险'],
  '第一，超时。三秒等不到响应就按失败处理，绝不无限等待——保住采集节拍是第一位的。',
  None),
 ('重试与跳过：抗抖动，保整体',
  ['重试 1~2 次：瞬时网络抖动不丢数', '连败达阈值：标记离线并告警', '跳过故障点位，其余继续采集'],
  '第二，重试。瞬时抖动重试一到两次，不丢数据。第三，跳过。连续失败达到阈值就标记离线告警，跳过它，让其他设备继续采。三件事缺一不可，下课。',
  None),
], os.path.join(V, 'W06_知识卡片_多源采集三要素_雅迪场景.mp4'))

# ③ 雅迪场景·W08 模型上线三件套
synth('模型上线三件套：口径·降级·留痕（雅迪场景）', [
 ('场景：焊点缺陷诊断模型上产线',
  ['训练 F1=0.85 就能直接上？不行', '工业 AI 铁律：验证不够不上线', '上线之后还要"留后路"'],
  '在雅迪基地，焊点缺陷诊断模型训练 F1 到了零点八五，能直接上产线吗？不行。工业 AI 有上线三件套。',
  None),
 ('第一件：预处理口径与训练一致',
  ['上线口径 = 训练口径（逐字对齐）', '采样率/窗口/归一化参数一处都不能偏', '口径漂移 = 指标虚高'],
  '第一件，预处理口径。线上的采样率、窗口、归一化参数必须和训练逐字对齐，口径一漂移，指标就是虚的。',
  None),
 ('第二件降级 + 第三件留痕',
  ['模型不可用→退回阈值规则/转人工', '每次预测：时间戳+输入+结果+版本落日志', '可追溯，才敢把 AI 放到产线上'],
  '第二件，降级。模型不可用就退回阈值规则或者转人工，产线不能等模型。第三件，留痕。每次预测把时间戳、输入、结果、模型版本落日志，可追溯才敢把 AI 放到产线上。三件套配齐，F1 才有资格变成生产力。下课。',
  None),
], os.path.join(V, 'W08_知识卡片_模型上线三件套_雅迪场景.mp4'))

# ④ 雅迪场景·上册 W02 重难点（边界值与多级告警）
synth('边界值取 Salz：告警逻辑第一坑（雅迪场景）', [
 ('场景：焊接工位温度告警',
  ['预警线 80℃：80.0 整报不报？', '边界值取错 = 漏报/误报', '答案在工艺文件里，不在感觉里'],
  '在雅迪车架焊接工位，温度预警线定在八十摄氏度。 eighty 点零整，报还是不报？边界值取错，要么漏报要么误报。答案不在感觉里，在工艺文件里。',
  "if temp >= 80:  # 到线即报\nelif temp > 95: # 严格大于"),
 ('连续判档：elif 只认第一个命中',
  ['多个独立 if 会连环触发', 'elif 命中即停，档位唯一', '从高到低排：先危险后预警'],
  '第二，连续判档要用 elif，命中即停，保证一台设备同一时刻只有一个告警档位。顺序从高到低排，先危险再预警。把边界值一个一个亲手验证，这是告警工程师的基本功。下课。',
  None),
], os.path.join(ROOT, '02-程序设计基础', '微课视频', 'W02_重难点_边界值与多级告警_雅迪场景.mp4'))

print('全部完成')
