# USBNetwork Wi-Fi SSH 配置清单（部署到 Kindle 后执行）

1. 文件位置（Kindle U 盘根目录）:
   - 更新包装好后: usbnet\etc\config     <- 编辑
   - usbnet\etc\authorized_keys          <- 覆盖为本机公钥

2. config 修改两项（保持 UNIX 换行符/LF！）:
   USE_WIFI="true"          # 开 Wi-Fi SSH
   USE_WIFI_SSHD_ONLY="true" # 不切 USB 网卡，只起 SSHD（Wi-Fi 专用，推荐）

3. authorized_keys: 直接把 ~/.ssh/kindle_ed25519.pub 内容粘进去（OpenSSH 格式一行）

4. 重新 toggle: KUAL -> USBNetwork -> Toggle USBNetwork（或重启设备）

5. 电脑端找 IP: .\find_kindle.ps1  （会将结果写入 kindle_ip.txt）

6. 验证: ssh -i ~/.ssh/kindle_ed25519 root@<ip> "echo ok"

重要: FW>=5.3 设备 root 锁定，密码登录不可用（Wi-Fi 模式强校验密码），公钥是唯一通道。
config 文件是 shell 脚本，必须 LF 换行（用 VSCode/Notepad++ 检查，PS 的 WriteAllText 已保证）。