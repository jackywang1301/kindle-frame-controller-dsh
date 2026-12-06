# -*- coding: utf-8 -*-
import os, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception: pass
W, H = 758, 1024
OUT = Path(__file__).parent / 'photos'
OUT.mkdir(exist_ok=True)

def font(size, bold=False):
    for f in [r'C:\Windows\Fonts\msyhbd.ttc' if bold else r'C:\Windows\Fonts\msyh.ttc',
              r'C:\Windows\Fonts\simhei.ttf', r'C:\Windows\Fonts\simsun.ttc']:
        if os.path.exists(f):
            try: return ImageFont.truetype(f, size)
            except Exception: pass
    return ImageFont.load_default()

img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
d.rectangle([12, 12, W-12, H-12], outline=0, width=4)
d.text((60, 150), 'Kindle 相框已就绪', font=font(56, True), fill=0)
d.text((60, 280), 'Frame Player v1.0', font=font(34), fill=80)
d.line([60, 360, W-60, 360], fill=0, width=2)
for y, line in zip(range(430, 900, 62), ['本页由电脑端渲染服务生成', '服务地址: http://192.168.1.8:8000', '', 'KUAL - FramePlayer - Start Online', '即可开始轮播本目录下全部图片', '', '支持: jpg / png / webp / gif', '自动缩放为 758x1024 灰度']):
    d.text((60, y), line, font=font(30), fill=0)
d.text((60, H-120), '2026-12-06', font=font(28), fill=120)
img.save(OUT / '01_欢迎页.png')

img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
d.text((60, 60), '灰阶测试 Grayscale Test', font=font(44, True), fill=0)
n = 16; bw = (W - 120) // n
for i in range(n):
    v = round(255 * i / (n - 1))
    d.rectangle([60 + i * bw, 180, 60 + (i+1) * bw - 2, 360], fill=v)
    d.text((60 + i * bw, 372), str(v), font=font(16), fill=0)
for x in range(60, W-60):
    t = (x - 60) / (W - 120)
    v = round(255 * t)
    d.line([(x, 480), (x, 560)], fill=v)
    d.line([(x, 620), (x, 700)], fill=255 - v)
d.text((60, 830), '16 级灰阶珍珠屏 · 相邻色块可分辨即显示正常', font=font(26), fill=60)
d.text((60, 900), 'eips -f -g full refresh test', font=font(24), fill=120)
img.save(OUT / '02_灰阶测试.png')

img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 130], fill=0)
d.text((48, 36), '每日简报  12月6日 星期日', font=font(44, True), fill=255)
sections = [('今日天气', ['晴转多云 3~-6°C', '西北风 3-4 级', '空气优 · 适合户外跑步']),
            ('日程', ['09:30 部门周例会', '14:00 合同审查', '18:30 健身房']),
            ('待办', ['批复制度修订三件套', '跟进产权汇报材料', '回复法务征询函'])]
y = 190
for title, rows in sections:
    d.text((48, y), title, font=font(36, True), fill=0); y += 58
    for r in rows:
        d.ellipse([56, y+12, 68, y+24], fill=0)
        d.text((88, y), r, font=font(28), fill=40); y += 52
    y += 36
d.line([48, H-110, W-48, H-110], fill=120, width=2)
d.text((48, H-80), '「每日简报」为 AI 定时生成的示例版式，可按需定制', font=font(24), fill=110)
img.save(OUT / '03_每日简报样例.png')
print('demo images:', [p.name for p in sorted(OUT.glob('*.png'))])