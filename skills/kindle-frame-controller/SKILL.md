---
name: kindle-frame-controller
description: "Control a jailbroken Kindle e-ink device as a custom rotating display, via two channels: HTTP slideshow (render server + KUAL frameplayer) and direct SSH push (USBNetwork, scp + eips). Generate content (daily briefings, photo walls, AI artwork, dashboards), render to PW1-spec 758x1024 8-bit grayscale PNG, and manage content/photo count/order/interval. Supports data-driven info-panel mode: JSON data layer + 4-page PIL renderer (month todos / news / weather+today todos / weekly schedule) with server-side real-time clock overlay, plus daily work-log ledger archiving of rotating tasks (worklog.py). Use when user asks to 投放图片到Kindle, Kindle图片轮播, 墨水屏相框, 电子相框, 每日简报上屏, 改Kindle轮播间隔, 添加轮播图片, Kindle信息面板, Kindle时钟, 天气上屏, 新闻上屏, 实时时间显示, 工作台账, 任务台账, 任务存档, SSH连Kindle, 远程刷屏, kindle frame display, e-ink photo frame."
name_cn: Kindle播放控制器
description_cn: 控制越狱 Kindle 做自定义画面轮播——HTTP 轮播与 SSH 直刷双通道，支持数据驱动四页信息面板（待办/新闻/天气/周程）与实时时钟叠加，生成内容渲染为墨水屏规格投放管理。
create_source: super-agent-skill-creator
---

# Kindle Frame Controller（Kindle播放控制器）

把越狱后的 Kindle（PW1，固件 5.3.x）当作"AI 内容画框"，两条通道并存：
- **HTTP 轮播**（任务一二三）：智能体只改电脑端，设备端定时拉 `current.png`——适合照片墙、定期简报
- **SSH 直刷**（任务五）：scp 推图 + eips 刷新，毫秒级生效——适合"立刻放这张"、诊断截屏
- **信息面板**（任务六）：JSON 数据层 + 四页渲染器 + 实时时钟叠加——适合待办/新闻/天气/周程等日常信息常驻轮播

本技能含已实测的渲染服务、KUAL 扩展整包、SSH 推送脚本与 USBNetwork 安装包。

## 前置环境确认（每次任务前做）

1. HTTP 服务是否在跑：`curl http://127.0.0.1:8000/status` 应返回 JSON。没跑 → 用 assets/render_server.py 启动（首次部署见「任务四」）；纯 SSH 任务可跳过此项。
2. 服务目录约定：`<服务目录>\photos\` 为内容源（渲染服务所在目录的 photos/）。
3. 获取本机 IP（写入/核对设备 conf 用）：`Get-NetIPAddress -AddressFamily IPv4`，取非 127/169.254 的第一个。
4. 设备（若涉及）定位：遍历 E:-H: 找 `<盘>:\system\version.txt` 存在者；读 version.txt 判固件。

## 任务一：生成并投放内容（最高频）

流程：**明确主题 → 生成/整理图 → 处理成规格 → 投放 photos 目录 → 可选立即切换**。

投放即生效：文件落 photos/ 后，下一个轮换周期（最长一个 interval）自动进入轮播；想让用户立刻看到，curl 触发 `http://<IP>:8000/next`，或走 SSH 直刷。

### 内容五类与做法

| 类型 | 做法 |
|---|---|
| 照片墙 | 用户提供照片 → 直接拷入 photos/（服务端自动缩放裁切，无需预处理）；按 `01_ 02_ 03_` 前缀控顺序 |
| 每日简报 | 用 PIL 绘制（天气+日程+待办版式代码见 references/layout-templates.md）；数据可现场联网查或问用户 |
| AI 画作 | ImageGen 生成 → 转 758×1024 灰度后投放（必须过灰度管线，见下） |
| 信息图/网页截图 | 渲染或截图后同样过灰度管线 |
| 灰阶/欢迎页测试 | assets/gen_demo.py 有现成模板，可直接跑改 |

### 渲染铁律（PW1 规格，两条通道通用）

- 尺寸 **758×1024**，模式 **L**（8-bit 灰度），PNG
- 缩放策略 cover：`s = max(758/w, 1024/h)` 等比放大居中裁切（render_server.py 的 `render_cover()` 已实现，HTTP 通道投原始图无需预处理）
- 灰度增强：`ImageOps.grayscale()` + `ImageOps.autocontrast(img, cutoff=1)` 提升墨水屏观感
- 自己渲染文字图形时照此管线，勿投 RGB
- 中文字体：Windows 用 `C:\Windows\Fonts\msyh.ttc`（微软雅黑），加粗 msyhbd.ttc，缺失回退 simhei/simsun

## 任务二：轮播管理（HTTP 通道）

