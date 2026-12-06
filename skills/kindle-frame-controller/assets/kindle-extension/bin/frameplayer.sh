#!/bin/sh
# Kindle Frame Player - KUAL extension by TeleAgent
# modes: start_online | start_local | test_pull | stop
export PATH=/usr/sbin:/usr/bin:/bin:/sbin:/usr/local/bin
BASE=/mnt/us/extensions/frameplayer
CONF=$BASE/frameplayer.conf
PIDFILE=/tmp/frameplayer.pid
IMG=/tmp/current.png

[ -f "$CONF" ] && . "$CONF"
SERVER_URL=${SERVER_URL:-http://192.168.1.8:8000/current.png}
INTERVAL=${INTERVAL:-180}

stop_loop() {
    if [ -f "$PIDFILE" ]; then
        kill "$(cat "$PIDFILE")" 2>/dev/null
        rm -f "$PIDFILE"
        sleep 1
    fi
}

start_online() {
    stop_loop
    lipc-set-prop com.lab126.powerd preventScreenSaver 1
    (
        sleep 3
        while true; do
            if wget -q -T 10 -O "$IMG" "$SERVER_URL"; then
                eips -f -g "$IMG"
            fi
            sleep "$INTERVAL"
        done
    ) &
    echo $! > "$PIDFILE"
    eips 15 3 "FramePlayer: online started"
}

start_local() {
    stop_loop
    lipc-set-prop com.lab126.powerd preventScreenSaver 1
    (
        sleep 3
        while true; do
            for img in "$BASE"/photos/*.png; do
                [ -f "$img" ] || continue
                eips -f -g "$img"
                sleep "$INTERVAL"
            done
        done
    ) &
    echo $! > "$PIDFILE"
    eips 15 3 "FramePlayer: local started"
}

test_pull() {
    if wget -q -T 10 -O "$IMG" "$SERVER_URL"; then
        eips -f -g "$IMG"
    else
        eips 3 3 "PULL FAILED - check wifi / server / firewall"
    fi
}

stop_all() {
    stop_loop
    lipc-set-prop com.lab126.powerd preventScreenSaver 0
    eips 15 3 "FramePlayer: stopped"
}

case "$1" in
    start_online) start_online ;;
    start_local)  start_local ;;
    test_pull)    test_pull ;;
    stop)         stop_all ;;
    *)            eips 3 3 "usage: start_online|start_local|test_pull|stop" ;;
esac
exit 0