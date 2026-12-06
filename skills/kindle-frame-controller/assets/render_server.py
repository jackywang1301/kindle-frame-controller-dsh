#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kindle 墨水屏相框渲染服务 v2：
- 内容轮换：按 /current.png 请求推进（最小驻留 hold 秒），与设备拉取节奏天然同步
- 实时时间：每次响应在顶部叠加「YYYY年MM月DD日 星期X + HH:MM」，不烙死在底图
- 接口不变：/current.png /next /status 以及 / 预览页
"""
import json, os, sys, time, threading, random, io, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime
from PIL import Image, ImageOps, ImageDraw, ImageFont

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).parent
PHOTOS = ROOT / 'photos'
CACHE = ROOT / '_cache'
CONF = ROOT / 'server.conf.json'
W, H = 758, 1024
HEADER_H = 150          # 实时时间叠加区高度
WEEKDAYS = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']

def load_conf():
    default = {'interval': 60, 'order': 'sequential', 'hold': 45}
    if CONF.exists():
        try: default.update(json.loads(CONF.read_text('utf-8')))
        except Exception: pass
    return default

STATE = {'idx': -1, 'current': None, 'files': [], 'last_advance': 0.0, 'lock': threading.Lock()}
EXTS = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif')

def font_candidates():
    for f in [r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf', r'C:\Windows\Fonts\simsun.ttc']:
        if os.path.exists(f): return f
    return None

def render_cover(img: Image.Image) -> Image.Image:
    # 已是目标规格的灰度图直接返回（保留信息页像素设计）
    if img.size == (W, H) and img.mode == 'L':
        return img
    w, h = img.size
    s = max(W / w, H / h)
    img = img.resize((round(w * s), round(h * s)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    img = img.crop((x, y, x + W, y + H))
    img = ImageOps.grayscale(img)
    img = ImageOps.autocontrast(img, cutoff=1)
    return img

def page_files():
    return sorted([p for p in PHOTOS.iterdir() if p.suffix.lower() in EXTS]) if PHOTOS.exists() else []

def page_label(name: str) -> str:
    stem = Path(name).stem
    return re.sub(r'^\d+_', '', stem)

def make_placeholder():
    img = Image.new('L', (W, H), 255)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W-8, H-8], outline=0, width=3)
    fpath = font_candidates()
    try:
        f1, f2 = ImageFont.truetype(fpath, 44), ImageFont.truetype(fpath, 30)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    for line, f, y in [('Kindle Frame', f1, 420), ('photos/ 目录暂无图片', f2, 500), ('把任意图片放进去即可', f2, 560)]:
        bb = d.textbbox((0, 0), line, font=f)
        d.text(((W - (bb[2]-bb[0])) // 2, y), line, font=f, fill=0)
    return img

def advance(force=False):
    """推进一页；受最小驻留 hold 限制（force=True 跳过，用于 /next 与启动）"""
    conf = load_conf()
    hold = max(10, int(conf.get('hold', 45)))
    now = time.time()
    if not force and now - STATE['last_advance'] < hold:
        return
    with STATE['lock']:
        files = page_files()
        if not files:
            STATE['current'] = None
            return
        n = len(files)
        if conf['order'] == 'random':
            STATE['idx'] = random.randrange(n)
        else:
            STATE['idx'] = (STATE['idx'] + 1) % n
        src = files[STATE['idx']]
        try:
            img = Image.open(src)
            if getattr(img, 'n_frames', 1) > 1:
                img.seek(0)
            if img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')
            base = render_cover(img)
        except Exception as e:
            print('[render] open fail:', src.name, e, flush=True)
            return
        STATE['current'] = src.name
        STATE['files'] = [p.name for p in files]
        STATE['last_advance'] = now
        # 底图落盘缓存（无时间层）
        base.save(CACHE / 'base.png')

def load_base() -> Image.Image:
    f = CACHE / 'base.png'
    if f.exists():
        try: return Image.open(f).convert('L')
        except Exception: pass
    if STATE['current']:
        try:
            return render_cover(Image.open(PHOTOS / STATE['current'])).convert('L')
        except Exception: pass
    return make_placeholder()

def overlay_time(img: Image.Image) -> Image.Image:
    """顶部叠加实时时间：YYYY年MM月DD日 星期X / HH:MM（粗大）"""
    img = img.copy()
    d = ImageDraw.Draw(img)
    fpath = font_candidates()
    fpath_b = r'C:\Windows\Fonts\msyhbd.ttc'
    if not os.path.exists(fpath_b): fpath_b = fpath
    try:
        f_date = ImageFont.truetype(fpath, 32)
        f_time = ImageFont.truetype(fpath_b, 66)
        f_tag = ImageFont.truetype(fpath, 25)
    except Exception:
        f_date = f_time = f_tag = ImageFont.load_default()
    now = datetime.now()
    date_str = now.strftime('%Y年%m月%d日') + ' ' + WEEKDAYS[now.weekday()]
    time_str = now.strftime('%H:%M')
    # 白色底带（保证任何底图上均可读）
    d.rectangle([0, 0, W, HEADER_H - 4], fill=255)
    d.text((44, 16), date_str, font=f_date, fill=0)
    d.text((44, 52), time_str, font=f_time, fill=0)
    # 右下角页码标签
    labels = STATE.get('files') or []
    cur = STATE.get('current')
    if labels and cur and cur in labels:
        tag = f"{labels.index(cur)+1}/{len(labels)} {page_label(cur)}"
        d.text((W - 44 - d.textlength(tag, font=f_tag), 104), tag, font=f_tag, fill=110)
    # 分隔粗线
    d.rectangle([0, HEADER_H - 4, W, HEADER_H], fill=0)
    return img

def serve_current_png() -> bytes:
    advance()               # 达到 hold 即换页（与设备拉取节奏同步）
    img = overlay_time(load_base())
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=False)
    return buf.getvalue()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, ctype, body):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        url = self.path.split('?')[0]
        if url in ('/', '/index.html'):
            conf = load_conf()
            self._send(200, 'text/html; charset=utf-8',
                '<meta http-equiv="refresh" content="30"><h3>Kindle Frame Server v2</h3>'
                f"<p>current: {STATE['current']}<br>interval: {conf['interval']}s hold: {conf.get('hold',45)}s</p>"
                '<img src="/current.png" style="width:379px;border:1px solid #888">')
        elif url == '/current.png':
            try:
                self._send(200, 'image/png', serve_current_png())
            except Exception as e:
                print('[render] serve error:', e, flush=True)
                self._send(503, 'text/plain', b'not ready')
        elif url == '/status':
            files = [p.name for p in page_files()]
            conf = load_conf()
            self._send(200, 'application/json; charset=utf-8',
                json.dumps({'current': STATE['current'], 'photos': files,
                            'conf': conf, 'server_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
                           ensure_ascii=False).encode('utf-8'))
        elif url == '/next':
            advance(force=True); self._send(200, 'text/plain', b'ok')
        elif url == '/render_base':   # 手动触发一次底图重读（内容更新后无需重启服务）
            advance(force=True); self._send(200, 'text/plain', b'ok')
        else:
            self._send(404, 'text/plain', b'not found')

if __name__ == '__main__':
    PHOTOS.mkdir(exist_ok=True); CACHE.mkdir(exist_ok=True)
    advance(force=True)
    print(f'[render] v2 serving on 0.0.0.0:8000  photos={len(page_files())} '
          f"current={STATE['current']} hold={load_conf().get('hold',45)}s", flush=True)
    ThreadingHTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
