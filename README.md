# kindle-frame-controller-dsh

一个 DeepSeek Harness **bundle**，把「Kindle 播放控制器」技能打包成可一键安装的插件行 —— 装完即多一个 `kindle-frame-controller` 技能，不用手工往 `~/.dsh/skills` 里拷文件。

A DSH bundle that ships the **Kindle frame controller** skill: a jailbroken Kindle (PW1, 758×1024) as a rotating information display — content generation, PNG rendering, HTTP slideshow, SSH push, and a four-page info panel driven by a JSON data layer.

---

## 它做什么 / What it does

装上之后，agent 获得一项技能 `kindle-frame-controller`，覆盖七类任务：

| 任务 | 能力 |
| --- | --- |
| 生成内容 | 每日简报、照片墙、AI 画作、数据看板，渲染为 758×1024 8-bit 灰度 PNG |
| 轮播管理 | HTTP 渲染服务（`render_server.py`）+ KUAL `frameplayer` 扩展，按间隔轮播 |
| Kindle 端部署 | KUAL 扩展安装指引、`config.xml` / `menu.json` / `frameplayer.sh` 现成文件 |
| 从零搭建 | 渲染服务、目录结构、`server.conf.json` 配置、定时刷新 |
| SSH 直刷 | USBNetwork + `scp` + `eips -f -g`，不依赖 KUAL |
| 信息面板 | 数据层 `frame_data.json` + 四页渲染器（月历待办 / 新闻 / 天气+今日待办 / 周程） |
| 工作台账 | `worklog.py` → `工作台账.csv`，幂等记录任务状态 |
| 工作日门禁 | `is_workday.py` 判周末/法定节假日/调休上班日，非工作日跳过更新与记账 |

包内含：`render_server.py`、`render_pages.py`、`worklog.py`、`is_workday.py`、`csv_to_xlsx.py`、`gen_demo.py`、`frame_data.json`、KUAL 扩展（含 SSH 诊断版）、`ssh/` 脚本、USBNetwork 安装包，以及 `references/layout-templates.md`、`references/troubleshooting.md`。

技能正文在查找时从 `skills/kindle-frame-controller/SKILL.md` 读取，资源按相对路径解析，因此包内这份就是唯一真源。

## 安装 / Install

**应用内**：*插件 → 添加插件* → 选这个目录。

**Agent**：`plugin_manager`，`action: install_bundle`，`target` 填包的绝对路径（会执行插件代码，需要 Full access 或审批）。

**命令行**（直接从仓库源码装，无构建步骤）：

```sh
dsh plugin --profile web add github:<owner>/kindle-frame-controller-dsh
# 锁定 commit 更稳妥
dsh plugin --profile web add github:<owner>/kindle-frame-controller-dsh#<sha>
# 或本地打包后装
pnpm pack && dsh plugin --profile web add ./kindle-frame-controller-dsh-1.1.0.tgz
```

装好后新开会话即可看到技能；已开会话沿用启动时的版本。

## 优先级 / Precedence

provider 以 rank `600` 注册，与 Harness 自带技能同级；`~/.dsh/skills/kindle-frame-controller`（rank `400`）会盖住它。这是刻意设计：本地副本拿来做实验、包拿来做分发。

## 前提 / Requirements

- 越狱 Kindle Paperwhite 1 代（固件 5.3.x）+ KUAL；屏幕 758×1024，8-bit 灰度 PNG。
- 渲染服务跑在 Windows 主机：Python 3 + Pillow。
- SSH 通道需要局域网或 Tailscale 可达；USBNetwork 通道需要相应插件。
- 设备端 shell 脚本必须是 LF、纯 ASCII，路径用绝对路径（`/usr/sbin/eips`）。

## 目录 / Layout

```
index.js                         skill provider（读 SKILL.md 并注册到 ctx.skills）
cordis.patch.yml                 bundle 补丁：插入行 kindle-frame-skill
skills/kindle-frame-controller/   SKILL.md + assets/ + references/
locale/{en,zh}.json              插件列表里的标题/描述
docs/DETAIL.md                   详情页
docs/SUBMISSION.md               上架提交说明
icon.svg                         列表图标
```

## 许可 / License

MIT，见 [LICENSE](LICENSE)。
