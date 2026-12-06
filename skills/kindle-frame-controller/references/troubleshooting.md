# 排障手册（Kindle Frame Player 全链路）

链路：Kindle(Wi-Fi) ← HTTP ← 电脑服务(8000) ← photos/；SSH 通道：电脑 ⇄ sshd(22) ⇄ eips。沿链路顺序定位。

## 故障速查表

| 症状 | 原因 | 处置 |
|---|---|---|
| Test Pull 显示 PULL FAILED | ①Wi-Fi 未连/隔离 ②服务没跑 ③防火墙拦截 | 按序：设置→无线确认连接；电脑 `curl 127.0.0.1:8000/status`；管理员加防火墙规则 `New-NetFirewallRule -DisplayName 'Kindle Frame Server 8000' -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow` |
| Test Pull 出图但闪回主页 | KUAL 退出时框架重绘覆盖 eips 单帧画面 | **正常现象非故障**；直接 Start Online（后台循环常驻，无人再覆盖） |
| KUAL 菜单里没有 FramePlayer | `extensions\frameplayer\` 缺 **config.xml** | 从 assets/kindle-extension 补拷 config.xml，重新打开 KUAL |
| 插 USB 只见 0GB 空卷 | 设备未进 USB 存储模式 | 拔线→唤醒→重插；仍不行则重启设备后再插 |
| 长时间不换图 | 间隔未到 / photos 无新图 / 双计时器不同步 | curl /next 验证；核对 server.conf.json 的 interval 与设备 conf 的 INTERVAL 是否同值 |
| 跳帧或重帧 | 服务端 interval 与设备端 INTERVAL 不一致 | 两边改成同值，设备端改后重新 Start Online |
| 电脑 IP 变化后全部 PULL FAILED | 路由器重分了 IP | `Get-NetIPAddress` 查新 IP → 改设备 conf 的 SERVER_URL → 重新 Start Online；根治：路由器给电脑绑静态 IP |
| 连不上 2.4GHz Wi-Fi | PW1 不支持 5GHz；信道 12/13 不认 | 路由器确保有 2.4G SSID，信道设 1-11；双频合一的路由器可能需拆分 SSID |
| 手机也打不开 8000 预览 | 防火墙/不同网段/AP 隔离 | 同 PULL FAILED 排查；路由器关闭 AP 隔离/无线隔离 |
| 本地模式不放新图 | 本地模式读设备内 photos，不联网 | 换图需 USB 拷入 `extensions\frameplayer\photos\` |
| 脚本点了没反应 | .sh 含 CR 或非 ASCII（busybox 静默拒跑） | 重写脚本：LF 换行 + 纯 ASCII；PowerShell 写后验证 `(bytes | ? {$_ -eq 13}).Count` 为 0 |
| 触屏无响应像死机 | 轮播进程运行中主界面被占 | 正常；顶部下滑或电源键唤醒调出系统 UI；Stop 可完全退出 |
| 轮播中 Kindle 自动锁屏 | preventScreenSaver 未生效或被 Stop 重置 | Start Online/Local 启动时自动置 1；手动补：`lipc-set-prop com.lab126.powerd preventScreenSaver 1` |
| 屏幕停更/SSH 突然失联（此前运转正常） | 设备屏幕休眠 → Wi-Fi 关闭（preventScreenSaver 可能被系统或 Stop 重置）；frameplayer 循环是"wget 失败跳过该轮"设计，进程不死 | 唤醒设备（按键/触摸）→ Wi-Fi 自动回连 → 等 1~2 个 INTERVAL 屏幕自愈；超 2 分钟仍停更才 KUAL → Start Online；验证恢复：/status 的 server_time 在走、SSH fbgrab 截屏比对 |

## SSH 通道排障（任务五）

| 症状 | 原因 | 处置 |
|---|---|---|
| ssh "Permission denied (publickey)" | 公钥没装/装错位置；FW≥5.3 root 锁定且 Wi-Fi 模式强制认证 | 确认 U 盘 `usbnet\etc\authorized_keys` 内容 = `~/.ssh/kindle_ed25519.pub` 整行；SSH 直接连同 USB 模式下先测（USB 模式任意密码可登，验证 sshd 本身健康） |
| config 改完后 sshd 起不来 | config 含 CRLF（记事本编辑） | 用支持 LF 的编辑器重存（VSCode/Notepad++）；验证：`($bytes \| ? {$_ -eq 13}).Count` 为 0 |
| `;un` 搜索命令无反应 | 老固件 bridge 无 dispatch，所有搜索命令失效 | 正常；一律 KUAL → USBNetwork → Toggle USBNetwork |
| find_kindle.ps1 扫不到 | SSH 未启用 / 不在 192.168.1.x 段 / AP 隔离 | KUAL 里确认已 Toggle；换参数 `-Subnet <实际网段>`；路由器关 AP 隔离；查路由器后台设备列表 |
| 扫不到 22 且 ARP/ICMP 均无 Amazon OUI MAC（F0:xx/28:EF:01 等），sshd.pid 却存在 | **复合根因**：①Toggle 是启停开关（SSHD_ONLY 模式下 pid 文件存在即执行停止），反复点击最终停在停止态 ②设备休眠时 Wi-Fi 关闭，ping/ARP/22 全无响应 | 只按一次 Toggle，等 10s 再验证；设备须保持唤醒；一键诊断修复：部署 extensions/sshdiag 扩展后 KUAL 一键跑（重启 sshd + 屏显 IP），日志在 /mnt/us/kb_sshdiag.log |
| ssh 执行 `eips` 报 "not found" | 非交互 SSH 会话 PATH 不含 /usr/sbin | 用绝对路径 `/usr/sbin/eips -f -g /tmp/xx.png`；同理其他系统工具（iptables 等）首次裸调用失败时换绝对路径 |
| find_kindle.ps1 报 `op_Addition` 连环失败或 `Unexpected token '}'`，但 PSParser 验证 0 错误 | PS1 含中文注释且为 UTF-8 **无 BOM**，Windows PowerShell 5.1 按 ANSI/GBK 解析，中文字节序列吞掉大括号导致解析错乱 | 重存 UTF-8 with BOM：`[IO.File]::WriteAllText($p, $c, (New-Object Text.UTF8Encoding($true)))`，验证前 3 字节为 `239 187 191`；**含中文的 PS1 必须 BOM**（红线） |
| find_kindle.ps1 需要累积并发任务 | 在 ForEach-Object scriptblock 内用 `$arr += ` 偶发 [PSObject]::op_Addition 失败 | 一律改为管道收集：`$arr = 1..254 \| ForEach-Object { [pscustomobject]@{...} }`；结果再 `@(...)` 保证数组化 |
| 全网段 22 无响应，但网关 80/443 能扫到（扫描法自验证通过） | Kindle Wi-Fi 未连或掉线；Toggle 后 sshd 未真正起来 | 设备侧排：①Kindle 设置→无线网络，确认已连家里 2.4GHz（PW1 只认 2.4G）②KUAL→USBNetwork→再 Toggle 一次，正常会弹网络信息窗显示 IP ③拿到 IP 直连，没有则电脑重扫 |
| ping 扫描存活列表为空/严重漏报 | IPStatus 枚举成员名是 `Success`，判断写成 `'IPSuccess'` 恒为假，静默全漏 | 判断写 `$t.Task.Result.Status.ToString() -eq 'Success'`；ping 仅作诊断参考（部分设备不回 ICMP，Kindle 也不保证），22 端口扫描必须扫全网段；ARP 表查一遍有无 Amazon OUI MAC（F0:D2:F1/28:EF:01/00:BB:3A/B0:47:BF 等） |
| ssh 很快但 scp 卡住 | dropbear 旧版 sftp 子系统握手慢 | 耐心 5-10s；或改用 ssh+cat 管道（bash）替代 scp |
| Toggle 后立刻断连所有 Wi-Fi 功能 | USB 模式切换占用 usb0（若未设 USE_WIFI_SSHD_ONLY） | config 设 `USE_WIFI_SSHD_ONLY="true"` 后重新 Toggle |
| eips 刷屏后数秒被盖掉 | 触发了框架重绘（打开 KUAL/系统 UI 之后） | 属单发机制限制；连续内容用 SSH 定时连发（外部计划任务）或回到 HTTP 循环模式 |
| 升级固件后 SSH 消失 | 完整固件更新覆盖系统组件 | 重装 USBNetwork（bin 再走 MRPI）；kindle-jailbreak 技能里有 Hotfix 恢复流程 |

## 信息面板模式排障（任务六）

| 症状 | 原因 | 处置 |
|---|---|---|
| 时钟停在旧时间不更新 | ①设备端 INTERVAL 过长 ②服务进程还是 v1（无时间叠加） ③底图自己画了时间 | `/status` 应含 `server_time` 字段（v2 标志）；设备 conf 的 INTERVAL 设 60 并重新 start_online；底图顶部 150px 必须留白，时间只由服务端叠加 |
| conf 改了但 /status 仍显示旧值 | 写盘竞态或写错路径 | 直接重写 `server.conf.json` 并回读验证内容；load_conf 每次请求读盘，**无需重启进程** |
| 换页节奏乱：预览页一刷新就换页 / 设备拉了却不换页 | hold 语义：advance 仅在距上次换页 ≥ hold 秒才翻页 | 设备 INTERVAL 应 ≥ hold（推荐 60/45）；浏览器预览 30s 自动刷新不换页属正常设计 |
| 新闻页显示「更多 N 条未展示」 | 标题过长触发两行换行，条目高度翻倍 | 精简标题至单行（31px 字号约 ≤19 汉字）；宁可精简标题也不缩字号 |
| 时间大字压到分隔线 | 字号/纵坐标超出 150px 头部区预算 | 安全参数：日期 32px@y16、时间 66px@y52、页码标签 25px@y104、分隔线 y146；改后像素自检 y[130..144] 应全白 |

## SSH 常用命令备忘（连上后）

```bash
grep -m1 Kindle /etc/prettyversion.txt   # 固件版本
fw_printenv bootmode                     # 启动模式
eips 20 40 "text on screen"              # 屏上直接写文字（列 行 内容）
lipc-get-prop com.lab126.powerd ?        # 查 powerd 可用属性
fbgrab /tmp/s.png                        # 截屏（scp 拉回查看）
```

## 服务端自检命令组

```powershell
# 进程/端口
Get-NetTCPConnection -LocalPort 8000 -State Listen
# 接口三连
curl.exe -s --noproxy '*' http://127.0.0.1:8000/status
curl.exe -s --noproxy '*' -o NUL -w '%{http_code}\n' http://127.0.0.1:8000/current.png
curl.exe -s --noproxy '*' http://127.0.0.1:8000/next
# 本机可见 IP（conf 要写的地址）
Get-NetIPAddress -AddressFamily IPv4 | ? { $_.IPAddress -notmatch '^(127\.|169\.254\.)' }
```

## 设备端命令备忘（注入通道可用时）

- 上屏：`eips -f -g /tmp/current.png`（-f 全刷去残影）
- 防休眠：`lipc-set-prop com.lab126.powerd preventScreenSaver 1`
- 拉图：`wget -q -T 10 -O /tmp/current.png http://192.168.1.8:8000/current.png`
- 扩展路径：`/mnt/us/extensions/frameplayer/`

## 功耗与寿命参考

- Start Online 常驻约 1~2 天一充（Wi-Fi+防休眠）；Stop 后恢复数周级待机
- eink 全刷寿命千万次级，180s/帧 ≈ 日均 480 刷，无需担心
- 进阶省电方向：deep-sleep + RTC 定点唤醒（设备端改造，未含在本技能，需要时另行开发）

> AI生成
