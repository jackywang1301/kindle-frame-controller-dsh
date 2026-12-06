# Kindle 播放控制器（kindle-frame-controller-dsh）

把越狱后的 Kindle（Paperwhite 1 代，固件 5.3.x）当作电子墨水相框用：内容由电脑端生成并渲染成 758×1024 的 8 位灰度 PNG，设备端定时拉取并刷新。安装本包后，**技能会出现在 DSH 的技能目录里**，之后用自然语言在会话中即可管理内容与轮播。

## 能做什么

| 能力 | 说明 |
|---|---|
| 投放内容 | 照片墙、每日简报、AI 画作、信息图、灰阶测试页；落进 `photos/` 即自动进入轮播 |
| 轮播管理 | 通过 HTTP 改间隔、顺序（顺序/随机）、图片数量；`/next` 立即切下一张 |
| 信息面板 | JSON 数据层 + 四页 PIL 渲染器：本月待办 / 新闻 / 天气+今日待办 / 本周日程，服务端叠加实时时钟 |
| 工作台账 | `worklog.py` 把轮播过的事项归档进 `工作台账.csv`（UTF-8 BOM，可双击 Excel 打开，幂等重跑不重复） |
| 两条投放通道 | HTTP 定时拉取（常态轮播）；SSH 直刷（`scp` + `eips`，毫秒级生效，适合立刻换屏与排障） |

技能正文给出六项任务、两条通道的完整步骤与六类常见故障的排查顺序；随包附带既可直接使用的渲染服务、KUAL 扩展整包、SSH 推送脚本、USBNetwork 安装包与版式模板代码。

## 包内结构

```
index.js                                 技能注册入口（向 DSH 技能注册表注册 kindle-frame-controller）
cordis.patch.yml                         bundle 补丁：插入 kindle-frame-skill 行
skills/kindle-frame-controller/          技能本体（SKILL.md + 指令与资源）
  ├─ SKILL.md                            六项任务的操作说明（模型实际加载的正文）
  ├─ assets/                             render_server.py、render_pages.py、worklog.py、csv_to_xlsx.py、
  │                                      gen_demo.py、frame_data.json、kindle-extension/、ssh/、usbnet-setup/
  └─ references/                         layout-templates.md（版式代码）、troubleshooting.md（排障）
locale/{en,zh}.json                      插件列表里的标题与描述
docs/DETAIL.md                           本文件
icon.svg                                 列表图标
```

## 怎么用

安装后无需额外命令，直接在会话里说需求即可，例如：

- 「把 D:\照片 里这 20 张图投到 Kindle，每 90 秒换一张，按文件名顺序」
- 「加一页今天的天气和待办到信息面板」
- 「现在立刻放这张图（SSH 直刷）」
- 「把今天做过的事记进工作台账」

## 前提与限制

- **设备**：需已越狱的 Kindle PW1 + KUAL；非 PW1 需按分辨率重算渲染规格，分辨率写死为 758×1024 会影响观感。
- **电脑端**：Windows + PowerShell；Python 3 与 Pillow（渲染服务、信息面板需要）；服务默认监听 8000 端口。
- **SSH 通道**：依赖 USBNetwork 与设备侧 `authorized_keys`，只在局域网或 Tailscale 内可用；密钥留在本机，包内不含任何私钥。
- **灰度规格**：PNG 必须是 8 位灰度、无透明通道、758×1024，否则设备上出现黑块或画面被裁；技能正文给了转换管线。
- 包内 `assets/usbnet-setup/*.bin` 约 15 MB，是给设备的固件安装包，不参与运行时代码。

## 版本

- 1.0.0 — 首次发布：技能正文 15212 字符（任务一至七），含信息面板四页渲染、工作台账与三档定时刷新。