| 操作 | 位置 | 说明 |
|---|---|---|
| 增/删帧 | `server\photos\` | 目录里几张就播几张，无上限 |
| 顺序 | 文件名排序 | 建议两位数字前缀 `01_` `02_` |
| 随机 | `server.conf.json` 改 `"order": "random"` | 改后需重启服务进程 |
| 间隔 | `server.conf.json` 的 `interval`（秒） | **双计时器**：设备端 `extensions\frameplayer\frameplayer.conf` 的 `INTERVAL` 必须同步改并重新 Start Online，否则跳帧/重帧 |
| 立即切换 | HTTP `GET /next` | 秒级生效，用户最常用的"换一张" |
| 状态/预览 | HTTP `GET /` 或 `/status` | 手机同 Wi-Fi 可开 |

间隔建议 ≥60 秒（eink 全刷节奏），相框场景 180-300 秒最从容。

## 任务三：Kindle 端操作指引（口头指挥用户）

菜单路径：**书库 → KUAL → FramePlayer**

- **Start Online**：在线轮播（需连 2.4GHz Wi-Fi）；点后约 5 秒出第一帧。循环为"拉取失败跳过、不退出"设计——设备休眠断网后唤醒，Wi-Fi 回连即自动恢复拉取，无需重新点按（仅循环进程被杀或设备重启过才需再点一次）
- **Start Local**：本地轮播（读设备内 `extensions\frameplayer\photos\`，无网兜底）
- **Test Pull**：单发测试。**出图后闪回主页是正常现象**（KUAL 退出重绘覆盖 eips 画面，单发必被覆盖），不代表失败——只有显示 `PULL FAILED` 才是故障
- **Stop**：停止并恢复自动休眠
- 触屏会临时调出系统 UI，下一刷新周期图片自动回来；急则重进 KUAL 点 Start Online

## 任务四：从零搭建（新电脑/新 Kindle）

新服务端（HTTP 通道）：
1. 复制 `assets/render_server.py` 到 `<目录>\server\`，旁建 `photos\`；信息面板模式额外复制 `render_pages.py` + `frame_data.json`（见任务六）
2. `python render_server.py`（依赖 Pillow；8000 端口需空闲）
3. 放行防火墙：管理员执行 `New-NetFirewallRule -DisplayName 'Kindle Frame Server 8000' -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow`
4. 建议做双击启停 .cmd：检测 `Get-NetTCPConnection -LocalPort 8000 -State Listen`，无则后台启动 python

新 Kindle（须已越狱+KUAL，参见 kindle-jailbreak 技能）：
1. 复制 `assets/kindle-extension\` 内容到 `<Kindle>\extensions\frameplayer\`，注意保持子目录结构：`bin\frameplayer.sh`、`photos\*.png`
2. **config.xml 必须存在**于扩展根，否则 KUAL 扫不到扩展（经典坑）
3. 编辑设备端 `frameplayer.conf` 的 SERVER_URL 为电脑当前 IP（如 `http://192.168.1.8:8000/current.png`）
4. 安全弹出 → KUAL → FramePlayer → Test Pull 验收

脚本硬性红线：写入设备的 .sh 与 usbnet 配置必须 **LF 换行（零 CR）**，frameplayer.sh 还须纯 ASCII；任何一条违反则 busybox/ash 静默拒跑。PowerShell 写文件后用字节数组验证 CR 数为 0。

## 任务五：SSH 直刷模式（AI 实时推送，硬核通道）

### 开通步骤（一次性）

