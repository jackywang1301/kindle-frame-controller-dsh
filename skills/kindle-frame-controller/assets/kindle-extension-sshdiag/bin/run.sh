#!/bin/sh
# sshdiag - Wi-Fi + sshd diagnose and fix, log to /mnt/us/kb_sshdiag.log
LOG=/mnt/us/kb_sshdiag.log
{
echo "=== sshdiag run: $(date) ==="
echo "--- [1] wlan0 before ---"
ifconfig wlan0
echo "--- [1] wifid cmState before ---"
lipc-get-prop -i com.lab126.wifid cmState
echo "--- [2] enable wifi ---"
lipc-set-prop -i com.lab126.wifid enable 1
sleep 15
echo "--- [2] cmState after ---"
lipc-get-prop -i com.lab126.wifid cmState
echo "--- [2] wlan0 after ---"
ifconfig wlan0
echo "--- [3] restart sshd ---"
rm -f /mnt/us/usbnet/run/sshd.pid
killall dropbear
sleep 1
/mnt/us/usbnet/bin/usbnetwork
sleep 3
echo "--- [4] dropbear procs ---"
ps | grep -v grep | grep dropbear
echo "--- [4] iptables INPUT ---"
iptables -L INPUT -n
echo "--- [5] prevent screensaver ---"
lipc-set-prop com.lab126.powerd preventScreenSaver 1
echo "=== sshdiag end: $(date) ==="
} >> "$LOG" 2>&1
IP=$(ifconfig wlan0 2>/dev/null | sed -n 's/.*inet addr:\([0-9.]*\).*/\1/p')
sleep 15
eips 8 18 "**** SSHDIAG DONE ****"
if [ -n "$IP" ]; then
  sleep 1
  eips 10 22 "wlan0 IP: $IP"
else
  sleep 1
  eips 10 22 "wlan0 has NO IP, read log"
fi
eips 10 24 "log: usb/kb_sshdiag.log"
sleep 10
eips 8 18 "**** SSHDIAG DONE ****"
if [ -n "$IP" ]; then
  eips 10 22 "wlan0 IP: $IP"
else
  eips 10 22 "wlan0 has NO IP, read log"
fi
eips 10 24 "log: usb/kb_sshdiag.log"