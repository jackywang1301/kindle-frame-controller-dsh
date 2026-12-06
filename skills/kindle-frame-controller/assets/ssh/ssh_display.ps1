# Kindle SSH 直刷：scp 推图 + eips 刷新
# 用法: .\ssh_display.ps1 -Image <png路径> [-KindleIp 192.168.1.x] [-NoFull]
param(
  [Parameter(Mandatory=$true)][string]$Image,
  [string]$KindleIp,
  [string]$Key = "$env:USERPROFILE\.ssh\kindle_ed25519",
  [switch]$NoFull
)
$ErrorActionPreference = 'Stop'
if (-not $KindleIp) {
  $ipFile = Join-Path $PSScriptRoot 'kindle_ip.txt'
  if (Test-Path $ipFile) { $KindleIp = (Get-Content $ipFile -First 1).Trim() } else { throw "No -KindleIp given and kindle_ip.txt missing" }
}
if (-not (Test-Path $Image)) { throw "Image not found: $Image" }
if (-not (Test-Path $Key)) { throw "Private key not found: $Key (run: ssh-keygen -t ed25519 -f $Key)" }
$flag = if ($NoFull) { '-g' } else { '-f -g' }
$sshOpts = @('-i', $Key, '-o', 'StrictHostKeyChecking=no', '-o', 'ConnectTimeout=10', '-o', 'BatchMode=yes')
Write-Host "push -> root@$KindleIp"
& scp @sshOpts $Image "root@${KindleIp}:/tmp/frame.png"
if ($LASTEXITCODE -ne 0) { throw "scp failed (exit $LASTEXITCODE): check wifi / ip / authorized_keys" }
# 注意: 非交互 SSH 会话 PATH 不含 /usr/sbin，eips 必须用绝对路径
& ssh @sshOpts "root@$KindleIp" "/usr/sbin/eips $flag /tmp/frame.png"
if ($LASTEXITCODE -ne 0) { throw "eips failed (exit $LASTEXITCODE)" }
Write-Host "displayed: $Image"