1. **装 USBNetwork**（须已越狱+KUAL+MRPI）：取 `assets/usbnet-setup/Update_usbnet_0.22.N_install_touch_pw.bin`（Touch/PW1 专用，勿用 pw2_and_up 版）放入 `mrpackages\` → KUAL → **MR Installer → Install MR Packages** → 等自动重启。备用路径：bin 放 U 盘根目录 → 设置 → 更新您的Kindle
2. **电脑生成密钥**（无密钥时）：`ssh-keygen -t ed25519 -f $env:USERPROFILE\.ssh\kindle_ed25519 -N '""' -C kindle-frame`；公钥模板在 `assets/ssh/authorized_keys`
3. **插 USB 写设备配置**（U 盘根 `usbnet\etc\`）：
   - 覆盖 `authorized_keys` 为本机公钥——**root 在 FW≥5.3 锁定，Wi-Fi 模式强校验密码而锁定账户密码登录必败，公钥是唯一通道**
   - 改 `config` 两项：`USE_WIFI="true"`、`USE_WIFI_SSHD_ONLY="true"`。**该文件是 shell 脚本，必须 LF 换行，禁用记事本编辑**
   - 详细清单见 `assets/usbnet-setup/README.txt`
4. **启用**：KUAL → **USBNetwork → Toggle USBNetwork**（搜索命令 `;un` 在无 dispatch 的老固件无效，一律走 KUAL 菜单）
5. **找 IP**：`assets/ssh/find_kindle.ps1`（并发扫 192.168.1.0/24 的 22 端口并自动验证，结果写 kindle_ip.txt）；也可查路由器后台
6. **验证**：`ssh -i $env:USERPROFILE\.ssh\kindle_ed25519 root@<ip> "echo ok"`

### 日常直刷

```powershell
# 一键：推图 + 全刷上屏（参数 -NoFull 局刷不清残影、-KindleIp 临时指定）
assets\ssh\ssh_display.ps1 -Image <758x1024灰度png路径>
```

直接命令形态（跨平台）：

```bash
scp -i <key> image.png root@<kindle_ip>:/tmp/frame.png
ssh -i <key> root@<kindle_ip> "eips -f -g /tmp/frame.png"   # -f 全刷防残影
```

### SSH 通道的额外能力（诊断向）

- 设备截屏：`ssh root@ip "fbgrab /tmp/s.png"` 后 scp 拉回，确认设备实际显示内容
- 状态读取：`grep -m1 Kindle /etc/prettyversion.txt`、`lipc-get-prop com.lab126.powerd ...`
- 任何 KUAL 不便的操作可远程执行；动系统文件前先 `mount -o rw,remount /`

安全注意：SSH 开启后设备局域网内可达 root 端口，仅限可信家庭网络；公钥勿提交公开仓库；长期不用时 KUAL 里 Toggle 回去。

## 任务六：信息面板模式（数据驱动四页轮播 + 实时时钟，2026-12 新增）

生产级实例已实机验证：四页「月度待办 / 热点新闻 / 天气+今日待办 / 本周工作安排」，每页顶部实时「YYYY年MM月DD日 星期X + HH:MM」大字时钟。周程页可只显周一~周五（数据层 week 维护 5 行工作日，渲染层每事项独立一行）。

### 三层架构（assets/ 均为产线实品）

| 层 | 文件 | 职责 |
|---|---|---|
| 数据层 | `frame_data.json` | 天气/新闻/待办/周程结构化数据；智能体只改它 |
| 渲染层 | `render_pages.py` | 读 JSON → 四页底图（758×1024 L，**顶部 150px 留白**）落 photos/ |
| 服务层 | `render_server.py` v2 | 响应 /current.png 时现场叠加实时时间与页码标签，永不烙死 |

### 关键设计（为什么这样而不那样）

- **时间不烙死在底图**：烙死 1 分钟后就过期。服务端每次响应现场叠加，配合设备 60 秒拉取，时钟最多滞后 1 分钟
- **换页由拉取驱动**：advance() 只在距上次 ≥ hold 秒（默认 45）才翻页，浏览器预览/额外请求不会打乱设备节奏
- **时间区白底黑字 + 底部粗分隔线**：任何底图上均可读；渲染层顶部留白 150px，两区永不重叠（时钟 66 号粗体不会压线）
- **conf 双键**：`{"interval":60,"order":"sequential","hold":45}`；设备端 frameplayer.conf 的 INTERVAL 必须同步 60（改后重新 start_online）
- **渲染层防孤标点**：wrap() 对行首标点做回拉，长标题单行截断加省略号（9 条新闻一页放下）

### 数据更新三步（无需重启服务）

```powershell
# 1 改 frame_data.json（或对话式更新：用户说「今日待办改为…」）
# 2 重渲染四页
python render_pages.py
# 3 触发底图重读
curl http://127.0.0.1:8000/render_base
```

### 定时更新体系（多任务模板，已实机运行）

| 任务 | cron | 职责 |
|---|---|---|
| 全量数据更新 | `20 8 * * 1-5` | 联网搜当日天气+热点 → 写 frame_data.json（week 日期过期时滚动为**下个周一~周五 5 行**，各工作日既有 items 沿用）→ render_pages.py → curl /render_base → 检查 /status（服务挂了 Start-Process 重启 python render_server.py，工作目录=server 目录） |
| 轻量新闻刷新 | `0 8-18 * * 1-5` | 每小时整点（08:00–18:00，18:00 为收盘终版）：只联网搜热点 → **仅更新 news / news_source / updated_at** → 重渲染 → /render_base |
| 台账归档 | `30 8 * * 1-5` | 跑 worklog.py（见任务七），排在全量更新之后恰好捕捉当日任务移出事件 |

**只在工作日跑（2026-12 新增）**：cron 一律带 `1-5` 限工作日，但节假日（元旦/春节/国庆等落在周一~周五）cron 拦不住，**必须再加脚本门禁**——每个定时任务第一步先跑：

```powershell
python is_workday.py            # 0=工作日 / 1=休息日 / 2=参数错误
# 输出单行：WORK 2026-12-09 周三 ｜ REST 2026-12-12 周六（周末）｜ REST 2026-10-01 周四（法定节假日）
```

退出码 **1 时立即结束本轮**：不联网、不改 JSON、不渲染、不记账、不推云盘，只回一句「今日休息，跳过」。口径与 worklog.py 的 `is_rest()` 完全一致（workdays 优先 → holidays → 周末），依据同目录 `holidays.json`（国办发明电〔2025〕7 号，含 2026 全年 33 个假日与 6 个调休上班日）。**跨年必更新**：每年 11 月国务院发次年安排后替换 holidays.json，脚本在年份不匹配时会告警「仅覆盖 XXXX 年，结果可能误判」。

调休上班日（周六/周日但算工作日）脚本判 WORK；若 cron 已限 `1-5`，那天不会触发——需要那天也更新时，把该任务 cron 的 `1-5` 去掉（脚本门禁照样生效，非工作日仍会跳过）。

**多任务写同一 JSON 的铁律**：轻量任务只动自己的字段，其余字段一律保持不动——否则整文件重写会用任务运行时刻的旧数据覆盖其他任务的更新。task_prompt 里必须显式写明「仅更新 X 字段，其余保持不动」。

### 新部署验收要点

1. `/status` 返回四页清单与 conf 正常
2. 连拉两次 /current.png（间隔 >45s）应先后指向第 1、2 页；时间区像素自检：y[130..144] 空隙带全白、y[146..150] 分隔线全黑
3. 设备 start_online 后 SSH `fbgrab` 截屏确认时钟、页码与内容（时间区与内容区以粗横线分界）

## 任务七：工作任务台账（轮播任务历史存档，2026-12 新增）

轮播数据里的任务是临时快照（每日更新即滚动覆盖），本任务把今日待办/周待办/月度待办**每日摘取归档**，形成可追溯台账。

### 资产与数据流

- `assets/worklog.py` → 部署到 server 目录运行
- 数据流：`frame_data.json`（today_todos + week items + month_todos）→ `server\..\工作台账.csv`（台账放项目根，与 server 同级）
- CSV 为 UTF-8 BOM，Excel 双击直开；字段：`首次记录,最后记录,类型,事项,状态,备注`

### 状态机（脚本已实现）

| 场景 | 台账动作 |
|---|---|
| 新任务出现 | 新增行，状态=进行中（月待办 done:true 直接记已完成） |
| 持续在播 | 刷新「最后记录」日期，不新增行（去重键=类型+事项） |
| 今日/周任务从数据消失 | 状态→已移出轮播，备注记最后在播日期 |
| 月待办标记 done | 状态→已完成；done 又被撤回 → 恢复进行中并备注 |
| 已移出任务再次出现 | 恢复进行中，首末日期如实保留 |

### 运行与定时

```powershell
python worklog.py   # 幂等，重跑不重复；首跑生成全量初始台账
```

**休息日不入库**：`is_rest(d)` 判为休息日（周末 / `holidays.json` 的 holidays）时整轮跳过——不新增、不刷新「最后记录」、不记「已移出」。周末过后周一重跑，周五的任务若已从数据层撤下，会一次性记为「已移出轮播」，备注注明最后在播日期。调休上班日（workdays）照常记账。历史上手工写入的休息日行可用 `python worklog.py --prune-rest-days` 清理（打印删了哪几行，幂等）。

定时：每日 08:30（数据全量更新之后跑），cron `30 8 * * 1-5`，**第一步先 `python is_workday.py` 门禁**（退出码 1 → 直接跳过）。task_prompt 要点：先判工作日照常跑 worklog.py，按输出汇报新增/完成/移出。

验收：首跑行数 = 三类任务数之和；重跑行数不变；人为删掉 frame_data 一条待办再跑，该行状态应变「已移出轮播」。

## 排障

完整排障表见 [references/troubleshooting.md](references/troubleshooting.md)。高频六条：

- PULL FAILED（HTTP）→ 按 Wi-Fi（须 2.4GHz、信道 1-11）→ 服务（127.0.0.1:8000 通否）→ 防火墙顺序查
- ssh "Permission denied"（SSH）→ 公钥没装进 `usbnet\etc\authorized_keys`，或 config 含 CRLF；root 锁定设备不存在"输对密码"选项
- KUAL 里看不到 FramePlayer / USBNetwork → 对应扩展目录缺 config.xml / 装包未成功
- 电脑 IP 变了 → HTTP 模式改设备端 conf；SSH 模式重跑 find_kindle.ps1（根治：路由器绑定静态 IP）
- 时钟不更新/停在旧时间（信息面板）→ /status 无 server_time 字段即服务还是 v1；设备端 INTERVAL 须同步 60 并重新 start_online
- 屏幕停更/SSH 突然失联（曾正常运转）→ 多为设备休眠断 Wi-Fi，唤醒即自愈（循环是"拉取失败跳过"设计），详见排障表
