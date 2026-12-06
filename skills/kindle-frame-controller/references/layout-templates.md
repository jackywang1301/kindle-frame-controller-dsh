# 版式模板库（PIL · 758×1024 · L 灰度）

所有模板通用头部：先 `Image.new('L', (758, 1024), 255)`（白底）或 `0`（黑底）。字体加载器与天气简报完整代码在 assets/gen_demo.py 可直接运行改。

## 字体加载（通用函数）

```python
import os
from PIL import ImageFont
def font(size, bold=False):
    for f in [r'C:\Windows\Fonts\msyhbd.ttc' if bold else r'C:\Windows\Fonts\msyh.ttc',
              r'C:\Windows\Fonts\simhei.ttf', r'C:\Windows\Fonts\simsun.ttc']:
        if os.path.exists(f):
            try: return ImageFont.truetype(f, size)
            except Exception: pass
    return ImageFont.load_default()
```

## 模板一：每日简报（信息密度最高，最常用）

结构：黑底标题栏（130px）→ N 个分区（标题+圆点行）→ 底部脚注线。

```python
img = Image.new('L', (758, 1024), 255); d = ImageDraw.Draw(img)
d.rectangle([0, 0, 758, 130], fill=0)                       # 标题栏
d.text((48, 36), '每日简报  12月6日 星期日', font=font(44, True), fill=255)
sections = [('今日天气', ['晴 3~-6°C', '西北风 3-4 级']),
            ('日程', ['09:30 部门周例会', '14:00 合同审查']),
            ('待办', ['批复制度修订三件套'])]
y = 190
for title, rows in sections:
    d.text((48, y), title, font=font(36, True), fill=0); y += 58
    for r in rows:
        d.ellipse([56, y+12, 68, y+24], fill=0)             # 圆点项目符
        d.text((88, y), r, font=font(28), fill=40); y += 52
    y += 36
d.line([48, 914, 710, 914], fill=120, width=2)              # 脚注线
```

分区数量按内容伸缩（3 个分区约用 700px；超 3 个缩小行距或删减条目）。

## 模板二：欢迎页/说明页

细边框 + 大标题 + 分隔线 + 小字列表（完整代码见 assets/gen_demo.py 的第 1 张）。

关键点：边框 `d.rectangle([12, 12, 746, 1012], outline=0, width=4)`；标题 56 号粗体放 y≈150；说明行 30 号、行距 62。

## 模板三：大字标语（一图一句）

```python
img = Image.new('L', (758, 1024), 0); d = ImageDraw.Draw(img)   # 黑底反白
text = '读书吧'
f = font(120, True)
bb = d.textbbox((0, 0), text, font=f)
d.text(((758-(bb[2]-bb[0]))//2, 430), text, font=f, fill=255)
```

单字可到 160-200 号；两句竖排拆成两次绘制错位 y。名言类内容用此模板（黑底比白底更适合画廊感）。

## 模板四：照片修复型（照片直接上屏的预处理）

用户照片若过曝/过暗，先在服务端管线外手工增强再投：

```python
img = Image.open(src).convert('L')
img = ImageOps.autocontrast(img, cutoff=2)          # cutoff 越大对比越强
# 可选：ImageOps.equalize(img) 完全直方图均衡（黑白照片旧扫描件适用）
```

## 灰阶检查带（贴任何模板底部自检显示质量）

```python
for i in range(16):
    d.rectangle([60+i*42, 950, 60+(i+1)*42-2, 990], fill=round(255*i/15))
```
人眼能分辨相邻色块 = 设备灰阶显示正常。

## 模板五：信息面板四页版式（生产级，2026-12）

完整实现在 `assets/render_pages.py`（月度待办/热点新闻/天气+今日待办/本周工作安排），配套 `assets/frame_data.json` 数据层与 render_server.py v2 的实时时钟叠加。要点：**顶部 150px 必须留白**（服务端画时钟，底图不占）；标题块=48号粗体+96px 黑条；新闻条目=两位序号灰+正文黑，单行截断加 …，wrap 需做行首标点回拉；周程当日整行反白块。验收标准见 SKILL.md 任务六。

实机图像理解验收沉淀的五条版式铁律（2026-12）：
1. **多事项行每事项独立一行**：周程/待办页勿把多个事项 join(' · ') 后整体 wrap——会在事项中途断词留孤行（如"纪要"二字独占一行）；逐事项 trunc_lines，行高预算 125px 容两行
2. **周程只显工作日**：week 数据维护周一~周五 5 行（每日任务滚动时跳过周末），行高随之放大更舒展
3. **月度标题动态生成**：`f"{date.today().month}月"`，勿硬编码"十二月"，跨月自动正确
4. **渲染后清残帧**：删除 photos 下不在当前 PAGES 名单的两位数字前缀旧 PNG（页面改名后旧图不残留进轮播）
5. **上屏前图像理解二道验收**：像素自检（时间区空隙/分隔线）之外，对成品页跑一次图像理解检查重叠/孤行/截断/顶部留白，排版缺陷修完再部署

> AI生成
