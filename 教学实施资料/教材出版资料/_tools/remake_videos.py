# -*- coding: utf-8 -*-
"""微课视频全量重制引擎 v4.0（金教材融媒体标准 · 28/28 全覆盖）。
规格：1920x1080 / 30 fps / H.264 (yuv420p) / AAC 48000 Hz + 底部高对比度同步字幕条。
升级要点：
1. 统一正式丛书名「智能制造专业群 Python 数据技能系列新形态一体化教材 · 重庆雅迪科技有限公司」；
2. 全面新增底部高对比度同步字幕条（对齐 JY/T 0650—2022 无障碍与移动端扫码观看规范）；
3. 全量覆盖上下册全部 28 个微课视频（上册 15 个 + 下册 13 个），彻底消除旧版空白三行字视频；
4. 强制绑定 macOS 原生中文字体（Hiragino Sans GB / PingFang SC / STHeiti），零 [字] 豆腐块；
5. 自动相对定位目录，无本机绝对路径；先主线程绘制高清 PNG，再多线程并行合成音视频，原子替换目标 MP4。

用法：
  python remake_videos.py --all          # 重制全部 28 个微课视频（默认）
  python remake_videos.py --v3-targets   # 仅重制原 v3 的 8 个核心视频
  python remake_videos.py <关键字>        # 仅重制文件名包含该关键字的视频
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import shutil
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image

# 自动定位「教材出版资料」根目录（脚本位于 教材出版资料/_tools/remake_videos.py）
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORG = '重庆雅迪科技有限公司 · 永川基地'
FOOTER_RIGHT = '智能制造专业群 Python 数据技能系列新形态一体化教材 · 重庆雅迪科技有限公司'

PRIMARY = '#1B4F72'
PRIMARY_DARK = '#0F2942'
ACCENT = '#E67E22'
BG = '#F4F7FA'
CARD_BG = '#FFFFFF'
CARD_EDGE = '#D5E1EC'
CODE_BG = '#1E293B'
CODE_HEADER = '#0F172A'
CODE_TEXT = '#E2F8E9'
INK = '#1F2937'
MUTED = '#5B6B7C'

FONT_CANDS = [
    '/System/Library/Fonts/Hiragino Sans GB.ttc',
    '/System/Library/Fonts/PingFang.ttc',
    '/System/Library/Fonts/STHeiti Medium.ttc',
    '/System/Library/Fonts/Supplemental/Songti.ttc',
    '/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
]

CN_FONT_PATH = next((p for p in FONT_CANDS if os.path.exists(p)), None)
if CN_FONT_PATH:
    try:
        font_manager.fontManager.addfont(CN_FONT_PATH)
    except Exception:
        pass

plt.rcParams['font.family'] = ['Hiragino Sans GB', 'PingFang SC', 'Heiti SC', 'Arial Unicode MS', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False


def get_fp(size=20, bold=False):
    weight = 'bold' if bold else 'normal'
    if CN_FONT_PATH:
        return font_manager.FontProperties(fname=CN_FONT_PATH, size=size, weight=weight)
    return font_manager.FontProperties(family='Hiragino Sans GB', size=size, weight=weight)


def fig_path(vol, filename):
    if not filename:
        return None
    p = os.path.join(ROOT, vol, '02-生成源与素材', 'figures', filename)
    return p if os.path.exists(p) else None


def wrap_cn(text, max_chars=24):
    """中英文混排自动换行，避免文字溢出卡片右边界。"""
    lines = []
    for raw in text.split('\n'):
        cur = ''
        width = 0.0
        for ch in raw:
            w = 1.0 if ord(ch) > 127 else 0.55
            if width + w > max_chars and cur:
                lines.append(cur)
                cur = ch
                width = w
            else:
                cur += ch
                width += w
        if cur or not lines:
            lines.append(cur)
    return '\n'.join(lines)


def make_subtitle_text(narration, max_chars=44, max_lines=2):
    """从配音稿提取高可读性同步字幕（最多 2 行）。"""
    clean = narration.replace('\n', ' ').strip()
    wrapped = wrap_cn(clean, max_chars=max_chars).splitlines()
    if len(wrapped) <= max_lines:
        return '\n'.join(wrapped)
    kept = wrapped[:max_lines]
    if len(kept[-1]) > 2:
        kept[-1] = kept[-1][:-1] + '…'
    return '\n'.join(kept)


def draw_image_card(fig, ax, img_path, box, caption=None):
    x0, y0, w, h = box
    card = FancyBboxPatch(
        (x0, y0), w, h,
        boxstyle='round,pad=0.008,rounding_size=0.015',
        facecolor=CARD_BG, edgecolor=CARD_EDGE, linewidth=1.8, zorder=2
    )
    ax.add_patch(card)

    cap_h = 0.042 if caption else 0.012
    pad_x, pad_y = 0.014, 0.014
    avail_w = w - 2 * pad_x
    avail_h = h - cap_h - 2 * pad_y

    with Image.open(img_path) as im:
        im_rgba = im.convert('RGBA')
        iw, ih = im_rgba.size
        box_px_w = avail_w * 1920.0
        box_px_h = avail_h * 1080.0
        scale = min(box_px_w / iw, box_px_h / ih)
        draw_w = (iw * scale) / 1920.0
        draw_h = (ih * scale) / 1080.0
        ix0 = x0 + pad_x + (avail_w - draw_w) / 2.0
        iy0 = y0 + cap_h + pad_y + (avail_h - draw_h) / 2.0
        iax = fig.add_axes([ix0, iy0, draw_w, draw_h], zorder=4)
        iax.imshow(im_rgba)
        iax.axis('off')

    if caption:
        ax.text(
            x0 + w / 2.0, y0 + 0.020, caption,
            color=MUTED, fontproperties=get_fp(13.5, bold=False),
            ha='center', va='center', zorder=5
        )


def draw_code_card(ax, code, box, header_text='Python 3 · 工业实战代码（重庆雅迪科技有限公司）'):
    x0, y0, w, h = box
    card = FancyBboxPatch(
        (x0, y0), w, h,
        boxstyle='round,pad=0.004,rounding_size=0.014',
        facecolor=CODE_BG, edgecolor='#334155', linewidth=1.8, zorder=2
    )
    ax.add_patch(card)
    hdr_h = 0.044
    ax.add_patch(Rectangle((x0, y0 + h - hdr_h), w, hdr_h, facecolor=CODE_HEADER, edgecolor='none', zorder=3))
    for idx, col in enumerate(['#EF4444', '#F59E0B', '#10B981']):
        ax.plot(x0 + 0.018 + idx * 0.014, y0 + h - hdr_h / 2.0, 'o', color=col, markersize=7, zorder=4)
    ax.text(
        x0 + 0.068, y0 + h - hdr_h / 2.0, header_text,
        color='#94A3B8', fontproperties=get_fp(13, bold=False),
        va='center', ha='left', zorder=4
    )

    line_count = max(1, len(code.splitlines()))
    fsize = 15.5 if line_count <= 8 else (13.5 if line_count <= 11 else 12.0)
    ax.text(
        x0 + 0.018, y0 + h - hdr_h - 0.020, code,
        color=CODE_TEXT, fontproperties=get_fp(fsize, bold=False),
        va='top', ha='left', linespacing=1.38, zorder=4
    )


def draw_slide(title, bullets, png, narration='', code=None, image=None, caption=None,
               page_idx=1, total_pages=3, badge=None):
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    # 顶栏与橙色装饰线
    ax.add_patch(Rectangle((0, 0.880), 1, 0.120, facecolor=PRIMARY, edgecolor='none', zorder=1))
    ax.add_patch(Rectangle((0, 0.871), 1, 0.009, facecolor=ACCENT, edgecolor='none', zorder=2))
    ax.text(0.032, 0.940, title, color='white', fontproperties=get_fp(29, bold=True), va='center', ha='left', zorder=3)
    ax.text(0.968, 0.940, ORG, color='#DCE8F2', fontproperties=get_fp(15.5, bold=True), va='center', ha='right', zorder=3)

    # 底部同步字幕条（JY/T 0650—2022 无障碍与移动端适配）
    sub_y0, sub_h = 0.042, 0.066
    ax.add_patch(Rectangle((0, sub_y0), 1, sub_h, facecolor=PRIMARY_DARK, edgecolor='none', zorder=6))
    sub_tag = FancyBboxPatch(
        (0.028, sub_y0 + 0.016), 0.056, 0.034,
        boxstyle='round,pad=0.002,rounding_size=0.006',
        facecolor=ACCENT, edgecolor='none', zorder=7
    )
    ax.add_patch(sub_tag)
    ax.text(0.056, sub_y0 + 0.033, '同步字幕', color='white', fontproperties=get_fp(12.5, bold=True),
            ha='center', va='center', zorder=8)
    sub_str = make_subtitle_text(narration, max_chars=48, max_lines=2)
    ax.text(0.098, sub_y0 + sub_h / 2.0, sub_str, color='#F8FAFC',
            fontproperties=get_fp(15.5, bold=False), ha='left', va='center', linespacing=1.3, zorder=8)

    # 版权底栏
    ax.add_patch(Rectangle((0, 0), 1, 0.042, facecolor='#E9EFF5', edgecolor='none', zorder=1))
    ax.text(0.032, 0.021, f'第 {page_idx} / {total_pages} 页', color=PRIMARY,
            fontproperties=get_fp(13, bold=True), va='center', ha='left', zorder=2)
    ax.text(0.968, 0.021, FOOTER_RIGHT, color=MUTED,
            fontproperties=get_fp(12.5, bold=False), va='center', ha='right', zorder=2)

    has_img = bool(image and os.path.exists(image))
    has_code = bool(code)
    content_y0 = 0.124
    content_h = 0.724

    if has_img and has_code:
        top_card = FancyBboxPatch(
            (0.03, 0.640), 0.44, 0.208,
            boxstyle='round,pad=0.006,rounding_size=0.012',
            facecolor=CARD_BG, edgecolor=CARD_EDGE, linewidth=1.6, zorder=2
        )
        ax.add_patch(top_card)
        ax.add_patch(Rectangle((0.03, 0.640), 0.007, 0.208, facecolor=ACCENT, edgecolor='none', zorder=3))
        y = 0.818
        for b in bullets:
            wrapped = wrap_cn(b, max_chars=23)
            ax.text(0.052, y, f'●  {wrapped}', color=INK, fontproperties=get_fp(17.5, bold=False),
                    va='top', ha='left', linespacing=1.32, zorder=4)
            y -= 0.054 * (wrapped.count('\n') + 1)
        draw_code_card(ax, code, (0.03, content_y0, 0.44, 0.494))
        draw_image_card(fig, ax, image, (0.495, content_y0, 0.475, content_h), caption=caption)

    elif has_img:
        left_card = FancyBboxPatch(
            (0.03, content_y0), 0.365, content_h,
            boxstyle='round,pad=0.006,rounding_size=0.014',
            facecolor=CARD_BG, edgecolor=CARD_EDGE, linewidth=1.6, zorder=2
        )
        ax.add_patch(left_card)
        ax.add_patch(Rectangle((0.03, content_y0), 0.008, content_h, facecolor=PRIMARY, edgecolor='none', zorder=3))
        if badge:
            badge_box = FancyBboxPatch(
                (0.054, 0.772), 0.24, 0.046,
                boxstyle='round,pad=0.004,rounding_size=0.01',
                facecolor='#FEF3E2', edgecolor=ACCENT, linewidth=1.2, zorder=3
            )
            ax.add_patch(badge_box)
            ax.text(0.174, 0.795, badge, color='#B45309', fontproperties=get_fp(14.5, bold=True),
                    ha='center', va='center', zorder=4)
            y = 0.735
        else:
            y = 0.805
        for idx, b in enumerate(bullets, 1):
            wrapped = wrap_cn(b, max_chars=18)
            ax.text(0.054, y, f'0{idx}', color=ACCENT, fontproperties=get_fp(18.5, bold=True),
                    va='top', ha='left', zorder=4)
            ax.text(0.094, y, wrapped, color=INK, fontproperties=get_fp(18.5, bold=False),
                    va='top', ha='left', linespacing=1.38, zorder=4)
            y -= 0.064 * (wrapped.count('\n') + 1) + 0.040
        draw_image_card(fig, ax, image, (0.418, content_y0, 0.552, content_h), caption=caption)

    elif has_code:
        top_card = FancyBboxPatch(
            (0.035, 0.610), 0.93, 0.235,
            boxstyle='round,pad=0.006,rounding_size=0.014',
            facecolor=CARD_BG, edgecolor=CARD_EDGE, linewidth=1.6, zorder=2
        )
        ax.add_patch(top_card)
        ax.add_patch(Rectangle((0.035, 0.610), 0.008, 0.235, facecolor=ACCENT, edgecolor='none', zorder=3))
        y = 0.812
        for b in bullets:
            ax.text(0.062, y, f'●  {b}', color=INK, fontproperties=get_fp(20, bold=False),
                    va='top', ha='left', zorder=4)
            y -= 0.072
        draw_code_card(ax, code, (0.035, content_y0, 0.93, 0.464))

    else:
        n = max(1, len(bullets))
        top_y = 0.835
        bot_y = content_y0 + 0.015
        gap = 0.025
        card_h = min(0.20, (top_y - bot_y - gap * (n - 1)) / n)
        start_y = top_y - card_h
        for idx, b in enumerate(bullets):
            cy = start_y - idx * (card_h + gap)
            c = FancyBboxPatch(
                (0.045, cy), 0.91, card_h,
                boxstyle='round,pad=0.006,rounding_size=0.014',
                facecolor=CARD_BG, edgecolor=CARD_EDGE, linewidth=1.6, zorder=2
            )
            ax.add_patch(c)
            ax.add_patch(Rectangle((0.045, cy), 0.010, card_h,
                                   facecolor=PRIMARY if idx % 2 == 0 else ACCENT,
                                   edgecolor='none', zorder=3))
            ax.text(0.082, cy + card_h / 2.0, f'0{idx + 1}',
                    color=ACCENT if idx % 2 == 0 else PRIMARY,
                    fontproperties=get_fp(26, bold=True), va='center', ha='left', zorder=4)
            ax.text(0.145, cy + card_h / 2.0, b, color=INK,
                    fontproperties=get_fp(21.5, bold=False), va='center', ha='left', zorder=4)

    fig.savefig(png, facecolor=BG, dpi=100)
    plt.close(fig)


def ensure_ffmpeg_path():
    path_env = os.environ.get('PATH', '')
    for extra in ['/opt/homebrew/bin', '/usr/local/bin']:
        if extra not in path_env and os.path.isdir(extra):
            os.environ['PATH'] = extra + ':' + os.environ.get('PATH', '')


def render_pngs_for_video(slides, tmp):
    """主线程安全绘制单部视频的全部 PNG 幻灯片。"""
    pngs = []
    total = len(slides)
    for i, sl in enumerate(slides, 1):
        png = os.path.join(tmp, f'c{i:02d}.png')
        draw_slide(
            title=sl['title'],
            bullets=sl['bullets'],
            png=png,
            narration=sl['narration'],
            code=sl.get('code'),
            image=sl.get('image'),
            caption=sl.get('caption'),
            page_idx=i,
            total_pages=total,
            badge=sl.get('badge'),
        )
        pngs.append(png)
    return pngs


def synthesize_audio_m4a(text, out_m4a, tmp, idx):
    """生成 48kHz AAC 中文配音，优先使用神经语音 edge_tts（ThreadedResolver 适配 macOS DNS），回退 macOS say，并强制校验非静音有效时长。"""
    raw_audio = None
    # 方案 1：神经中文女声 edge_tts（广播级音质，使用 ThreadedResolver 避开 aiodns 沙箱限制）
    try:
        import asyncio
        import ssl
        import aiohttp
        import certifi
        import edge_tts

        mp3_path = os.path.join(tmp, f'c{idx:02d}.mp3')

        async def _gen():
            ssl_ctx = ssl.create_default_context(cafile=certifi.where())
            connector = aiohttp.TCPConnector(resolver=aiohttp.ThreadedResolver(), ssl=ssl_ctx)
            try:
                comm = edge_tts.Communicate(
                    text, voice='zh-CN-XiaoxiaoNeural', rate='+5%', connector=connector
                )
                await comm.save(mp3_path)
            finally:
                await connector.close()

        for _retry in range(3):
            try:
                asyncio.run(_gen())
                if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 4096:
                    raw_audio = mp3_path
                    break
            except Exception:
                continue
    except Exception:
        raw_audio = None

    # 方案 2：回退 macOS 原生 say（校验 AIFF 文件必须 > 16KB，拦截沙箱空头）
    if raw_audio is None:
        aiff_path = os.path.join(tmp, f'c{idx:02d}.aiff')
        subprocess.run(['/usr/bin/say', '-v', 'Tingting', '-r', '185', '-o', aiff_path, text],
                       check=True, timeout=180)
        if os.path.exists(aiff_path) and os.path.getsize(aiff_path) > 16384:
            raw_audio = aiff_path

    if raw_audio is None:
        raise RuntimeError('语音合成失败：edge_tts 与 macOS say 均未产出有效音频数据')

    subprocess.run([
        'ffmpeg', '-y', '-v', 'error', '-i', raw_audio,
        '-ar', '48000', '-ac', '1', '-c:a', 'aac', '-b:a', '128k', out_m4a
    ], check=True, timeout=180)

    # 严格校验音轨存在且时长 >= 1.5s，杜绝无声视频覆盖目标文件
    probe = subprocess.run([
        'ffprobe', '-v', 'quiet', '-select_streams', 'a:0',
        '-show_entries', 'stream=codec_name,sample_rate,duration',
        '-of', 'csv=p=0', out_m4a
    ], capture_output=True, text=True).stdout.strip()
    if not probe or 'aac' not in probe or '48000' not in probe:
        raise RuntimeError(f'音轨校验失败（{out_m4a}）：ffprobe={probe!r}')
    dur_str = subprocess.run([
        'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
        '-of', 'csv=p=0', out_m4a
    ], capture_output=True, text=True).stdout.strip()
    dur = float(dur_str) if dur_str and dur_str != 'N/A' else 0.0
    if dur < 1.5:
        raise RuntimeError(f'音轨时长异常（{dur:.2f}s < 1.5s）：{out_m4a}')
    return dur


def encode_video_from_pngs(slides, pngs, out_path, tmp):
    """子线程调用 TTS + ffmpeg 合成 1080p/30fps/AAC 48kHz MP4 并进行最终双轨校验。"""
    ensure_ffmpeg_path()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    try:
        parts = []
        for i, (sl, png) in enumerate(zip(slides, pngs), 1):
            m4a = os.path.join(tmp, f'c{i:02d}.m4a')
            audio_dur = synthesize_audio_m4a(sl['narration'], m4a, tmp, i)
            dur = max(6.0, min(audio_dur + 0.8, 90.0))
            seg = os.path.join(tmp, f's{i:02d}.mp4')
            subprocess.run([
                'ffmpeg', '-y', '-v', 'error',
                '-loop', '1', '-framerate', '30', '-i', png,
                '-i', m4a,
                '-t', f'{dur:.2f}',
                '-vf', 'scale=1920:1080:flags=lanczos,format=yuv420p',
                '-c:v', 'libx264', '-preset', 'fast', '-crf', '22', '-r', '30',
                '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-ar', '48000', '-b:a', '128k',
                '-af', 'apad',
                '-shortest',
                '-movflags', '+faststart',
                seg
            ], check=True, timeout=300)
            parts.append(seg)

        lst = os.path.join(tmp, 'list.txt')
        with open(lst, 'w', encoding='utf-8') as fh:
            for seg in parts:
                fh.write(f"file '{seg}'\n")
        tmp_out = os.path.join(tmp, 'final.mp4')
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error',
            '-f', 'concat', '-safe', '0', '-i', lst,
            '-c', 'copy', '-movflags', '+faststart', tmp_out
        ], check=True, timeout=600)

        # 原子替换前验证最终 MP4 同时含 1920x1080 视频轨与 48000Hz AAC 音轨
        vcheck = subprocess.run([
            'ffprobe', '-v', 'quiet', '-show_entries', 'stream=codec_type,codec_name,width,height,sample_rate',
            '-of', 'csv=p=0', tmp_out
        ], capture_output=True, text=True).stdout.strip()
        if 'video' not in vcheck or 'audio' not in vcheck or '48000' not in vcheck:
            raise RuntimeError(f'成品双轨校验失败：{vcheck!r}')

        shutil.move(tmp_out, out_path)
        size_mb = os.path.getsize(out_path) / 1048576.0
        total_dur = float(subprocess.run(
            ['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', out_path],
            capture_output=True, text=True
        ).stdout.strip() or 0.0)
        return f'OK  {os.path.relpath(out_path, ROOT)}  ({size_mb:.2f} MB, {total_dur:.1f}s)'
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_all_28_videos():
    """返回上下册全部 28 个 v4 出版级微课视频脚本（上册 15 + 下册 13）。"""
    V1 = os.path.join(ROOT, '上册', '04-微课视频')
    V2 = os.path.join(ROOT, '下册', '04-微课视频')

    return [
        # ==================== 上册 15 个微课视频 ====================
        (
            os.path.join(V1, '部门剧场_雅迪永川基地.mp4'),
            'u_theater',
            [
                {
                    'title': '部门剧场：走进重庆雅迪永川智能制造基地',
                    'badge': '上册 导学剧场 · 校企共编',
                    'bullets': [
                        '真实载体：重庆雅迪科技有限公司精密制造事业部产线场景',
                        '角色代入：实习生小郑在王主任与李姐带领下攻克 13 项工单',
                        '学习路径：52 课时从设备建档一路升级到 yd_datacore 数据底座',
                    ],
                    'image': fig_path('上册', 'fig_u_00_1_roadmap.png'),
                    'caption': '图 0-1  上册 13 个项目能力进阶与 52 课时学习路线图',
                    'narration': '欢迎来到重庆雅迪科技有限公司永川智能制造基地。本学期你将化身实习工程师小郑，跟着班组长和设备科工程师，用十三周、五十二个课时，把一条真实两轮车总装线的设备台账、温控告警、报文解析一路做成完整的数据底座。',
                },
                {
                    'title': '课堂怎么学：六步法活页工作手册与四档评价',
                    'badge': '活页式 · 人人有产出',
                    'bullets': [
                        '六步闭环：信息→计划→决策→实施→检查→评价，随堂留痕',
                        '四档进阶：D 学徒保底、C 操作员独立、B 组长帮带、A 师傅拓展',
                        '纸数融合：扫码看微课、拉 Git 源码、跑通 pytest 自动化验收',
                    ],
                    'image': fig_path('上册', 'fig_u_00_2_workflow.png'),
                    'caption': '图 0-2  活页式工作手册“六步法”课堂实施闭环流程图',
                    'narration': '我们的课堂不背空洞语法，而是采用德国行动导向六步法工作页和 D、C、B、A 四档分层工单。每节课拿着活页教材照着做，下课前跑通工程化测试并提交代码，人人都有拿得出手的工业级产出。准备好了吗，开启第一周工单！',
                },
            ],
        ),
        (
            os.path.join(V1, 'W01_知识卡片_设备参数初始化系统.mp4'),
            'u_w01_card',
            [
                {
                    'title': 'W01 知识卡片：设备参数初始化系统',
                    'badge': '上册 第1周 · 变量与类型',
                    'bullets': [
                        '本讲主线：变量命名、四大基本数据类型与单位换算',
                        '工业场景：重庆雅迪永川基地焊装车间泵站开机台账卡',
                        '核心原则：先例后理，按工单 D/C/B/A 分层演练',
                    ],
                    'image': fig_path('上册', 'fig_u_01_1_variables.png'),
                    'caption': '图 1-1  设备参数变量与四大基本数据类型内存映射',
                    'narration': '同学们好。本周知识卡片学习设备参数初始化系统，主线是变量命名、数据类型与格式化输出。在重庆雅迪科技有限公司永川基地焊装车间，每台设备开机前都要先把编号、温度和运行状态装进变量里。',
                },
                {
                    'title': 'W01 核心代码：f-string 工业台账卡格式化输出',
                    'bullets': [
                        '按 PEP 8 下划线命名法定义变量，清晰可读',
                        '使用 :.1f 精确控制温度小数位数，对齐产线看板规范',
                    ],
                    'code': (
                        '# 重庆雅迪永川基地 · 焊装泵站参数初始化\n'
                        'dev_code = "WELD-03"      # 设备编号（字符串 str）\n'
                        'temp_c = 56.56            # 冷却水温（浮点 float）\n'
                        'is_online = True          # 在线状态（布尔 bool）\n'
                        'temp_f = temp_c * 9 / 5 + 32\n'
                        'print(f"[{dev_code}] 水温：{temp_c:.1f}℃ / {temp_f:.1f}℉")'
                    ),
                    'image': fig_path('上册', 'fig_u_01_2_fstring.png'),
                    'caption': '图 1-2  f-string 格式化模板与《设备参数台账卡》输出对照',
                    'narration': '请看左侧核心代码。我们用字符串保存设备编号，浮点数保存冷却水温，布尔值保存运行状态，再用 f-string 保留一位小数输出台账卡。注意中英文引号区别，报错请优先查阅附录A速查手册。',
                },
                {
                    'title': 'W01 小结：规范命名是工程师的第一张名片',
                    'badge': '课后工单自检',
                    'bullets': [
                        '变量名见名知意：dev_code、temp_c、is_online 一目了然',
                        '类型不可混用：input() 读入恒为 str，算术前必须 float() 转换',
                        '下讲预告：W02 工业实时告警系统与多级阈值判别',
                    ],
                    'image': fig_path('上册', 'fig_u_01_1_variables.png'),
                    'caption': '图 1-1  变量与类型核对清单',
                    'narration': '小结一下。变量名要见名知意，字符串不要直接和数字相加，看板输出统一用 f-string。下一讲我们进入工业实时告警系统，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W02_知识卡片_工业实时告警系统.mp4'),
            'u_w02_card',
            [
                {
                    'title': 'W02 知识卡片：工业实时告警系统',
                    'badge': '上册 第2周 · 条件判断与边界值',
                    'bullets': [
                        '本讲主线：if / elif / else 多级条件分支与阈值排档',
                        '产线痛点：焊机冷却水超温必须唯一命中最高优先级告警',
                        '黄金铁律：多级阈值必须从严到宽判断，严禁出现死分支',
                    ],
                    'image': fig_path('上册', 'fig_u_02_1_alarm_tree.png'),
                    'caption': '图 2-1  焊机冷却水与主轴温控三级告警决策树',
                    'narration': '同学们好。本周知识卡片讲工业实时告警系统，主线是条件判断与多级边界值。在重庆雅迪科技有限公司永川基地焊接工位，当设备温度飙升时，程序必须先拦截最高危的紧急停机阈值，绝不能把低阈值写在前面造成死分支。',
                },
                {
                    'title': 'W02 核心代码：从严到宽排档，杜绝死分支 Bug',
                    'bullets': [
                        '先判 temp >= 95.0℃ 触发「紧急停机」，再判 >= 80.0℃ 触发「预警」',
                        '若先写 >= 80.0，96.2℃ 会被提前截走导致停机分支永不执行',
                    ],
                    'code': (
                        '# 重庆雅迪永川基地 · 焊接工位三级告警（正确写法）\n'
                        'temp = 96.2\n'
                        'if temp >= 95.0:          # 第1优先级：紧急停机红线\n'
                        '    print("【紧急停机】温度超95℃，立即切断电源！")\n'
                        'elif temp >= 80.0:        # 第2优先级：高温预警黄线\n'
                        '    print("【高温预警】温度达80℃，通知班组巡检")\n'
                        'else:\n'
                        '    print("【运行正常】设备温度处于安全区间")'
                    ),
                    'image': fig_path('上册', 'fig_u_02_1_alarm_tree.png'),
                    'caption': '图 2-1  多级分支从严到宽执行路径示意',
                    'narration': '请重点核对左侧代码。第一行条件必须先判断温度大于等于九十五度，触发紧急停机；再用 elif 判断大于等于八十度，触发高温预警；最后用 else 表示运行正常。高优先级阈值永远排在最前面。',
                },
                {
                    'title': 'W02 小结：写完分支必做边界三测',
                    'badge': '告警工程铁律',
                    'bullets': [
                        '边界三测：针对 80.0℃ 和 95.0℃ 分别测试 -0.1 / 0 / +0.1',
                        '档位互斥：用 elif 保证一条温度数据只输出唯一告警级别',
                        '下讲预告：W03 自动巡检与函数封装',
                    ],
                    'image': fig_path('上册', 'fig_u_02_1_alarm_tree.png'),
                    'caption': '图 2-1  工艺边界值验收标准',
                    'narration': '小结一下。写多级告警牢记三条：从高到低排档、用 elif 保证档位唯一、上线前对每条阈值做边界三测。下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W02_重难点_边界值与多级告警.mp4'),
            'u_w02_key',
            [
                {
                    'title': 'W02 重难点：边界值三测法（雅迪焊接工位）',
                    'badge': '重难点精讲 · 边界验收',
                    'bullets': [
                        '高温预警线 80.0℃：79.9 / 80.0 / 80.1 三点逐一验证',
                        '紧急停机线 95.0℃：94.9 / 95.0 / 95.1 三点逐一验证',
                        '临界点归属谁？严格按工艺文件执行：到线即报（>=）',
                    ],
                    'image': fig_path('上册', 'fig_u_02_1_alarm_tree.png'),
                    'caption': '图 2-1  80.0℃ 与 95.0℃ 双红线边界划分',
                    'narration': '在重庆雅迪科技有限公司永川基地焊接工位，高温预警线是八十度，紧急停机线是九十五度。针对每条红线，必须用下边界、临界点、上边界三点测试法验证，工艺文件明确规定到线即报，因此必须使用大于等于号。',
                },
                {
                    'title': 'W02 重难点：为什么 elif 必须从高到低排档？',
                    'bullets': [
                        '多个独立 if 会同时命中 80℃ 与 95℃，导致重复矛盾告警',
                        '反序 elif（先写 >=80）会使 >=95 成为永远执行不到的死分支',
                    ],
                    'code': (
                        '# 边界三测与多级排档验收脚本\n'
                        'def check_alarm(temp: float) -> str:\n'
                        '    if temp >= 95.0:      # 先拦高危停机线\n'
                        '        return "CRITICAL_STOP"\n'
                        '    elif temp >= 80.0:    # 再拦高温预警线\n'
                        '        return "HIGH_WARN"\n'
                        '    return "NORMAL"\n'
                        'for t in [79.9, 80.0, 94.9, 95.0]:\n'
                        '    print(f"{t:>4.1f}℃ -> {check_alarm(t)}")'
                    ),
                    'image': fig_path('上册', 'fig_u_02_1_alarm_tree.png'),
                    'caption': '图 2-1  elif 命中即停与防死分支对照',
                    'narration': '看左侧验证函数。用 elif 命中即停，从九十五度到八十度依次降档，既避免多个独立 if 连环误报，也彻底杜绝死分支缺陷。把四个边界值跑一遍，结果完全符合工艺要求。下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W03_知识卡片_自动巡检与函数封装.mp4'),
            'u_w03_card',
            [
                {
                    'title': 'W03 知识卡片：自动巡检与函数封装',
                    'badge': '上册 第3周 · 循环与函数',
                    'bullets': [
                        '产线痛点：老周每天手动巡检 60 台设备耗费 40 分钟',
                        '循环选型：定次遍历设备清单用 for，持续监控等条件用 while',
                        '控制语句：遇到坏帧用 continue 跳过，遇停机指令用 break 退出',
                    ],
                    'image': fig_path('上册', 'fig_u_03_1_loop_func.png'),
                    'caption': '图 3-1  产线自动巡检循环控制与函数封装调用流程图',
                    'narration': '同学们好。本周我们把重复巡检交给程序：用 for 循环遍历工位设备列表，遇到传感器空帧用 continue 跳过本轮，收到紧急停机信号用 break 立即退出，再把单点告警逻辑封装成独立函数反复复用。',
                },
                {
                    'title': 'W03 核心代码：固定随机种子 + 函数 return 交货',
                    'bullets': [
                        '仿真采样必设 random.seed(42)，确保每次调试结果可复现',
                        'return 是交货、print 是喊话，函数务必用 return 返回结果',
                    ],
                    'code': (
                        '# 重庆雅迪总装线 · 自动巡检与函数封装\n'
                        'import random\n'
                        'def classify(t: float) -> str:\n'
                        '    return "停机" if t >= 95 else ("预警" if t >= 80 else "正常")\n'
                        'random.seed(42)\n'
                        'for dev in ["WELD-01", "WELD-03", "OVEN-02"]:\n'
                        '    val = round(random.uniform(72.0, 98.0), 1)\n'
                        '    print(f"{dev}: {val}℃ -> {classify(val)}")'
                    ),
                    'image': fig_path('上册', 'fig_u_03_1_loop_func.png'),
                    'caption': '图 3-1  循环采集与函数返回值协同数据流',
                    'narration': '看左侧代码。我们把告警判定抽成 classify 函数并用 return 返回等级标签，同时在仿真前固定随机种子 42，这样你和同桌跑出的巡检报表逐行一致。记住写 while 循环前先想清楚退出条件，防止死循环。',
                },
                {
                    'title': 'W03 小结：把重复劳动交给机器，把创造力留给人',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：range(1, 10) 左闭右开不含 10，循环次数先核对',
                        '避坑 2：函数忘写 return 会返回 None，求均值前防除零',
                        '下讲预告：W04 工业设备类设计（面向对象建模）',
                    ],
                    'image': fig_path('上册', 'fig_u_03_1_loop_func.png'),
                    'caption': '图 3-1  自动巡检工单验收要点',
                    'narration': '小结一下。检查 range 边界、确保函数有明确的 return 返回值、循环里做好空帧跳过保护。把重复劳动交给机器，下一讲进入面向对象设备建模，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W04_知识卡片_工业设备类设计.mp4'),
            'u_w04_card',
            [
                {
                    'title': 'W04 知识卡片：工业设备类设计',
                    'badge': '上册 第4周 · 类与对象',
                    'bullets': [
                        '核心比喻：类（class）是设备图纸，实例（object）是按图造出的真机',
                        '构造方法：__init__ 完成出厂初始化，self 代表当前设备对象本身',
                        '状态封装：把“停机才能启动”的规则锁进方法里，杜绝非法操作',
                    ],
                    'image': fig_path('上册', 'fig_u_04_1_class_uml.png'),
                    'caption': '图 4-1  工业设备类 Device 属性与方法 UML 类图',
                    'narration': '同学们好。本周我们用面向对象思想给总装检测台建数字档案。类就像机械图纸，实例化出的每个对象各有独立内存：属性描述设备是什么，方法描述设备能做什么，把数据和行为装进同一个类里。',
                },
                {
                    'title': 'W04 核心代码：Device 状态机与 __str__ 自我介绍',
                    'bullets': [
                        '实例属性全部写在 __init__ 中，避免多台设备数据串台',
                        '实现 __str__ 让 print(device) 输出清晰台账，告别内存地址',
                    ],
                    'code': (
                        '# 重庆雅迪总装检测台 · Device 类封装\n'
                        'class Device:\n'
                        '    def __init__(self, code: str, temp_c: float = 25.0):\n'
                        '        self.code, self.temp_c, self.status = code, temp_c, "STOP"\n'
                        '    def start(self) -> str:\n'
                        '        if self.status == "RUN": return f"[{self.code}] 拒重复启动"\n'
                        '        self.status = "RUN"; return f"[{self.code}] 启动成功"\n'
                        '    def __str__(self) -> str:\n'
                        '        return f"<{self.code} | {self.status} | {self.temp_c:.1f}℃>"'
                    ),
                    'image': fig_path('上册', 'fig_u_04_1_class_uml.png'),
                    'caption': '图 4-1  Device 类封装属性与状态迁移方法',
                    'narration': '看左侧代码。start 方法先检查当前是否已经在运行，若在运行就拒绝重复启动，这就是封装状态校验的价值。同时写好 __str__ 方法，打印对象就能直接看到编号、状态和温度。',
                },
                {
                    'title': 'W04 小结：抽象是工程师的母语',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：类内每个实例方法第一个参数必须写 self',
                        '避坑 2：严禁把可变列表/字典写成类属性，防止全厂设备共享串台',
                        '下讲预告：W05 设备的家族谱系（继承与多态）',
                    ],
                    'image': fig_path('上册', 'fig_u_04_1_class_uml.png'),
                    'caption': '图 4-1  对象建模与状态机自检清单',
                    'narration': '小结一下。别漏写 self，别把实例属性错放到类体里，调用方法别忘加括号。从图纸到对象，下一讲我们学习设备家族的继承与多态，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W05_知识卡片_设备的家族谱系.mp4'),
            'u_w05_card',
            [
                {
                    'title': 'W05 知识卡片：设备的家族谱系（继承与多态）',
                    'badge': '上册 第5周 · 继承与多态',
                    'bullets': [
                        '继承原则：满足“是一种（is-a）”才继承，共性放父类、差异放子类',
                        '复用初始化：子类 __init__ 首行调用 super().__init__() 承接父类属性',
                        '多态威力：统一调用 dev.start()，PLC 与变频器各自按工艺启动',
                    ],
                    'image': fig_path('上册', 'fig_u_05_1_inheritance.png'),
                    'caption': '图 5-1  设备家族继承体系与多态分派结构图',
                    'narration': '同学们好。车间里有普通检测台、PLC 控制器和变频器，它们都是设备但各有脾气。本周通过继承建立设备家族谱系：父类管共性，子类用 super 继承并覆写 start 方法，让一条巡检循环就能驱动全厂设备。',
                },
                {
                    'title': 'W05 核心代码：super() 协作与统一接口多态调度',
                    'bullets': [
                        '新增设备子类时无需修改调度循环，贯彻“开闭原则”',
                        '每个类与方法补齐简洁 docstring，方便团队协作查阅',
                    ],
                    'code': (
                        '# 重庆雅迪车间 · 设备继承与多态调度\n'
                        'class Device:\n'
                        '    def __init__(self, code: str): self.code = code\n'
                        '    def start(self) -> str: return f"[{self.code}] 通用启动"\n'
                        'class PLCDevice(Device):\n'
                        '    def __init__(self, code: str, scan_ms: int = 20):\n'
                        '        super().__init__(code); self.scan_ms = scan_ms\n'
                        '    def start(self) -> str:\n'
                        '        return f"[{self.code}] PLC 扫描周期 {self.scan_ms}ms"'
                    ),
                    'image': fig_path('上册', 'fig_u_05_1_inheritance.png'),
                    'caption': '图 5-1  基类与子类覆写及多态调用链',
                    'narration': '看左侧代码。PLCDevice 在构造方法里先调用 super().__init__ 拿到设备编号，再扩展扫描周期属性，并覆写 start 方法。当调度循环遍历不同子类对象调用 start 时，会自动分派到各自的实现。',
                },
                {
                    'title': 'W05 小结：尊重标准与传承，善用多态扩展',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：子类重写 __init__ 忘调 super() 会导致父类属性丢失',
                        '避坑 2：车间包含设备是组合（has-a），不要滥用继承',
                        '下讲预告：W06 健壮的数据采集程序（异常处理与日志）',
                    ],
                    'image': fig_path('上册', 'fig_u_05_1_inheritance.png'),
                    'caption': '图 5-1  继承与多态自检清单',
                    'narration': '小结一下。牢记 is-a 原则、不漏 super 调用、写齐单行 docstring。下一讲我们给采集程序穿上异常处理盔甲，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W06_知识卡片_健壮的数据采集程序.mp4'),
            'u_w06_card',
            [
                {
                    'title': 'W06 知识卡片：健壮的数据采集程序',
                    'badge': '上册 第6周 · 异常与日志',
                    'bullets': [
                        '现场挑战：梅雨季传感器偶发乱码、掉线，程序绝不能一报错就崩溃',
                        '四块结构：try 试做 / except 对症捕获 / else 正常走 / finally 必收尾',
                        '工程铁律：严禁裸写 except: pass 吞错，所有异常必须 logging 留痕',
                    ],
                    'image': fig_path('上册', 'fig_u_06_1_exception.png'),
                    'caption': '图 6-1  健壮采集程序 try-except-finally 异常捕获与日志留痕流程图',
                    'narration': '同学们好。工业现场网络抖动和传感器乱码是常态，优秀的采集程序不是从不出错，而是遇到坏数据能精准拦截、写好日志留痕并继续采下一条，绝不拖垮整条产线。',
                },
                {
                    'title': 'W06 核心代码：精准捕获异常 + logging 分级广播',
                    'bullets': [
                        '分别捕获 KeyError 与 ValueError，坏行返回 None 并写 WARNING 日志',
                        '用 logging.basicConfig 配置时间戳与级别，替代裸 print 排错',
                    ],
                    'code': (
                        '# 重庆雅迪总装线 · 容错采集与日志留痕\n'
                        'import logging\n'
                        'logging.basicConfig(level=logging.INFO,\n'
                        '                    format="%(asctime)s [%(levelname)s] %(message)s")\n'
                        'def parse_temp(rec: dict):\n'
                        '    try:\n'
                        '        return float(rec["temp"])\n'
                        '    except (KeyError, ValueError) as e:\n'
                        '        logging.warning("跳过坏行 %s: %s", rec, e)\n'
                        '        return None'
                    ),
                    'image': fig_path('上册', 'fig_u_06_1_exception.png'),
                    'caption': '图 6-1  精准异常分诊与资源释放闭环',
                    'narration': '看左侧代码。parse_temp 只包裹可能出错的转换语句，精准捕获键缺失和数值错误两类异常，记一条带时间戳的警告日志后安全返回 None。串口和文件句柄务必在 with 或 finally 中释放干净。',
                },
                {
                    'title': 'W06 小结：直面错误，让每一次异常都被看见',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：裸 except 连 Ctrl+C 都会吞掉，必须写明具体异常类型',
                        '避坑 2：logging 默认级别是 WARNING，想看 INFO 必须先配置 basicConfig',
                        '下讲预告：W07 产线数据容器与工业文本报文解析',
                    ],
                    'image': fig_path('上册', 'fig_u_06_1_exception.png'),
                    'caption': '图 6-1  异常处理与日志自检清单',
                    'narration': '小结一下。精准捕获、禁止吞错、日志分级、资源必关。把坏数据挡在门外并留下可追溯病历，下一讲进入报文解析，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W07_知识卡片_报文解析.mp4'),
            'u_w07_card',
            [
                {
                    'title': 'W07 知识卡片：产线数据容器与报文解析',
                    'badge': '上册 第7周 · 容器与正则',
                    'bullets': [
                        '容器选型：有序清单用 list，按键秒查用 dict，去重用 set，只读用 tuple',
                        '工业报文：将串口 ASCII 键值对报文统一拆解为标准字典 Schema',
                        '正则利器：r 前缀防转义，re.findall 批量抠出键值对与浮点读数',
                    ],
                    'image': fig_path('上册', 'fig_u_07_1_containers.png'),
                    'caption': '图 7-1  工业文本键值对报文拆解与列表/字典容器映射示意图',
                    'narration': '同学们好。总装检测台通过串口网关发来的文本报文格式各异，本周我们用字符串切分、正则表达式以及列表、字典和集合四种容器，把杂乱报文统一洗成下游系统直接能读的标准字典结构。',
                },
                {
                    'title': 'W07 核心代码：正则提取键值对 + 字典容错取值',
                    'bullets': [
                        '先判冒号防解包崩坏，再用正则兼容逗号与分号混合分隔符',
                        '字典读取可选字段一律用 d.get("temp", 0.0) 避免 KeyError',
                    ],
                    'code': (
                        '# 重庆雅迪检测台 · 串口 ASCII 键值对报文解析\n'
                        'import re\n'
                        'def parse_packet(line: str):\n'
                        '    if ":" not in line: return None\n'
                        '    dev, body = line.split(":", 1)\n'
                        '    kvs = dict(re.findall(r"([A-Z]+)=([0-9.A-Z]+)", body))\n'
                        '    if "TEMP" not in kvs: return None\n'
                        '    return {"device_id": dev, "temp": float(kvs["TEMP"])}'
                    ),
                    'image': fig_path('上册', 'fig_u_07_1_containers.png'),
                    'caption': '图 7-1  ASCII 报文切分与 Schema 统一映射',
                    'narration': '看左侧报文解析函数。先判断冒号存在与否拦截残缺帧，再用带 r 前缀的正则表达式一次提取所有键值对，并把温度转成浮点数。注意工程术语区分：这是串口文本键值对报文，不是底层十六进制 CAN 帧。',
                },
                {
                    'title': 'W07 小结：给数据一个整齐的家，秩序产生效率',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：正则切勿贪婪匹配 .*，提取小数请用 [\\d.]+ 限定',
                        '避坑 2：提取出的数字仍是 str，比较大小前必须 float() 转换',
                        '下讲预告：W08 让数据活过下一次关机（CSV/JSON 文件读写）',
                    ],
                    'image': fig_path('上册', 'fig_u_07_1_containers.png'),
                    'caption': '图 7-1  容器选型与报文解析验收要点',
                    'narration': '小结一下。按顺序选列表、按编号选字典、写正则加 r 前缀、取键值优先用 get。下一讲我们把内存数据持久化到磁盘，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W08_知识卡片_数据落盘.mp4'),
            'u_w08_card',
            [
                {
                    'title': 'W08 知识卡片：让数据活过下一次关机',
                    'badge': '上册 第8周 · 文件与 CSV/JSON',
                    'bullets': [
                        '双格式留存：人看 Excel 选 CSV，机器传层级结构选 JSON',
                        '安全读写：一律用 with open 自动关句柄，Path 拼接跨平台路径',
                        '三维验证：落盘前核对键存在、类型对、数值在合理物理范围内',
                    ],
                    'image': fig_path('上册', 'fig_u_08_1_file_lifecycle.png'),
                    'caption': '图 8-1  产线检测数据 CSV/JSON 双格式文件读写生命周期图',
                    'narration': '同学们好。质量科要求检测记录必须留存三年备查，程序关了数据不能丢。本周我们学习用 with open 与 pathlib 安全读写 CSV 和 JSON 双格式文件，并彻底解决中文乱码与空行两大经典坑。',
                },
                {
                    'title': 'W08 核心代码：UTF-8-BOM 防乱码 + ensure_ascii=False',
                    'bullets': [
                        '写 CSV 传 encoding="utf-8-sig" 且 newline=""，Excel 打开无乱码无空行',
                        '写 JSON 传 ensure_ascii=False 与 indent=2，中文清晰可读',
                    ],
                    'code': (
                        '# 重庆雅迪总装线 · CSV 与 JSON 双格式落盘\n'
                        'import csv, json\n'
                        'from pathlib import Path\n'
                        'rows = [{"id": "WELD-03", "workshop": "焊装", "temp": 81.2}]\n'
                        'with Path("out.csv").open("w", encoding="utf-8-sig", newline="") as f:\n'
                        '    w = csv.DictWriter(f, fieldnames=["id", "workshop", "temp"])\n'
                        '    w.writeheader(); w.writerows(rows)\n'
                        'Path("out.json").write_text(\n'
                        '    json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")'
                    ),
                    'image': fig_path('上册', 'fig_u_08_1_file_lifecycle.png'),
                    'caption': '图 8-1  双格式落盘与回读一致性校验链路',
                    'narration': '看左侧双格式落盘代码。写 CSV 时加上 utf-8-sig 和 newline 等于空字符串，Excel 双击打开既不乱码也不多空行；写 JSON 时关闭 ensure_ascii，中文原样保存，落盘后回读断言条数一致才算验收通过。',
                },
                {
                    'title': 'W08 小结：数据有价，安全与脱敏有责',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：遇 FileNotFoundError 先打印 Path.cwd() 核对工作目录',
                        '避坑 2：读 CSV 优先用 DictReader 按列名取值，列序变了代码不崩',
                        '下讲预告：W09 读懂成千上万条售后故障描述（文本挖掘）',
                    ],
                    'image': fig_path('上册', 'fig_u_08_1_file_lifecycle.png'),
                    'caption': '图 8-1  文件读写与数据留存验收清单',
                    'narration': '小结一下。with 上下文防泄漏、双格式互备防乱码、导出前牢记脱敏与合规。下一讲我们进入售后故障文本挖掘，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W09_知识卡片_故障文本挖掘.mp4'),
            'u_w09_card',
            [
                {
                    'title': 'W09 知识卡片：读懂成千上万条故障描述',
                    'badge': '上册 第9周 · 中文分词与词云',
                    'bullets': [
                        '业务痛点：售后积累上千条手写维修工单，人工归类耗时费力',
                        '分析四步：正则去噪 → jieba 精确分词 → 停用词过滤 → Counter 排行',
                        '视觉呈现：配中文字体生成故障词云，让老师傅的经验一目了然',
                    ],
                    'image': fig_path('上册', 'fig_u_09_1_regex_pipe.png'),
                    'caption': '图 9-1  售后故障文本正则清洗、jieba 分词与词云生成流水线',
                    'narration': '同学们好。售后部门攒了上千条手写维修记录，本周我们用 Python 文本挖掘流水线让机器读懂中文故障描述：先用正则清洗编号和标点，再用 jieba 精确分词，过滤虚词后统计 Top 高频故障词并画出词云。',
                },
                {
                    'title': 'W09 核心代码：jieba 分词 + 停用词过滤 + Counter 榜单',
                    'bullets': [
                        '离线机房使用 pip install *.whl 安装 jieba 与 wordcloud',
                        '停用词表过滤“设备、出现”等虚词，让“过热、松动”真正浮现',
                    ],
                    'code': (
                        '# 重庆雅迪售后工单 · 高频故障词统计\n'
                        'import jieba\n'
                        'from collections import Counter\n'
                        'STOP = {"设备", "出现", "导致", "发现", "严重"}\n'
                        'logs = ["焊机冷却水流量偏低导致过热", "温控探头松动引起过热"]\n'
                        'tokens = [w for s in logs for w in jieba.lcut(s)\n'
                        '          if len(w) >= 2 and w not in STOP]\n'
                        'print(Counter(tokens).most_common(5))'
                    ),
                    'image': fig_path('上册', 'fig_u_09_1_regex_pipe.png'),
                    'caption': '图 9-1  文本清洗→分词→词频统计全链路',
                    'narration': '看左侧代码。列表推导式配合 jieba.lcut 一步完成分词、长度过滤和停用词剔除，再用 Counter 的 most_common 方法瞬间排出前五大高频故障词。画词云时千万别忘传入中文字体路径，否则满屏方框。',
                },
                {
                    'title': 'W09 小结：把老师傅的经验沉淀为车间的知识资产',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：wordcloud 不指定 font_path 会把中文画成方框',
                        '避坑 2：不过滤停用词时 Top10 全是“的、了、设备”，统计无意义',
                        '下讲预告：W10 图像缺陷标注与自动化质量日报',
                    ],
                    'image': fig_path('上册', 'fig_u_09_1_regex_pipe.png'),
                    'caption': '图 9-1  文本挖掘工单验收要点',
                    'narration': '小结一下。精确分词、扩充行业停用词、指定中文字体。技术赋能产线经验传承，下一讲我们用代码做视觉缺陷标注与自动日报，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W10_知识卡片_标注与质量日报.mp4'),
            'u_w10_card',
            [
                {
                    'title': 'W10 知识卡片：图像标注与质量日报',
                    'badge': '上册 第10周 · Pillow 与 PDF 日报',
                    'bullets': [
                        '视觉质检：用 Pillow 打开缺陷图、校验 ROI 边界并绘制红框标注',
                        '自动出报：ReportLab 注册中文字体，按四段式结构一键出 PDF 日报',
                        '复利价值：脚本 2 分钟自动出报，替代质检员每天 2 小时手工排版',
                    ],
                    'image': fig_path('上册', 'fig_u_10_1_vision_roi.png'),
                    'caption': '图 10-1  外观缺陷图像 ROI 标注坐标与质量日报自动生成流程',
                    'narration': '同学们好。涂装线每天产出上千张外观缺陷图，人工打标和拼日报既枯燥又容易出错。本周我们分两步：先用 Pillow 给缺陷画规范标注框并做越界校验，再用 ReportLab 自动生成图文并茂的四段式质量日报。',
                },
                {
                    'title': 'W10 核心代码：ROI 坐标边界门禁 + 批次合格率核算',
                    'bullets': [
                        '图像坐标系原点在左上角，必须校验 0 <= x1 < x2 <= width',
                        '越界坏框自动拦截退回重标，严防错误标注污染后续 AI 模型',
                    ],
                    'code': (
                        '# 重庆雅迪涂装质检 · ROI 标注框校验与日报汇总\n'
                        'def validate_bbox(bbox, width: int, height: int) -> bool:\n'
                        '    x1, y1, x2, y2 = bbox\n'
                        '    return 0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height\n'
                        '\n'
                        'ok_box = validate_bbox((120, 80, 260, 140), 640, 480)\n'
                        'bad_box = validate_bbox((500, 400, 700, 500), 640, 480)\n'
                        'print(f"合法框={ok_box}, 越界坏框={bad_box}")'
                    ),
                    'image': fig_path('上册', 'fig_u_10_1_vision_roi.png'),
                    'caption': '图 10-1  ROI 坐标门禁与四段式 PDF 日报结构',
                    'narration': '看左侧代码。validate_bbox 函数把超出 640 乘 480 画幅的越界框精准拦下。生成中文 PDF 日报时，记住先用 pdfmetrics.registerFont 注册中文字体，再按结论先行、分析图、异常表、附表四段式输出。',
                },
                {
                    'title': 'W10 小结：质量意识，一根毫毛也不放过',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：PDF 中文变空白或黑块，99% 是未注册中文字体或字体名不匹配',
                        '避坑 2：图像缩放须保持原始宽高比，标注文字画在框上方防遮挡',
                        '下讲预告：W11 设备联网与 Modbus/MQTT 遥测上报',
                    ],
                    'image': fig_path('上册', 'fig_u_10_1_vision_roi.png'),
                    'caption': '图 10-1  视觉质检与日报交付自检清单',
                    'narration': '小结一下。标歪一个框模型就学错一次，报表出错决策就偏一分。把交付物当产品打磨，下一讲我们让设备连上工业互联网，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W11_知识卡片_设备联网与遥测上报.mp4'),
            'u_w11_card',
            [
                {
                    'title': 'W11 知识卡片：设备联网与遥测上报',
                    'badge': '上册 第11周 · Modbus 与 MQTT',
                    'bullets': [
                        '双段架构：边缘侧 pymodbus 3.x 读寄存器 + 云端侧 MQTT/HTTP 上报',
                        '定点还原：PLC 寄存器存整数（如 785），按点表除以倍率 10 还原 78.5℃',
                        '安全底线：超时控制 + 断网本地 JSONL 暂存补传 + 密钥走环境变量',
                    ],
                    'image': fig_path('上册', 'fig_u_11_1_telemetry_arch.png'),
                    'caption': '图 11-1  边缘侧 Modbus TCP 采集与云端 MQTT/HTTP 遥测上报双段架构图',
                    'narration': '同学们好。本周我们打通设备上云最后一公里：边缘网关通过 pymodbus 3.x 读取 PLC 保持寄存器并按定点倍率还原，再组装带采集时间戳的 JSON 消息通过 MQTT 或 HTTP 上报云端，断网时本地落盘绝不丢数。',
                },
                {
                    'title': 'W11 核心代码：pymodbus 3.x 规范与断网离线暂存',
                    'bullets': [
                        'pymodbus 3.x 必须传关键字参数 address=0, count=5，严禁抄 2.x 旧写法',
                        'API 密钥用 os.getenv 读取，绝不硬编码进 Git 源码仓库',
                    ],
                    'code': (
                        '# 重庆雅迪边缘网关 · 寄存器还原与离线暂存\n'
                        'import json, os, time\n'
                        'API_KEY = os.getenv("YADEA_API_KEY", "DEMO_ENV_ONLY")\n'
                        'def decode_regs(regs):\n'
                        '    return {"ts": round(time.time(), 3),\n'
                        '            "temp_c": regs[0] / 10.0, "press_mpa": regs[1] / 100.0}\n'
                        '# pymodbus 3.x: client.read_holding_registers(address=0, count=5)\n'
                        'print(json.dumps(decode_regs([785, 45])))'
                    ),
                    'image': fig_path('上册', 'fig_u_11_1_telemetry_arch.png'),
                    'caption': '图 11-1  定点倍率还原与断网续传队列',
                    'narration': '看左侧代码。寄存器原始值 785 除以 10 还原为 78.5 摄氏度，压力 45 除以 100 还原为 0.45 兆帕，同时在消息体里打上边缘采集时间戳。排障时记住三步法：先 ping 通、再测 502 端口、最后查代码。',
                },
                {
                    'title': 'W11 小结：每一行代码都在联网的产线上',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：网络请求不设 timeout 会卡死整个采集循环',
                        '避坑 2：MQTT 发布后立刻退出脚本会导致缓冲区消息未刷出',
                        '下讲预告：W12 综合项目终验与答辩',
                    ],
                    'image': fig_path('上册', 'fig_u_11_1_telemetry_arch.png'),
                    'caption': '图 11-1  设备上云安全与排障核对单',
                    'narration': '小结一下。密钥不进代码、请求必设超时、断网本地缓存、排错按三步走。敬畏工业网络安全，下一讲进入综合终验答辩，下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W12_知识卡片_综合项目与答辩.mp4'),
            'u_w12_card',
            [
                {
                    'title': 'W12 知识卡片：综合项目终验与答辩',
                    'badge': '上册 第12周 · 终验与答辩',
                    'bullets': [
                        '终验清单：功能、规范、演示三清单逐项打勾，拒绝“我觉得 OK”',
                        '答辩四段论：背景→方案→可复算指标→价值与不足，严守 5+3 时间盒',
                        '诚信铁律：Git 提交与贡献表交叉核对，备好 bad-case 坏数据预案',
                    ],
                    'image': fig_path('上册', 'fig_u_12_1_capstone_radar.png'),
                    'caption': '图 12-1  综合项目终验与答辩六维能力评价雷达图',
                    'narration': '同学们好。十二周学习迎来阶段终验答辩。工程师交付不靠口头拍胸脯，而是靠飞行前检查单、可现场复算的指标、清晰的五加三分钟时间盒汇报，以及面对评委注入脏数据时的冷静兜底预案。',
                },
                {
                    'title': 'W12 核心代码：答辩前一键自动化终验复算脚本',
                    'bullets': [
                        '自动注入正常帧与 2 条标准坏帧，现场复算坏行拦截率与告警数',
                        '答辩中给出的每个百分比都必须能打开脚本现场复算证明',
                    ],
                    'code': (
                        '# 重庆雅迪总装线项目 · 终验一键复算脚本\n'
                        'def verify_batch(records):\n'
                        '    ok = bad = alarms = 0\n'
                        '    for r in records:\n'
                        '        try:\n'
                        '            t = float(r["temp"])\n'
                        '            assert -20.0 <= t <= 150.0\n'
                        '            ok += 1; alarms += int(t >= 80.0)\n'
                        '        except Exception: bad += 1\n'
                        '    return {"ok": ok, "bad": bad, "alarms": alarms}'
                    ),
                    'image': fig_path('上册', 'fig_u_12_1_capstone_radar.png'),
                    'caption': '图 12-1  六维能力指标与终验自动化复算闭环',
                    'narration': '看左侧终验复算脚本。上台前跑通全部测试并录好三分钟兜底演示视频，严防现场装依赖翻车。记住：答辩台上如实说明已完成的功能和待改进的技术债，比盲目夸大更能赢得工程师的尊重。',
                },
                {
                    'title': 'W12 小结：交付可运行、指标可复算、过程可追溯',
                    'badge': '答辩前必查三项',
                    'bullets': [
                        '查环境：答辩机提前预演，依赖冻结完毕，准备 3 分钟录屏兜底',
                        '查节奏：按 5 分钟演示 + 3 分钟问答掐表彩排两遍，绝不超时',
                        '下讲预告：W13 终章雅迪基地设备数据底座 yd_datacore',
                    ],
                    'image': fig_path('上册', 'fig_u_12_1_capstone_radar.png'),
                    'caption': '图 12-1  终验答辩准备清单',
                    'narration': '祝各位同学答辩顺利！下周我们进入上册终章项目十三，把前十二周能力拼装成可一键起停的雅迪基地设备数据底座。下课。',
                },
            ],
        ),
        (
            os.path.join(V1, 'W13_知识卡片_雅迪基地设备数据底座yd_datacore.mp4'),
            'u_w13_datacore',
            [
                {
                    'title': 'W13 知识卡片：雅迪基地设备数据底座 yd_datacore',
                    'badge': '上册 终章收官 · 五层架构',
                    'bullets': [
                        '定位：串联上册 12 周全部能力，打造可迁移班组的设备数据底座',
                        '五层架构：感知采集 → 边缘入库 → 业务告警 → 应用日报 → FastAPI 接口',
                        '承上启下：作为下册工业 4.0 数据分析与建模的统一数据源',
                    ],
                    'image': fig_path('上册', 'fig_u_13_1_datacore_arch.png'),
                    'caption': '图 13-1  重庆雅迪科技有限公司设备数据底座 yd_datacore 五层架构图',
                    'narration': '同学们好。欢迎来到上册终章：重庆雅迪科技有限公司设备数据底座 yd_datacore。这一讲把前十二周学过的变量、告警、循环、类、异常、文件与网络全部拼装成五层架构，实现一键起停的班组级数据底座。',
                },
                {
                    'title': 'yd_datacore 模块映射：每一处设计都有“前世”',
                    'badge': '工程包结构映射',
                    'bullets': [
                        'SQLite 唯一索引 (device_id, device_ts, metric) 防重放重复入库',
                        '阈值全部外置 config.yaml（80.0 / 95.0℃），换工艺零改代码',
                        'FastAPI 提供 /health /devices /readings/latest /alerts 只读探活',
                    ],
                    'image': fig_path('上册', 'fig_u_13_2_module_map.png'),
                    'caption': '图 13-2  终章底座模块与前十二周核心项目能力映射图',
                    'narration': '请看右侧模块映射图。我们在底座里落地了 SQLite 唯一索引防重、坏行计数跳过、YAML 阈值外置以及 FastAPI 探活接口，每一处都能在前十二周找到对应的“前世”基础。',
                },
                {
                    'title': 'yd_datacore 端到端防重入库与 10 例终验',
                    'bullets': [
                        'INSERT OR IGNORE 配合唯一索引，重放整夜 JSONL 库不会多一行',
                        '验收标准：run.py 跑通 + pytest 10 例全绿 + /docs 接口现场演示',
                    ],
                    'code': (
                        '# 重庆雅迪基地 · yd_datacore 防重入库核心逻辑\n'
                        'import sqlite3\n'
                        'conn = sqlite3.connect(":memory:")\n'
                        'conn.execute("CREATE TABLE readings(dev TEXT, ts TEXT, "\n'
                        '             "metric TEXT, val REAL, UNIQUE(dev, ts, metric))")\n'
                        'cur = conn.execute("INSERT OR IGNORE INTO readings "\n'
                        '                   "VALUES (?,?,?,?)", ("WELD-03","08:00","temp",82.5))\n'
                        'print("新增入库行数:", cur.rowcount)'
                    ),
                    'image': fig_path('上册', 'fig_u_13_1_datacore_arch.png'),
                    'caption': '图 13-1  yd_datacore 端到端数据流验收路径',
                    'narration': '跑通这套设备数据底座并通过全部十例自动化测试，你就拿到了进入下册工业数据分析项目实战的通行证。愿你在代码里写下中国制造新一代工程师的职业信用。下课。',
                },
            ],
        ),

        # ==================== 下册 13 个微课视频 ====================
        (
            os.path.join(V2, '部门剧场_数字化转型办公室.mp4'),
            'l_theater',
            [
                {
                    'title': '部门剧场：走进雅迪永川基地数字化转型办公室',
                    'badge': '下册 导学剧场 · 工业数据分析',
                    'bullets': [
                        '承接上册：把 yd_datacore 采回来的数据，变成能做决策的智能洞察',
                        '九周全景：数据契约→工程规范→清洗→特征→KPI→采集→ORM→ML→平台',
                        '真实交付：36 课时完成 9 个全绿工程化仓库，直通工业 4.0 实训平台',
                    ],
                    'image': fig_path('下册', 'fig_l_00_1_pipeline.png'),
                    'caption': '图 0-1  下册工业数据分析全链路九项目能力地图',
                    'narration': '欢迎来到重庆雅迪科技有限公司永川基地数字化转型办公室。上册我们已经把产线数据稳稳采了回来，下册九个项目、三十六个课时，我们要让数据说真话、出指标、建模型、上产线。',
                },
                {
                    'title': '双核拼装：从感知边缘到智能分析的工业 4.0 闭环',
                    'badge': 'YD-I4.0 双核联动',
                    'bullets': [
                        '上册核心 yd_datacore（感知与边缘层）+ 下册核心 yd_i40（分析智能层）',
                        '全书引入 ISO 22400、SQLAlchemy 2.x、Pipeline 防泄漏与 ONNX 边缘部署',
                        '工程底线：代码可复现、账目可审计、模型上线必留降级兜底',
                    ],
                    'image': fig_path('下册', 'fig_l_09_2_dual_core.png'),
                    'caption': '图 9-2  套书上下册双核联合拼装全景图（yd_datacore + yd_i40）',
                    'narration': '看右侧的双核拼装全景图。上下两册八十八个课时合在一起，就是一套完整可迁移的工业 4.0 教学平台。让我们从下册第一周强类型数据契约实战出发！',
                },
            ],
        ),
        (
            os.path.join(V2, 'W01_知识卡片_承接数据底座的工程进阶.mp4'),
            'l_w01_card',
            [
                {
                    'title': 'W01 知识卡片：承接数据底座的工程进阶',
                    'badge': '下册 第1周 · 数据契约与深拷贝',
                    'bullets': [
                        '承接上册：直接读取 yd_datacore 六字段 JSONL 契约，零字段篡改',
                        '强类型封装：用 @dataclass + __post_init__ 让非法脏数据死在入口',
                        '内存隔离：嵌套读数批次修改前必用 copy.deepcopy() 防串改原件',
                    ],
                    'image': fig_path('下册', 'fig_l_01_1_contract_copy.png'),
                    'caption': '图 1-1  工业数据契约封装与深浅拷贝内存模型',
                    'narration': '同学们好。下册第一周我们承接上册六字段 JSONL 数据契约，把随手传递的字典升级为带入口校验的强类型 dataclass 对象，并用深拷贝彻底杜绝修改清洗副本时污染原始批次的内存串改事故。',
                },
                {
                    'title': 'W01 核心代码：Reading 强类型契约与向后兼容',
                    'bullets': [
                        '__post_init__ 同步拦截 NaN 与非法时间戳，契约升级只增不改',
                        '函数默认参数严禁写 bucket=[]，必须用 None 兜底防批次串味',
                    ],
                    'code': (
                        '# 重庆雅迪 MES 对接 · Reading 强类型契约\n'
                        'import copy, math\n'
                        'from dataclasses import dataclass\n'
                        '@dataclass\n'
                        'class Reading:\n'
                        '    device_id: str; value: float; device_ts: str\n'
                        '    def __post_init__(self):\n'
                        '        self.value = float(self.value)\n'
                        '        if math.isnan(self.value): raise ValueError("NaN 非法")\n'
                        'r2 = copy.deepcopy(Reading("WLD-01", 78.5, "2026-09-01T08:00:00"))'
                    ),
                    'image': fig_path('下册', 'fig_l_01_1_contract_copy.png'),
                    'caption': '图 1-1  dataclass 入口校验与深拷贝隔离对比',
                    'narration': '看左侧代码。类型注解本身不做运行时校验，所以必须把 NaN 检查和格式检查写进 __post_init__。记住工业契约升级铁律：新增字段只增不改且带默认值，确保历史数据无损兼容。',
                },
                {
                    'title': 'W01 小结：契约精神，从每一个字段名做起',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：list.copy() 和切片 [:] 只是浅拷贝，嵌套对象仍共享地址',
                        '避坑 2：def f(x, buf=[]) 是经典陷阱，务必改为 buf=None',
                        '下讲预告：W02 工程化开发规范与项目模板',
                    ],
                    'image': fig_path('下册', 'fig_l_01_1_contract_copy.png'),
                    'caption': '图 1-1  数据契约工单验收要点',
                    'narration': '小结一下。守住六字段契约、用 deepcopy 隔离副本、杜绝可变默认参数。下一讲我们搭建团队级标准工程模板，下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W02_知识卡片_工程化开发规范.mp4'),
            'l_w02_card',
            [
                {
                    'title': 'W02 知识卡片：工程化开发规范与项目模板',
                    'badge': '下册 第2周 · 模板与质量门禁',
                    'bullets': [
                        '标准目录：src 放源码、tests 放测试、config 放配置、docs 放文档',
                        '环境隔离：conda 虚拟环境 + requirements.txt 消灭“在我电脑能跑”',
                        '自动门禁：Git 规范前缀 + black 格式化 + pylint 评分 + pytest 回归',
                    ],
                    'image': fig_path('下册', 'fig_l_02_1_proj_tree.png'),
                    'caption': '图 2-1  标准工程化项目目录树与 Git 分支协作流',
                    'narration': '同学们好。五个人写代码如果出现五种缩进风格和依赖冲突，评审会就会变成吵架会。本周我们搭建标准工程模板：目录各归其位、conda 隔离依赖、格式交给 black、测试交给 pytest，让团队用同一套工程普通话协作。',
                },
                {
                    'title': 'W02 核心代码：目录骨架自检与 Commit 规范校验',
                    'bullets': [
                        'Conventional Commits：feat / fix / docs / test 小步清晰提交',
                        'pytest 自动发现以 test_ 开头的文件，修改代码后一键全量回归',
                    ],
                    'code': (
                        '# 重庆雅迪数字化科 · 工程规范自动门禁\n'
                        'from pathlib import Path\n'
                        'REQUIRED = ("src", "tests", "config", "requirements.txt", ".gitignore")\n'
                        'def check_skeleton(root: Path):\n'
                        '    return [d for d in REQUIRED if not (root / d).exists()]\n'
                        'def check_commit(msg: str) -> bool:\n'
                        '    return msg.startswith(("feat:", "fix:", "docs:", "test:"))\n'
                        'print("Commit 规范:", check_commit("feat: init template"))'
                    ),
                    'image': fig_path('下册', 'fig_l_02_1_proj_tree.png'),
                    'caption': '图 2-1  标准骨架、分支流与自动化质检闭环',
                    'narration': '看左侧自检代码。动手前一定把 __pycache__ 和 .pytest_cache 写进 .gitignore，并在项目根目录运行 python -m pytest。记住：代码是写给人看的，顺便让机器执行。',
                },
                {
                    'title': 'W02 小结：规范化、可追溯、可复现的工程习惯',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：忘激活 conda 环境直接 pip install 会污染系统 base',
                        '避坑 2：测试文件若不以 test_ 开头，pytest 会跑出 0 collected',
                        '下讲预告：W03 Pandas 数据清洗四步管道与可信数据',
                    ],
                    'image': fig_path('下册', 'fig_l_02_1_proj_tree.png'),
                    'caption': '图 2-1  工程模板工单验收清单',
                    'narration': '小结一下。目录规范、环境隔离、小步提交、测试全绿。下一讲我们正式用 Pandas 清洗雅迪 BMS 真实脏数据，下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W03_知识卡片_Pandas 清洗管道.mp4'),
            'l_w03_card',
            [
                {
                    'title': 'W03 知识卡片：Pandas 工业数据清洗管道',
                    'badge': '下册 第3周 · 四步清洗与审计',
                    'bullets': [
                        '严守依赖序：① 类型统一 → ② 去重 → ③ 缺失插值 → ④ 异常隔离',
                        '多格式时间：pd.to_datetime(errors="coerce") + combine_first 主备补洞',
                        '双闸门分级：物理红线（如 >85℃）硬隔离，IQR 护栏打标复核',
                    ],
                    'image': fig_path('下册', 'fig_l_03_1_pandas_clean.png'),
                    'caption': '图 3-1  pandas 工业数据清洗标准四步管道与分级判定',
                    'narration': '同学们好。面对 BMS 电池检测台导出的缺失、重复、乱码时间戳和超量程脏数据，本周我们用 Pandas 搭建标准四步清洗管道：必须先去重再算 IQR 统计护栏，物理越界直接硬隔离，每条数据去向逐行平账。',
                },
                {
                    'title': 'W03 核心代码：先去重再算 IQR + .loc 防链式赋值',
                    'bullets': [
                        '时序物理量优先线性插值 interpolate()，避免删行打断采样节拍',
                        '子表切片必加 .copy() 并用 .loc 赋值，消除 SettingWithCopyWarning',
                    ],
                    'code': (
                        '# 重庆雅迪 BMS 检测数据 · 四步清洗核心\n'
                        'import pandas as pd\n'
                        'df = df.drop_duplicates(subset=["device_id", "ts"]).copy()\n'
                        'df.loc[:, "temp"] = df["temp"].interpolate().bfill().ffill()\n'
                        'q1, q3 = df["vib"].quantile([0.25, 0.75])\n'
                        'flag_phys = df["temp"] > 85.0          # 物理红线硬隔离\n'
                        'flag_iqr = df["vib"] > q3 + 1.5*(q3-q1) # 统计护栏复核\n'
                        'trusted = df[~(flag_phys | flag_iqr)].copy()'
                    ),
                    'image': fig_path('下册', 'fig_l_03_1_pandas_clean.png'),
                    'caption': '图 3-1  双闸门并集隔离与清洗平账审计',
                    'narration': '看左侧核心代码。先按设备号加时间戳去重，再对温度做线性插值，最后把物理红线和 IQR 护栏取逻辑并集隔离风险行。注意物理红线和 IQR 绝不能错写成 AND，否则 135 度的硬越界脏值可能漏网。',
                },
                {
                    'title': 'W03 小结：对数据诚实，垃圾进必然垃圾出',
                    'badge': '课后工单自检',
                    'bullets': [
                        '账目平账：raw_rows == trusted + duplicates + anomalies + bad_ts',
                        '清洗报告：输出隔离表 anomalies.csv 与日志，每行去向经得起追问',
                        '下讲预告：W04 NumPy 向量化与振动特征工厂',
                    ],
                    'image': fig_path('下册', 'fig_l_03_1_pandas_clean.png'),
                    'caption': '图 3-1  可信数据清洗工单自检要点',
                    'narration': '小结一下。严守四步顺序、主备列补洞、双闸门隔离、逐行平账。下一讲我们进入 NumPy 向量化特征工厂，下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W04_知识卡片_NumPy 特征工厂.mp4'),
            'l_w04_card',
            [
                {
                    'title': 'W04 知识卡片：NumPy 向量化与特征工厂',
                    'badge': '下册 第4周 · 时频特征工程',
                    'bullets': [
                        '同构连续数组：ndarray 配合广播与 SIMD 指令，比循环提速数十倍',
                        '频域特征：np.fft.rfft 求实信号单边谱，幅值乘 2.0/n 做能量补偿',
                        '峭度辨析：scipy.stats.kurtosis 默认 fisher=True 超额峭度基准为 0',
                    ],
                    'image': fig_path('下册', 'fig_l_04_2_vibration_feat.png'),
                    'caption': '图 4-2  焊装机器人振动信号时域与 rfft 频域特征图谱',
                    'narration': '同学们好。本周我们为焊装机器人振动信号打造高性能 NumPy 特征工厂：用矩阵向量化在 100 毫秒内提取 1000 个样本的时域均方根、峰值因子、Fisher 超额峭度以及 rfft 单边频谱主频。',
                },
                {
                    'title': 'W04 核心代码：去直流 rfft 主频 + 超额峭度显式口径',
                    'bullets': [
                        'rfft 前先减去行均值（去直流），防止 0 Hz 偏置掩盖真实故障主频',
                        '标准化均值与方差只能从训练集 fit，严防测试集统计信息泄漏',
                    ],
                    'code': (
                        '# 重庆雅迪焊装机器人 · 向量化时频特征提取\n'
                        'import numpy as np\n'
                        'from scipy.stats import kurtosis\n'
                        'rms = np.sqrt(np.mean(sigs ** 2, axis=1))\n'
                        'kurt_ex = kurtosis(sigs, axis=1, fisher=True)  # 正态基准=0\n'
                        'ac = sigs - sigs.mean(axis=1, keepdims=True)   # 去直流\n'
                        'spec = np.abs(np.fft.rfft(ac, axis=1)) * (2.0 / sigs.shape[1])\n'
                        'dom_hz = (np.argmax(spec[:, 1:], axis=1) + 1) * (fs / sigs.shape[1])'
                    ),
                    'image': fig_path('下册', 'fig_l_04_1_numpy_simd.png'),
                    'caption': '图 4-1  NumPy 向量化与广播内存布局加速原理',
                    'narration': '看左侧代码。特别注意两点高频坑：第一，scipy 的 kurtosis 默认计算超额峭度，正态分布基准是 0 而不是 3，务必写进特征字典；第二，rfft 前必须用 keepdims=True 去直流再乘 2 除以 n 补偿幅值。',
                },
                {
                    'title': 'W04 小结：效率的背后是数学，不是蛮力',
                    'badge': '课后工单自检',
                    'bullets': [
                        '性能硬指标：1000 样本 30 维特征批量提取耗时 < 100 ms',
                        '规范命名：列名采用“信号_统计量”前缀并输出 feature_dict.md',
                        '下讲预告：W05 产线 ISO 22400 KPI 驾驶舱与生产日报',
                    ],
                    'image': fig_path('下册', 'fig_l_04_2_vibration_feat.png'),
                    'caption': '图 4-2  特征工厂验收与防泄漏核对清单',
                    'narration': '小结一下。向量化提速、去直流单边谱、写明峭度基准、训练集独立缩放。下一讲我们搭建产线 KPI 驾驶舱，下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W04_原理动画_向量化加速赛跑_雅迪场景.mp4'),
            'l_w04_simd',
            [
                {
                    'title': 'W04 原理动画：向量化加速赛跑（雅迪场景）',
                    'badge': '原理精讲 · NumPy SIMD 加速',
                    'bullets': [
                        '产线挑战：永川基地电机测试台每秒采集 10 万点高频振动波形',
                        'Python 循环瓶颈：逐元素解释执行与动态类型检查耗时严重',
                        'NumPy 向量化：连续内存布局 + C 语言内核 + CPU SIMD 并行指令',
                    ],
                    'image': fig_path('下册', 'fig_l_04_1_numpy_simd.png'),
                    'caption': '图 4-1  Python 标量循环 vs NumPy SIMD 向量化加速赛跑原理',
                    'narration': '同学们好。在重庆雅迪科技有限公司永川基地电机装配测试线，加速度传感器每秒涌入十万级高频振动采样点。如果用传统 Python for 循环逐点计算，解释器开销会让实时诊断严重卡顿；而 NumPy 借助连续内存和底层 SIMD 向量指令，把几十毫秒的计算压缩到不足一毫秒。',
                },
                {
                    'title': '雅迪电机振动特征工厂：滑动窗口一次算出多维特征',
                    'badge': '特征工程实战',
                    'bullets': [
                        '将一维原始波形重塑为二维窗口矩阵 (N_windows, 256)',
                        '沿 axis=1 一次性并行提取均方根 RMS、峰峰值与超额峭度',
                        '杜绝双重嵌套循环，兼顾代码简洁性与毫秒级线上延迟',
                    ],
                    'image': fig_path('下册', 'fig_l_04_2_vibration_feat.png'),
                    'caption': '图 4-2  电机振动波形分窗与多维时频特征提取流水线',
                    'narration': '看右侧的电机振动特征提取图。我们把一维振动信号切分成等长滑动窗口矩阵，沿着行方向 axis 等于一，一条向量化表达式就能同时算出上千个窗口的均方根、峰峰值和峭度，为后续故障诊断模型提供高质量特征输入。',
                },
                {
                    'title': '向量化核心代码对照：告别慢循环',
                    'bullets': [
                        '用 np.sqrt(np.mean(wins ** 2, axis=1)) 替代手写双重循环',
                        '性能基线：10 万点波形特征提取提速 40 倍以上，满足产线节拍',
                    ],
                    'code': (
                        '# 重庆雅迪电机测试台 · NumPy 向量化特征提取\n'
                        'import numpy as np\n'
                        '# wins 形状: (500个窗口, 每窗256个采样点)\n'
                        'rms = np.sqrt(np.mean(wins ** 2, axis=1))     # 均方根值\n'
                        'ptp = np.ptp(wins, axis=1)                    # 峰峰值\n'
                        'peak_ratio = np.max(np.abs(wins), axis=1) / (rms + 1e-8)\n'
                        'print(f"特征矩阵就绪: {rms.shape[0]} 窗口, 耗时 < 1ms")'
                    ),
                    'image': fig_path('下册', 'fig_l_04_1_numpy_simd.png'),
                    'caption': '图 4-1  向量化加速性能验收基准',
                    'narration': '请看左侧核心代码。只需要三行 NumPy 向量化运算，就能批量输出均方根、峰峰值和峰值因子，完全不需要写任何显式循环。记住工业特征工程口诀：能用矩阵广播和轴向聚合，绝不用 Python 逐点遍历。下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W05_知识卡片_KPI 驾驶舱与日报.mp4'),
            'l_w05_card',
            [
                {
                    'title': 'W05 知识卡片：产线 KPI 驾驶舱与生产日报',
                    'badge': '下册 第5周 · ISO 22400 OEE',
                    'bullets': [
                        '国际标准：ISO 22400 定义 OEE = 时间开动率 A × 性能开动率 P × 合格品率 Q',
                        '主线工具链：Matplotlib(Agg) 出高清图 + Jinja2 HTML + ReportLab PDF 日报',
                        '拓展交互：Streamlit 配合 @st.cache_data 构建按日/设备下钻驾驶舱',
                    ],
                    'image': fig_path('下册', 'fig_l_05_1_kpi_cockpit.png'),
                    'caption': '图 5-1  产线 ISO 22400 OEE 三要素拆解与四段式 KPI 驾驶舱',
                    'narration': '同学们好。雅迪永川基地每天早上八点晨会都需要昨日产线体检报告。本周我们依据 ISO 22400 标准拆解 OEE 三要素，用 Matplotlib、Jinja2 和 ReportLab 无人值守自动生成四段式 HTML 与 PDF 日报，并可拓展 Streamlit 交互看板。',
                },
                {
                    'title': 'W05 核心代码：OEE 三要素核算与口径脚注化',
                    'bullets': [
                        '逻辑与模板分离：所有指标运算留在 Python 便于单测，Jinja2 只管排版',
                        '避开保留字坑：pandas 访问良率列必须写 df["yield"]，禁用 df.yield',
                    ],
                    'code': (
                        '# 重庆雅迪总装一线 · ISO 22400 OEE 三要素核算\n'
                        'def calc_oee(planned_m, run_m, ideal_cycle, total, good):\n'
                        '    a = min(run_m / planned_m, 1.0)             # 时间开动率\n'
                        '    p = min((ideal_cycle * total) / run_m, 1.0) # 性能开动率\n'
                        '    q = min(good / total, 1.0)                  # 合格品率\n'
                        '    return {"A": round(a,4), "P": round(p,4),\n'
                        '            "Q": round(q,4), "OEE": round(a*p*q, 4)}'
                    ),
                    'image': fig_path('下册', 'fig_l_05_1_kpi_cockpit.png'),
                    'caption': '图 5-1  四段式日报：KPI 顶栏→趋势折线→帕累托根因→异常清单',
                    'narration': '看左侧 OEE 核算函数。不要只向厂长报一个孤立的 84.6%，必须同时列出 A、P、Q 三因子并在日报底部写清口径脚注，这样才能一眼定位损失究竟来自设备停机、节拍偏慢还是工艺不良。',
                },
                {
                    'title': 'W05 小结：用数据说话，更要诚实地说话',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：定时出图脚本须设 matplotlib.use("Agg") 并 plt.close(fig)',
                        '避坑 2：工业图表不能仅靠红绿色传递语义，须配文字与符号双重标识',
                        '下讲预告：W06 多源数据采集中枢与 OT/IT 安全基线',
                    ],
                    'image': fig_path('下册', 'fig_l_05_1_kpi_cockpit.png'),
                    'caption': '图 5-1  KPI 日报与色弱友好验收清单',
                    'narration': '小结一下。拆解三要素、写清口径脚注、做好色弱无障碍配色。做产线的数字翻译官，下一讲进入多源数据采集中枢，下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W06_知识卡片_多源数据采集.mp4'),
            'l_w06_card',
            [
                {
                    'title': 'W06 知识卡片：多源数据采集中枢',
                    'badge': '下册 第6周 · 多源采集与安全',
                    'bullets': [
                        '双层设计：同步确定性采集核（零硬件可复现）+ 多线程 Queue 并发解耦',
                        '对账恒等式：严格核验 planned == ok + drop，每条数据有去向',
                        'OT/IT 安全：Modbus 无加密，必须经防火墙隔离且严格只读（03/04 功能码）',
                    ],
                    'image': fig_path('下册', 'fig_l_06_1_multisource_seq.png'),
                    'caption': '图 6-1  多源采集中枢退避重试与并发解耦时序图',
                    'narration': '同学们好。焊装、涂装、总装三车间 PLC 厂商与点表各异。本周我们在 p41 采集中枢里落地指数退避重试、点位倍率还原与对账恒等式，并掌握生产级多线程队列解耦、MQTT QoS 选型和工控只读安全红线。',
                },
                {
                    'title': 'W06 核心代码：指数退避 + 倍率还原 + 严格对账',
                    'bullets': [
                        '延迟按 base * 2^attempt 封顶增长，防止重试风暴打瘫交换机',
                        'MQTT 遥测选 QoS 0，关键停机告警选 QoS 1 并靠唯一键幂等防重',
                    ],
                    'code': (
                        '# 重庆雅迪多源采集中枢 · 退避重试与倍率还原\n'
                        'def read_retry(transport, src, slot, limit=3):\n'
                        '    backoff = 0.0\n'
                        '    for attempt in range(limit + 1):\n'
                        '        try: return transport(src, slot, attempt), attempt\n'
                        '        except TimeoutError:\n'
                        '            if attempt == limit: raise\n'
                        '            backoff += min(1.0 * (2 ** attempt), 8.0)\n'
                        '# 对账恒等式: assert planned == ok + drop'
                    ),
                    'image': fig_path('下册', 'fig_l_06_1_multisource_seq.png'),
                    'caption': '图 6-1  三源并行采集、退避与对账闭环',
                    'narration': '看左侧代码。遇到瞬时掉线按指数退避重试，达上限后记入 drop 跳过，绝不拖垮其他车间。记住：有界 Queue 读写必须加 timeout，且严禁在采集脚本中调用 Modbus 写寄存器指令。',
                },
                {
                    'title': 'W06 小结：标准即通行证，安全是生命线',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：点位倍率与偏移量必须外置 config/rules.yaml，不硬编码',
                        '避坑 2：多线程间传数据用 queue.Queue，严禁用裸 list 并发读写',
                        '下讲预告：W07 数据入库：SQLAlchemy 2.x 与四表数据仓库',
                    ],
                    'image': fig_path('下册', 'fig_l_06_1_multisource_seq.png'),
                    'caption': '图 6-1  多源采集与工控安全核对清单',
                    'narration': '小结一下。点表外置、退避防风暴、对账平账、只读隔离。下一讲我们把采集到的多源数据规范落入关系型数据仓库，下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W06_重难点_多源采集三要素_雅迪场景.mp4'),
            'l_w06_multisource',
            [
                {
                    'title': 'W06 重难点：多源采集三要素（雅迪场景）',
                    'badge': '重难点精讲 · 工业高可用采集',
                    'bullets': [
                        '多源并存：PLC Modbus 寄存器、车间 REST API 与 MES 数据库',
                        '现场隐患：网络抖动、设备掉线、请求假死会导致整条产线卡死',
                        '采集三要素：超时控制（Timeout）+ 退避重试（Retry）+ 幂等去重',
                    ],
                    'image': fig_path('下册', 'fig_l_06_1_multisource_seq.png'),
                    'caption': '图 6-1  重庆雅迪车间多源数据采集时序与三要素容错机制',
                    'narration': '同学们好。在重庆雅迪科技有限公司永川基地，采集程序要同时对接 PLC 的 Modbus 总线、质检工位 HTTP 接口和 MES 数据库。要想采集服务七乘二十四小时稳定运行，必须牢记多源采集三要素：超时控制、退避重试与幂等去重。',
                },
                {
                    'title': '三要素工程落地：防止假死、雪崩与重复入库',
                    'bullets': [
                        '要素一 Timeout：每次 IO 调用必须显式设置超时上限（如 3 秒）',
                        '要素二 Retry：短暂失败采用指数退避重试，超过上限立即告警降级',
                        '要素三 Idempotency：以 (device_id, ts) 作为唯一键防止重发脏数据',
                    ],
                    'code': (
                        '# 重庆雅迪永川基地 · 多源采集三要素标准封装\n'
                        'import time\n'
                        'def safe_collect(fetch_fn, addr, retries=3, timeout=3.0):\n'
                        '    for attempt in range(1, retries + 1):\n'
                        '        try:\n'
                        '            return fetch_fn(addr, timeout=timeout)  # 超时保护\n'
                        '        except TimeoutError:\n'
                        '            if attempt == retries: raise\n'
                        '            time.sleep(0.5 * attempt)  # 退避重试'
                    ),
                    'image': fig_path('下册', 'fig_l_06_1_multisource_seq.png'),
                    'caption': '图 6-1  超时—退避重试—幂等落库完整闭环',
                    'narration': '看左侧标准封装代码。第一，所有网络与串口读取必须传入明确 timeout，杜绝无限挂起；第二，遇到超时采用逐步加长的退避重试；第三，入库前依靠设备编号加时间戳实现幂等去重。',
                },
                {
                    'title': 'W06 重难点小结：工业采集上线自检清单',
                    'badge': '上线前必查三项',
                    'bullets': [
                        '查超时：代码扫描确认 0 处裸调用（所有 read/post 均带 timeout）',
                        '查重试：只重试瞬时故障，不盲目重试参数错误或鉴权失败',
                        '查幂等：重放同一条历史报文两次，数据库记录数必须保持不变',
                    ],
                    'image': fig_path('下册', 'fig_l_06_1_multisource_seq.png'),
                    'caption': '图 6-1  多源采集三要素验收对照表',
                    'narration': '总结上线前必查三项：查超时参数、查退避重试边界、查重放幂等性。做到这三点，你的采集服务才真正达到工业级可用标准。下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W07_知识卡片_数据入库与 ORM.mp4'),
            'l_w07_card',
            [
                {
                    'title': 'W07 知识卡片：数据入库：数据库与 ORM',
                    'badge': '下册 第7周 · SQLAlchemy 2.x',
                    'bullets': [
                        '四表 ER 模型：devices → points → records，alarms 外键关联 devices',
                        'SQLAlchemy 2.x：DeclarativeBase + Mapped + select()，告别 1.x 旧写法',
                        '性能与约束：PRAGMA foreign_keys=ON、批量事务、joinedload 与联合索引',
                    ],
                    'image': fig_path('下册', 'fig_l_07_1_warehouse_er.png'),
                    'caption': '图 7-1  工业数据仓库四表 ER 关系图（devices/points/records/alarms）',
                    'narration': '同学们好。清洗后的产线数据不能再散落在 CSV 里。本周我们用 SQLAlchemy 2.x 构建四表工业数据仓库，开启 SQLite 外键强约束拦截孤儿记录，并通过批量事务和联合索引让读写提速一个数量级。',
                },
                {
                    'title': 'W07 核心代码：2.x 声明式模型、批量入库与联合索引',
                    'bullets': [
                        '高频按测点查时段：联合索引必须建为 (point_id, ts) 满足最左前缀',
                        '用 joinedload(Device.alarms) 一次性联表预加载，彻底消除 N+1 查询',
                    ],
                    'code': (
                        '# 重庆雅迪数仓 · SQLAlchemy 2.x 现代写法\n'
                        'from sqlalchemy import Index, ForeignKey, insert, select\n'
                        'from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, joinedload\n'
                        'class Base(DeclarativeBase): pass\n'
                        'class Record(Base):\n'
                        '    __tablename__ = "records"\n'
                        '    __table_args__ = (Index("idx_dev_ts", "point_id", "ts"),)\n'
                        '    id: Mapped[int] = mapped_column(primary_key=True)\n'
                        '    point_id: Mapped[int] = mapped_column(ForeignKey("points.id"))'
                    ),
                    'image': fig_path('下册', 'fig_l_07_1_warehouse_er.png'),
                    'caption': '图 7-1  四表外键强约束与 idx_dev_ts 索引加速',
                    'narration': '看左侧 SQLAlchemy 2.x 代码。批量写入万级读数时使用 session.execute(insert(Record), rows) 在单事务提交，并用 EXPLAIN QUERY PLAN 验证查询命中 idx_dev_ts 索引而非全表扫描。',
                },
                {
                    'title': 'W07 小结：数据是资产，入库有章、删除有痕',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：SQLite 默认关外键，建连事件必须执行 PRAGMA foreign_keys=ON',
                        '避坑 2：会话一律用 with Session(engine) 管理，重要业务表走软删除',
                        '下讲预告：W08 机器学习故障诊断与边缘部署',
                    ],
                    'image': fig_path('下册', 'fig_l_07_1_warehouse_er.png'),
                    'caption': '图 7-1  四表数仓与查询调优验收清单',
                    'narration': '小结一下。四表解耦、开外键、用 2.x 新语法、查执行计划、守软删除规矩。下一讲我们进入机器学习故障诊断与边缘部署，下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W08_知识卡片_诊断模型与部署.mp4'),
            'l_w08_card',
            [
                {
                    'title': 'W08 知识卡片：机器学习诊断与边缘部署',
                    'badge': '下册 第8周 · 防泄漏与边缘推理',
                    'bullets': [
                        '防泄漏五步流：先分层划分封存测试集，再在训练集上做 Pipeline 五折 CV',
                        '业务代价：焊点故障漏检 FN 代价远高于误报 FP，盯紧召回率与 macro-F1',
                        '边缘部署：支持 ONNX 跨平台导出、Warmup 后 p95 延迟压测与上线三件套',
                    ],
                    'image': fig_path('下册', 'fig_l_08_1_ml_pipeline.png'),
                    'caption': '图 8-1  防数据泄漏的 Pipeline 建模与五折交叉验证流程',
                    'narration': '同学们好。本周我们将焊点与轴承振动特征送入机器学习诊断流水线。工业建模第一铁律是防数据泄漏：先切分封存测试集，把标准化器和分类器装进 Pipeline，仅在训练集上做五折交叉验证选模。',
                },
                {
                    'title': 'W08 核心代码：Pipeline 折内缩放与五折 CV 选模',
                    'bullets': [
                        '严禁对全量 X 先做 StandardScaler 再切分，否则造成离线虚高',
                        '上线配齐三件套：特征列序契约、低置信度降级兜底、预测版本留痕',
                    ],
                    'code': (
                        '# 重庆雅迪焊点诊断 · 防泄漏 Pipeline 五折选模\n'
                        'from sklearn.model_selection import train_test_split, cross_val_score\n'
                        'from sklearn.pipeline import Pipeline\n'
                        'from sklearn.preprocessing import StandardScaler\n'
                        'from sklearn.linear_model import LogisticRegression\n'
                        'X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y)\n'
                        'pipe = Pipeline([("sc", StandardScaler()), ("clf", LogisticRegression())])\n'
                        'cv_f1 = cross_val_score(pipe, X_tr, y_tr, cv=5, scoring="f1_macro").mean()'
                    ),
                    'image': fig_path('下册', 'fig_l_08_2_mlops_loop.png'),
                    'caption': '图 8-2  边缘推理服务化、ONNX 导出与 MLOps 治理闭环',
                    'narration': '看左侧代码。cross_val_score 严格只传训练集 X_tr 和 y_tr，保证每一折缩放只拟合该折训练子集。推理压测前先做预热，再取 p95 延迟验收；生产边缘端推荐导出 ONNX 摆脱重型训练依赖。',
                },
                {
                    'title': 'W08 小结：AI 上产线，能力越大、验证越严',
                    'badge': '课后工单自检',
                    'bullets': [
                        '避坑 1：类别不平衡时不能只看准确率，必须核查混淆矩阵与 macro-F1',
                        '避坑 2：F1 < 0.80 坚决拦截不上线，低置信度自动转人工复核',
                        '下讲预告：W09 终章雅迪基地工业 4.0 实训平台 yd_i40',
                    ],
                    'image': fig_path('下册', 'fig_l_08_1_ml_pipeline.png'),
                    'caption': '图 8-1  防泄漏建模与边缘部署验收清单',
                    'narration': '小结一下。防泄漏、看代价、导 ONNX、留兜底。下一讲我们迎来套书终章：雅迪基地工业 4.0 实训平台全链路拼装，下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W08_重难点_模型上线三件套_雅迪场景.mp4'),
            'l_w08_mlops',
            [
                {
                    'title': 'W08 重难点：模型上线三件套（雅迪场景）',
                    'badge': '重难点精讲 · 诊断模型部署',
                    'bullets': [
                        '常见误区：在 Notebook 里跑出高准确率，却无法在车间稳定上线',
                        '核心症结：特征缩放口径漂移、线上线下版本混乱、故障无法回滚',
                        '上线三件套：Pipeline 固化打包 + 版本元数据清单 + 降级监控回滚',
                    ],
                    'image': fig_path('下册', 'fig_l_08_1_ml_pipeline.png'),
                    'caption': '图 8-1  重庆雅迪设备故障诊断端到端 ML Pipeline 封装架构',
                    'narration': '同学们好。很多同学在实验环境里把故障诊断模型准确率做到了百分之九十五，一部署到重庆雅迪科技有限公司永川基地产线就频繁误报。原因往往不是算法不行，而是少了模型上线三件套：Pipeline 整体打包、版本契约清单和降级回滚机制。',
                },
                {
                    'title': 'MLOps 闭环：让模型上得去、管得住、回得来',
                    'badge': 'MLOps 持续运维闭环',
                    'bullets': [
                        '件套一：将预处理 Scaler 与分类器打包进同一 sklearn Pipeline',
                        '件套二：导出 joblib 时同步落盘版本号、特征列顺序与 sha16 指纹',
                        '件套三：监测推理延迟与漂移，异常或模型缺失时自动降级兜底',
                    ],
                    'image': fig_path('下册', 'fig_l_08_2_mlops_loop.png'),
                    'caption': '图 8-2  工业预测性维护 MLOps 监控与迭代闭环',
                    'narration': '请看右侧 MLOps 运维闭环图。只有把标准化器和模型绑在同一个 Pipeline 里持久化，才能保证线上推理与离线训练口径完全一致；同时配合版本元数据文件和漂移告警看板，异常时秒级触发回滚。',
                },
                {
                    'title': '模型上线三件套核心代码模板',
                    'bullets': [
                        '一次 joblib.dump 固化完整推理管道，杜绝线上漏做特征归一化',
                        '配套写入 manifest.json 记录版本、特征列序与 F1 门禁基准',
                    ],
                    'code': (
                        '# 重庆雅迪永川基地 · 模型上线三件套打包示例\n'
                        'import json, joblib\n'
                        'from sklearn.pipeline import Pipeline\n'
                        'from sklearn.preprocessing import StandardScaler\n'
                        'from sklearn.ensemble import RandomForestClassifier\n'
                        'pipe = Pipeline([("sc", StandardScaler()),\n'
                        '                 ("clf", RandomForestClassifier(random_state=42))])\n'
                        'pipe.fit(X_train, y_train)\n'
                        'joblib.dump(pipe, "artifacts/motor_diag_v1.2.joblib")\n'
                        'json.dump({"ver": "v1.2", "f1": 0.92}, open("manifest.json", "w"))'
                    ),
                    'image': fig_path('下册', 'fig_l_08_1_ml_pipeline.png'),
                    'caption': '图 8-1  Pipeline + Manifest 协同发布规范',
                    'narration': '看左侧打包代码。把 StandardScaler 和随机森林装进同一个 Pipeline，导出模型文件的同时写入包含版本号、特征列顺序和评估指标的 JSON 清单。上得去、管得住、回得来，才是合格的工业 AI 工程师。下课。',
                },
            ],
        ),
        (
            os.path.join(V2, 'W09_知识卡片_雅迪基地工业40实训平台yd_i40.mp4'),
            'l_w09_i40',
            [
                {
                    'title': 'W09 知识卡片：雅迪基地工业4.0实训平台 yd_i40',
                    'badge': '下册 终极综合 · 平台全景',
                    'bullets': [
                        '平台定位：贯通上册数据底座与下册分析建模的全链路实训平台',
                        '五大中枢：接入门禁 → 8 点滑窗特征 → 模型注册 → FastAPI 五接口 → 驾驶舱',
                        '高可靠设计：复合唯一键防重 + sha16 指纹 + 模型缺失自动阈值降级',
                    ],
                    'image': fig_path('下册', 'fig_l_09_1_i40_arch.png'),
                    'caption': '图 9-1  重庆雅迪永川基地工业 4.0 实训平台 yd_i40 分析智能层架构',
                    'narration': '同学们好。欢迎来到下册终章：重庆雅迪科技有限公司永川基地工业 4.0 实训平台 yd_i40。这个平台把接入门禁、8 点滑窗向量化特征、模型注册留痕、FastAPI 五接口和 Streamlit 驾驶舱融为一体，完整复刻数字化车间闭环。',
                },
                {
                    'title': '双核联动：yd_datacore（上册）× yd_i40（下册）',
                    'badge': '上下册双核架构',
                    'bullets': [
                        '上册核心 yd_datacore：聚焦边缘采集、实时告警与可靠落盘',
                        '下册核心 yd_i40：聚焦批量分析、特征建模与预测性维护决策',
                        '跨厂迁移：只需替换点位表、阈值口径与采集适配器，骨架零改动',
                    ],
                    'image': fig_path('下册', 'fig_l_09_2_dual_core.png'),
                    'caption': '图 9-2  套书上下册双核联合拼装全景图（yd_datacore + yd_i40）',
                    'narration': '请看右侧双核协同图。上册打造的 yd_datacore 就像车间的神经末梢，负责稳稳采数；下册打造的 yd_i40 是分析大脑，通过统一数据契约承接历史数据，哪怕模型文件缺失也能平滑退回外置阈值规则兜底，保证产线零停摆。',
                },
                {
                    'title': 'yd_i40 降级兜底核心代码与 8 例终验',
                    'bullets': [
                        '每次预测写入 predictions.jsonl 留痕，支持回滚审计',
                        '终验标准：上册 run.py → 下册 run.py → FastAPI 五接口 → pytest 8 例全绿',
                    ],
                    'code': (
                        '# 重庆雅迪永川基地 · yd_i40 降级兜底预测逻辑\n'
                        'import numpy as np\n'
                        'def predict_with_fallback(win8, model=None, stop=85.0):\n'
                        '    if model is not None:\n'
                        '        p = int(model.predict(win8.reshape(1, -1))[0])\n'
                        '        return {"pred": p, "mode": "ml_model"}\n'
                        '    peak = float(np.max(win8))\n'
                        '    return {"pred": int(peak >= stop), "mode": "threshold_fallback"}'
                    ),
                    'image': fig_path('下册', 'fig_l_09_1_i40_arch.png'),
                    'caption': '图 9-1  yd_i40 端到端一键交付与降级闭环',
                    'narration': '真正敢让算法上生产线的工程师，都是先把出错了怎么办想透彻的人。祝大家在终章综合答辩中展示出新时代工业数据分析工程师的严谨与担当。下课！',
                },
            ],
        ),
    ]


def main():
    args = sys.argv[1:]
    all_targets = build_all_28_videos()
    if '--v3-targets' in args:
        v3_keys = ('W01_知识卡片_设备参数', 'W02_知识卡片_工业实时', 'W02_重难点_',
                   'W13_知识卡片_', 'W04_原理动画_', 'W06_重难点_', 'W08_重难点_', 'W09_知识卡片_')
        selected = [t for t in all_targets if any(k in os.path.basename(t[0]) for k in v3_keys)]
    elif '--all' in args or not args:
        selected = all_targets
    else:
        kw = args[0]
        selected = [t for t in all_targets if kw in os.path.basename(t[0])]

    if not selected:
        print('未匹配到需要渲染的目标视频。')
        sys.exit(1)

    print(f'[remake_videos v4] 准备全量渲染 {len(selected)} 个微课视频（字体：{CN_FONT_PATH}）...')
    # 第一阶段：主线程安全渲染所有高清 PNG 帧
    jobs = []
    for out_path, tmpbase, slides in selected:
        tmp = tempfile.mkdtemp(prefix=tmpbase + '_')
        pngs = render_pngs_for_video(slides, tmp)
        jobs.append((slides, pngs, out_path, tmp))
    print(f'[remake_videos v4] 全部 {len(jobs)} 部视频的高清幻灯片 PNG 绘制完毕，启动 4 线程并行音视频合成...')

    # 第二阶段：4 线程并行合成语音与 H.264 视频
    errors = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        fut_map = {ex.submit(encode_video_from_pngs, sl, pg, out, tmp): out for sl, pg, out, tmp in jobs}
        for fut in as_completed(fut_map):
            out = fut_map[fut]
            try:
                msg = fut.result()
                print(msg, flush=True)
            except Exception as e:
                errors.append((out, str(e)))
                print(f'ERR {os.path.relpath(out, ROOT)}: {e}', flush=True)

    if errors:
        print(f'[remake_videos v4] 失败 {len(errors)} 个：{errors}')
        sys.exit(1)
    print(f'[remake_videos v4] 全部 {len(selected)} 个微课视频升级完成！')


if __name__ == '__main__':
    main()
