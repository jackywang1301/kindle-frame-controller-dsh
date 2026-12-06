# 双阶段发现 Kindle：ICMP 存活诊断 + TCP/22 全网扫描 + SSH 指纹探测
# 用法: .\find_kindle.ps1 [-Subnet 192.168.1]
param([string]$Subnet = '192.168.1')

# Stage 1: ping 扫描（仅作诊断参考——部分设备不回 ICMP，不能用做过滤条件）
# 注意: IPStatus 枚举成员名是 Success，不是 IPSuccess
# 注意: 累积任务一律用管道收集（$x = ... | ForEach-Object { ... }），
#        在 ForEach-Object 里用 += 累积偶发 [PSObject]::op_Addition 失败，禁用
$ptasks = 1..254 | ForEach-Object {
  $ip = "$Subnet.$_"
  $p = New-Object System.Net.NetworkInformation.Ping
  [pscustomobject]@{ IP = $ip; Task = $p.SendPingAsync($ip, 1500) }
}
Start-Sleep -Seconds 2
$alive = foreach ($t in $ptasks) { try { if ($t.Task.Result.Status.ToString() -eq 'Success') { $t.IP } } catch {} }
$alive = @($alive)
Write-Host ("icmp-alive hosts (" + $alive.Count + "): " + ($alive -join ', '))

# Stage 2: TCP/22 全网扫描（Kindle dropbear 监听 tcp/22，必须扫全网段而非仅 ping 存活主机）
$jobs = 1..254 | ForEach-Object {
  $ip = "$Subnet.$_"
  $c = New-Object System.Net.Sockets.TcpClient
  [pscustomobject]@{ IP = $ip; Client = $c; Task = $c.BeginConnect($ip, 22, $null, $null) }
}
Start-Sleep -Milliseconds 1500
$hits = foreach ($j in $jobs) {
  try {
    if ($j.Task.IsCompleted -and $j.Client.Connected) { $j.IP }
  } catch {}
  try { $j.Client.Close() } catch {}
}
$hits = @($hits)
if ($hits.Count -eq 0) { Write-Host "no ssh host found in $Subnet.0/24"; exit 1 }
Write-Host ("ssh hosts: " + ($hits -join ', '))
foreach ($ip in $hits) {
  & ssh -i "$env:USERPROFILE\.ssh\kindle_ed25519" -o StrictHostKeyChecking=no -o ConnectTimeout=5 -o BatchMode=yes "root@$ip" "echo FOUND-KINDLE; grep -m1 Kindle /etc/prettyversion.txt" 2>$null
  if ($LASTEXITCODE -eq 0) {
    Write-Host "Kindle IP: $ip"
    Set-Content (Join-Path $PSScriptRoot 'kindle_ip.txt') $ip
    exit 0
  }
}
