#!/bin/bash
set -e

# Load I2C kernel module (needed for OLED)
modprobe i2c-dev 2>/dev/null || true

# Umbrel: the PiPower 5 kernel driver lives on the host. The compose file gives
# this container a writable mount of umbrelOS's custom-hooks directory; install
# the pre-start hook plus the matching prebuilt module, then load the driver
# now through the host namespace (nsenter) so the app works without a reboot.
if [ -n "${UMBREL_HOOK_DIR:-}" ] && [ -d "$UMBREL_HOOK_DIR" ] && [ -f /root/pironman5/scripts/umbrel-pipower5-pre-start ]; then
    mkdir -p "$UMBREL_HOOK_DIR/pipower5"
    cp /root/pironman5/scripts/umbrel-pipower5-pre-start "$UMBREL_HOOK_DIR/pre-start"
    chmod 755 "$UMBREL_HOOK_DIR/pre-start"
    KVER=$(uname -r)
    KO="$UMBREL_HOOK_DIR/pipower5/pipower5-$KVER-arm64.ko"
    if [ ! -s "$KO" ]; then
        URL="https://github.com/sunfounder/pipower5/releases/download/${PIPOWER5_DRIVER_RELEASE:-v2.1.7}/$(printf 'pipower5-%s-arm64.ko' "$KVER" | sed 's/+/%2B/g')"
        curl -fsSL --retry 3 -o "$KO.tmp" "$URL" && mv "$KO.tmp" "$KO" || rm -f "$KO.tmp"
    fi
    if [ -s "$KO" ] && [ ! -d /sys/class/pipower5/pipower5 ]; then
        nsenter -t 1 -a -- /bin/bash /home/umbrel/umbrel/custom-hooks/pre-start || true
    fi
fi

# Home Assistant add-ons run without the host PID namespace, so these nsenter
# wrappers only work on Umbrel. In Home Assistant (SUPERVISOR_TOKEN is set)
# sf_rpi_status.ha_api handles shutdown/reboot through the Supervisor API.
if [ -z "$SUPERVISOR_TOKEN" ]; then
# Shutdown wrappers: use nsenter + force flags to bypass systemd chroot guard
# systemctl and shutdown are symlinks to systemctl which refuses to run in
# a container context. -f flag forces the raw kernel syscall.
cat > /usr/local/bin/shutdown << 'WRAP'
#!/bin/bash
case "$*" in
    *-r*|*reboot*) exec nsenter -t 1 -a -- /sbin/reboot -f ;;
    *)             exec nsenter -t 1 -a -- /sbin/poweroff -f ;;
esac
WRAP
chmod +x /usr/local/bin/shutdown

for cmd in reboot poweroff halt; do
    case $cmd in
        reboot)   target="/sbin/reboot" ;;
        poweroff) target="/sbin/poweroff" ;;
        halt)     target="/sbin/halt" ;;
    esac
    printf '#!/bin/bash\nexec nsenter -t 1 -a -- %s -f "$@"\n' "$target" > "/usr/local/bin/$cmd"
    chmod +x "/usr/local/bin/$cmd"
done

# systemctl wrapper: translate shutdown commands, bypass chroot guard
cat > /usr/local/bin/systemctl << 'SYSCTL'
#!/bin/bash
case "$*" in
    *poweroff*) exec nsenter -t 1 -a -- /sbin/poweroff -f ;;
    *reboot*)   exec nsenter -t 1 -a -- /sbin/reboot -f ;;
    *halt*)     exec nsenter -t 1 -a -- /sbin/halt -f ;;
    *)          exec /usr/bin/systemctl "$@" ;;
esac
SYSCTL
chmod +x /usr/local/bin/systemctl

# sudo wrapper: intercept shutdown calls
cat > /usr/local/bin/sudo << 'SUDO'
#!/bin/bash
case "$*" in
    *systemctl*reboot*|*reboot*)
        exec nsenter -t 1 -a -- /sbin/reboot -f ;;
    *systemctl*poweroff*|*poweroff*|*shutdown*|*halt*)
        exec nsenter -t 1 -a -- /sbin/poweroff -f ;;
    *)
        exec /usr/bin/sudo "$@" ;;
esac
SUDO
chmod +x /usr/local/bin/sudo
fi

CONFIG_PATH="${CONFIG_PATH:-/data/config.json}"
mkdir -p "$(dirname "$CONFIG_PATH")"

exec /opt/pironman5/venv/bin/pironman5 --config-path "$CONFIG_PATH" start
