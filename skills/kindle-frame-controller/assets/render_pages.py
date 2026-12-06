#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""四页信息版式渲染器：月度待办 / 热点新闻 / 天气+今日待办 / 本周工作安排（只显周一~周五）
输出 758x1024 8-bit 灰度 PNG 至 photos/；顶部 0-150px 留白给服务的实时时间叠加层。
用法: python render_pages.py   （数据源 frame_data.json）
"""
import json, sys, os, re
from datetime import date, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / 'frame_data.json').read_text('utf-8'))
OUT = ROOT / 'photos'
W, H = 758, 1024
M = 44                      # 左右边距
HEADER_H = 150              # 顶部时间叠加区（服务端绘制）
CONTENT_TOP = 190           # 内容标题起点

F_REG = r'C:\Windows\Fonts\msyh.ttc'
F_BOLD = r'C:\Windows\Fonts\msyhbd.ttc'

def font(size, bold=False):
    path = F_BOLD if bold else F_REG
    if not os.path.exists(path):
        path = F_REG if bold and not os.path.exists(F_BOLD) else path
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

def new_page():
    img = Image.new('L', (W, H), 255)
    return img, ImageDraw.Draw(img)

def title_block(d, text, y=CONTENT_TOP):
    """页标题：粗体 + 底部黑色短条"""
    f = font(48, True)
    d.text((M, y), text, font=f, fill=0)
    bb = d.textbbox((M, y), text, font=f)
    by = bb[3] + 18
    d.rectangle([M, by, M + 96, by + 10], fill=0)
    return by + 10  # 标题块底部 y

PUNCT = '，。、！？；：）】》」"\''

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for ch in text:
        if d.textlength(cur + ch, font=f) <= maxw:
            cur += ch
        else:
            if ch in PUNCT and cur:   # 行首孤标点回拉：标点跟随上一行
                cur += ch
                lines.append(cur); cur = ''
            else:
                lines.append(cur); cur = ch
    if cur: lines.append(cur)
    return lines

def footer(d, text):
    f = font(24)
    d.text((M, H - 62), text, font=f, fill=110)

def trunc_lines(d, text, f, maxw, max_lines):
    ls = wrap(d, text, f, maxw)
    if len(ls) > max_lines:
        ls = ls[:max_lines]
        ls[-1] = ls[-1][:-1] + '…'
    return ls


# ---------- P1 月度待办 ----------
def page_month(d_img):
    img, d = d_img
    month_cn = f"{date.today().month}月"
    yb = title_block(d, f"{month_cn} · 月度待办")
    y = yb + 44
    f_txt, f_small = font(34), font(30)
    items = DATA['month_todos']
    for it in items:
        # 勾选框
        box = 36
        d.rectangle([M, y + 4, M + box, y + 4 + box], outline=0, width=4)
        if it.get('done'):
            d.line([M + 7, y + 4 + box // 2, M + box // 2 - 2, y + 4 + box - 7], fill=0, width=5)
            d.line([M + box // 2 - 2, y + 4 + box - 7, M + box - 6, y + 4 + 9], fill=0, width=5)
        ls = wrap(d, it['text'], f_txt, W - M * 2 - 66)
        ty = y
        for ln in ls:
            d.text((M + 66, ty + 2), ln, font=f_txt, fill=0 if not it.get('done') else 120)
            ty += 46
        y = ty + 34
        if y > H - 140: break
    # 进度
    done = sum(1 for i in items if i.get('done'))
    total = max(1, len(items))
    py = H - 120
    d.text((M, py), f'本月进度 {done}/{total}', font=f_small, fill=0)
    bar_x0, bar_x1, bar_y, bar_h = M + 190, W - M, py + 10, 18
    d.rectangle([bar_x0, bar_y, bar_x1, bar_y + bar_h], outline=0, width=3)
    fill_w = int((bar_x1 - bar_x0 - 6) * done / total)
    if fill_w > 0:
        d.rectangle([bar_x0 + 3, bar_y + 3, bar_x0 + 3 + fill_w, bar_y + bar_h - 3], fill=0)
    footer(d, DATA['note'])


# ---------- P2 热点新闻 ----------
def page_news(d_img):
    img, d = d_img
    yb = title_block(d, '今日热点')
    y = yb + 36
    f_idx, f_txt = font(30, True), font(31)
    maxw = W - M * 2 - 72
    for i, item in enumerate(DATA['news']):
        idx = f'{i+1:02d}'
        d.text((M, y + 2), idx, font=f_idx, fill=130)
        ls = trunc_lines(d, item, f_txt, maxw, 2)
        ty = y
        for ln in ls:
            d.text((M + 72, ty), ln, font=f_txt, fill=0)
            ty += 42
        y = ty + 22
        if y > H - 120 and i < len(DATA['news']) - 1:
            footer(d, f'更多 {len(DATA["news"]) - i - 1} 条未展示 · ' + DATA['news_source'])
            return
    footer(d, DATA['news_source'])


# ---------- P3 天气 + 今日待办 ----------
def page_weather(d_img):
    img, d = d_img
    w = DATA['weather']
    d.text((M, CONTENT_TOP), f"{w['city']} · 今日天气", font=font(34), fill=0)
    # 主温区
    y = CONTENT_TOP + 64
    d.text((M, y), w['temp_now'], font=font(150, True), fill=0)
    num_w = d.textlength(w['temp_now'], font=font(150, True))
    d.text((M + num_w + 10, y + 66), '℃', font=font(56), fill=0)
    cond_w = d.textlength(w['today'], font=font(46, True))
    d.text((W - M - cond_w, y + 22), w['today'], font=font(46, True), fill=0)
    # 右下详情两行
    f_d = font(32)
    l1 = f"最高 {w['temp_high']}℃   最低 {w['temp_low']}℃"
    l2 = w['wind']
    d.text((W - M - max(d.textlength(l1, font=f_d), d.textlength(l2, font=f_d)), y + 96), l1, font=f_d, fill=0)
    d.text((W - M - max(d.textlength(l1, font=f_d), d.textlength(l2, font=f_d)), y + 146), l2, font=f_d, fill=0)
    # 预警带（反白）
    ay = y + 230
    d.rectangle([M, ay, W - M, ay + 78], fill=0)
    d.text((M + 28, ay + 20), w['alert'], font=font(34, True), fill=255)
    # 分隔线 + 今日待办
    dy = ay + 130
    d.rectangle([M, dy, W - M, dy + 4], fill=0)
    d.text((M, dy + 28), '今日待办', font=font(40, True), fill=0)
    y = dy + 100
    for it in DATA['today_todos']:
        d.ellipse([M + 6, y + 16, M + 18, y + 28], fill=0)
        ls = wrap(d, it, font(34), W - M * 2 - 40)
        for ln in ls:
            d.text((M + 40, y), ln, font=font(34), fill=0)
            y += 46
        y += 22
        if y > H - 110: break
    footer(d, DATA['note'])


# ---------- P4 本周工作安排（只显周一~周五，数据层维护 5 行） ----------
def page_week(d_img):
    img, d = d_img
    first, last = DATA['week'][0], DATA['week'][-1]
    yb = title_block(d, f"本周工作安排 {first['date']} – {last['date']}")
    y = yb + 40
    row_h = 125                 # 5 行工作日布局，行高容两行事项
    f_day, f_date, f_it = font(36, True), font(26), font(30)
    for wd in DATA['week']:
        today = wd.get('today', False)
        if today:
            d.rectangle([M, y, M + 176, y + 68], fill=0)
            d.text((M + 18, y + 6), wd['day'], font=f_day, fill=255)
            d.text((M + 18, y + 40), wd['date'], font=f_date, fill=255)
        else:
            d.text((M + 18, y + 6), wd['day'], font=f_day, fill=0)
            d.text((M + 18, y + 40), wd['date'], font=f_date, fill=120)
        # 每个事项独立一行（超长才折行），避免 join 后断词孤行
        items = [i for i in wd['items'] if i and i != '—']
        if items:
            ty = y + 14
            for it in items:
                ls = trunc_lines(d, it, f_it, W - M * 2 - 200, 2)
                for ln in ls:
                    d.text((M + 210, ty), ln, font=f_it, fill=0)
                    ty += 42
        else:
            d.text((M + 210, y + 24), '—', font=f_it, fill=150)
        y += row_h
    footer(d, DATA['note'])


PAGES = [
    ('01_月度待办.png', page_month),
    ('02_热点新闻.png', page_news),
    ('03_天气与今日待办.png', page_weather),
    ('04_本周工作安排.png', page_week),
]

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for name, fn in PAGES:
        img, _ = new_page()
        fn((img, ImageDraw.Draw(img)))
        img.save(OUT / name)
        print(f'[render_pages] {name} ok')
    # 清理旧产物：数字前缀但不在当前页名单中的 png（页面改名后旧图不残留进轮播）
    keep = {name for name, _ in PAGES}
    for p in OUT.glob('*.png'):
        if p.name not in keep and re.match(r'^\d{2}_', p.name):
            p.unlink()
            print(f'[render_pages] removed stale: {p.name}')
    print('[render_pages] done, updated_at =', DATA['updated_at'])
