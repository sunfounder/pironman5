#!/bin/bash
# Install the PiPower 5 kernel driver.
#
# Prefer the prebuilt module for the running kernel: it needs no kernel
# headers (32-bit Raspberry Pi OS Bookworm on a Pi 5 runs a 64-bit kernel and
# cannot install linux-headers-*:arm64). Fall back to building from source
# when there is no prebuilt asset for this kernel.
set -u

SRC="${1:-$(cd "$(dirname "$0")/.." && pwd)}"
KERNEL="$(uname -r)"
RELEASE_TAG="${PIPOWER5_PREBUILT_TAG:-v2.1.6-pre3}"
RELEASE_BASE="${PIPOWER5_PREBUILT_BASE:-https://github.com/sunfounder/pipower5/releases/download/${RELEASE_TAG}}"

urlencode_plus() {
    printf '%s' "$1" | sed 's/+/%2B/g'
}

install_prebuilt() {
    local ko_url="${RELEASE_BASE}/$(urlencode_plus "pipower5-${KERNEL}-arm64.ko")"
    local dtbo_url="${RELEASE_BASE}/$(urlencode_plus "sunfounder-pipower5-${KERNEL}-arm64.dtbo")"
    echo "Looking for prebuilt driver: ${ko_url}"
    curl -fsSL "$ko_url" -o /tmp/pipower5.ko || return 1
    curl -fsSL "$dtbo_url" -o /tmp/sunfounder-pipower5.dtbo || { rm -f /tmp/pipower5.ko; return 1; }
    install -D -m 644 /tmp/pipower5.ko "/lib/modules/${KERNEL}/kernel/drivers/misc/pipower5.ko" || return 1
    cp -f /tmp/sunfounder-pipower5.dtbo "${SRC}/driver/sunfounder-pipower5.dtbo" || return 1
    rm -f /tmp/pipower5.ko /tmp/sunfounder-pipower5.dtbo
    depmod -a
    echo pipower5 > /etc/modules-load.d/pipower5.conf
    modprobe pipower5 2>/dev/null || true
    echo "Installed prebuilt pipower5 driver for ${KERNEL}"
    return 0
}

install_from_source() {
    if grep -q 'ID=ubuntu' /etc/os-release 2>/dev/null; then
        apt-get install -y linux-headers-raspi linux-headers-"${KERNEL}" || true
    elif apt-get install -y linux-headers-"${KERNEL}"; then
        :
    elif [ "$(uname -m)" = aarch64 ] && [ "$(dpkg --print-architecture)" != arm64 ]; then
        echo "64-bit kernel on a 32-bit userland: adding the arm64 architecture for the kernel headers"
        dpkg --add-architecture arm64 && apt-get update && apt-get install -y linux-headers-"${KERNEL}" || true
    fi
    cd "${SRC}/driver" || return 1
    make clean && make module && make dkms_install && make dtbo && make install-overlay && modprobe pipower5 || true
}

install_kernel_hook() {
    local hook_src
    hook_src="$(cd "$(dirname "$0")" && pwd)/sunfounder-pipower5-kernel-postinst"
    if [ -f "$hook_src" ]; then
        install -D -m 755 "$hook_src" /etc/kernel/postinst.d/sunfounder-pipower5 || true
    fi
    # remember the release tag so the hook fetches the matching prebuilt module later
    mkdir -p /etc/sunfounder 2>/dev/null || true
    printf 'TAG="%s"\n' "${RELEASE_TAG}" > /etc/sunfounder/pipower5-driver-release 2>/dev/null || true
}

install_kernel_hook
if install_prebuilt; then
    exit 0
fi
echo "No prebuilt driver for ${KERNEL}, building from source"
install_from_source
