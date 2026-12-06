# 上架 / Submission

这个包符合 [awesome-dsh-plugin](https://github.com/awesome-dsh-plugin/awesome-dsh-plugin) 的收录要求：`package.json` 声明了 `dsh.bundle.patch`，仓库里有真实可跑的实现，安装不需要构建步骤（纯 ESM，`index.js` 直接可用）。

## 一条目 = 一个 YAML 文件

向 `awesome-dsh-plugin` 提 PR，只加**一个**文件：

`data/plugins/<owner>__kindle-frame-controller-dsh.yml`

```yaml
url: https://github.com/<owner>/kindle-frame-controller-dsh
name: <owner>/kindle-frame-controller-dsh
category: skill
description:
  en: A DSH bundle that gives the agent a skill for driving a jailbroken Kindle e-ink reader as a rotating display — content generation, 758x1024 grayscale rendering, an HTTP slideshow server, SSH push, a four-page info panel and a work-log ledger.
  zh: 把越狱 Kindle 电子书阅读器当轮播屏用的 DSH bundle 技能：内容生成、758×1024 灰度渲染、HTTP 轮播服务、SSH 直刷、四页信息面板与工作台账。
icon: https://raw.githubusercontent.com/<owner>/kindle-frame-controller-dsh/main/assets/icon-180.png
```

要改的只有三处：`<owner>` 换成你的 GitHub 用户名，文件名同步成 `<owner>__kindle-frame-controller-dsh.yml`。

## 可选项

- **预构建包**（仓库无法从源码安装时才必需）：把 `pnpm pack` 出的 tgz 附到 GitHub Release，再加一行
  `tarball: https://github.com/<owner>/kindle-frame-controller-dsh/releases/download/v1.0.0/kindle-frame-controller-dsh-1.0.0.tgz`
- **截图**：仓库根放 `screenshots.json`，列出 1–8 张仓库内图片路径。
- **npm**：发到 npm 后市场会自动按 `repository` 字段关联，条目里**不写** `npm:` 字段（会被校验拒绝）。

## 硬性门槛

| 门槛 | 本包状态 |
| --- | --- |
| `package.json` 声明 `dsh.bundle` | ✅ `dsh.bundle.patch: ./cordis.patch.yml` |
| 仓库创建满 1 天 | ⬜ 新建仓库后需等待 |
| 真实可用代码（非占位） | ✅ 提供 skill provider 与完整技能资产 |
| 仓库加 `dsh-plugin` topic | ⬜ 建仓后添加 |
| 描述属实、不带营销词 | ✅ 见上 |

## 安装命令（收录后读者看到的就是它）

```sh
dsh plugin --profile web add github:<owner>/kindle-frame-controller-dsh
```
