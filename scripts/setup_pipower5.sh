#!/bin/bash
set -euo pipefail
trap 'echo "Error occurred. Exiting..." >&2; exit 1' ERR

# Check root privileges
if [ "$EUID" -ne 0 ]; then
  echo "Please run as root"
  exit 1
fi

PIPOWER5_VERSION="${PIPOWER5_VERSION:-2.1.5-pre1}"
RELEASE_BASE="${PIPOWER5_RELEASE_BASE:-https://github.com/sunfounder/pipower5/releases/download/${PIPOWER5_VERSION}}"

KERNEL_VERSION="$(uname -r)"
MODDIR="/lib/modules/${KERNEL_VERSION}/kernel/drivers/misc"
OVERLAY_DIR="/boot/firmware/overlays"
CONFIG_TXT="/boot/firmware/config.txt"
BOOT_CFG_ALT="/boot/config.txt"

if [ -f "$CONFIG_TXT" ]; then
    :
elif [ -f "$BOOT_CFG_ALT" ]; then
    CONFIG_TXT="$BOOT_CFG_ALT"
else
    CONFIG_TXT=""
fi

add_dtoverlay() {
    if [ -n "$CONFIG_TXT" ] && ! grep -q "dtoverlay=sunfounder-pipower5" "$CONFIG_TXT"; then
        echo "dtoverlay=sunfounder-pipower5" >> "$CONFIG_TXT"
        echo "Added dtoverlay=sunfounder-pipower5 to $CONFIG_TXT"
    fi
}

# ---------------------------------------------------------------
# Uninstall
# ---------------------------------------------------------------
if [ $# -ge 1 ] && [ "$1" == "--uninstall" ]; then
    echo "Uninstalling PiPower 5 driver"
    rm -f "${MODDIR}/pipower5.ko" "${MODDIR}/pipower5_driver.ko"
    rm -f /etc/modules-load.d/pipower5.conf /etc/modules-load.d/pipower5_driver.conf
    rm -f /etc/udev/rules.d/99-pipower5.rules
    rm -rf /opt/pipower5
    rm -f /etc/modprobe.d/pipower5.conf
    if [ -n "$CONFIG_TXT" ]; then
        sed -i '/dtoverlay=sunfounder-pipower5/d' "$CONFIG_TXT" 2>/dev/null || true
    fi
    depmod -a || true
    echo "PiPower 5 driver removed (reboot to unload the module)"
    exit 0
fi

DEBIAN_FRONTEND=noninteractive apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y wget unzip kmod

# ---------------------------------------------------------------
# 1) Prebuilt module for this exact kernel (no headers needed)
# ---------------------------------------------------------------
# GitHub asset URLs require '+' in kernel versions to be percent-encoded
urlencode_plus() {
    printf '%s' "$1" | sed 's/+/%2B/g'
}

install_prebuilt() {
    local ko_url="${RELEASE_BASE}/$(urlencode_plus "pipower5-${KERNEL_VERSION}-arm64.ko")"
    local dtbo_url="${RELEASE_BASE}/$(urlencode_plus "sunfounder-pipower5-${KERNEL_VERSION}-arm64.dtbo")"

    echo "Looking for prebuilt driver: $ko_url"
    if ! wget -q "$ko_url" -O /tmp/pipower5.ko; then
        return 1
    fi

    install -D -m 644 /tmp/pipower5.ko "${MODDIR}/pipower5.ko"
    depmod -a
    rm -f /tmp/pipower5.ko

    if wget -q "$dtbo_url" -O /tmp/sunfounder-pipower5.dtbo; then
        mkdir -p "$OVERLAY_DIR"
        install -m 644 /tmp/sunfounder-pipower5.dtbo "${OVERLAY_DIR}/sunfounder-pipower5.dtbo"
        rm -f /tmp/sunfounder-pipower5.dtbo
        add_dtoverlay
    else
        echo "Warning: prebuilt dtbo for $KERNEL_VERSION not found, overlay not updated"
    fi

    echo "pipower5" > /etc/modules-load.d/pipower5.conf

    local modver
    modver="$(modinfo -F version "${MODDIR}/pipower5.ko" 2>/dev/null || echo unknown)"
    echo "Installed prebuilt pipower5 driver ${modver} for kernel $KERNEL_VERSION"
    return 0
}

# ---------------------------------------------------------------
# 2) Fallback: build from source (needs kernel headers)
# ---------------------------------------------------------------
install_from_source() {
    local KERNEL_ARCH DPKG_ARCH DRIVER_SKIP=false
    KERNEL_ARCH="$(uname -m)"
    DPKG_ARCH="$(dpkg --print-architecture)"

    if [ "$KERNEL_ARCH" = "aarch64" ] && [ "$DPKG_ARCH" = "armhf" ]; then
        echo "Detected 64-bit kernel on 32-bit OS. Setting up cross-compilation..."
        DEBIAN_FRONTEND=noninteractive apt-get install -y gcc-aarch64-linux-gnu make || true
        if ! command -v aarch64-linux-gnu-gcc > /dev/null 2>&1; then
            echo "Warning: cross-compiler not available. Skipping PiPower5 driver."
            DRIVER_SKIP=true
        fi
        if [ "$DRIVER_SKIP" = false ]; then
            if ! apt-get download "linux-headers-${KERNEL_VERSION}:arm64" 2>/dev/null; then
                echo "Warning: Could not download kernel headers for PiPower5 driver"
                DRIVER_SKIP=true
            fi
        fi
        if [ "$DRIVER_SKIP" = false ]; then
            if ! dpkg --force-depends -i linux-headers-${KERNEL_VERSION}_*.deb 2>/dev/null; then
                echo "Warning: Could not install kernel headers"
                DRIVER_SKIP=true
            fi
            rm -f linux-headers-${KERNEL_VERSION}_*.deb
        fi
        if [ "$DRIVER_SKIP" = false ]; then
            export ARCH=arm64
            export CROSS_COMPILE=aarch64-linux-gnu-
        fi
    else
        if ! DEBIAN_FRONTEND=noninteractive apt-get install -y "linux-headers-${KERNEL_VERSION}"; then
            echo "Warning: Could not install kernel headers. Skipping PiPower5 driver."
            DRIVER_SKIP=true
        fi
    fi

    if [ "$DRIVER_SKIP" = true ]; then
        echo "Skipping PiPower5 driver compilation (headers not available)"
        return 1
    fi

    echo "Installing PiPower 5 driver from source"
    rm -rf driver.zip driver/
    wget -q "${RELEASE_BASE}/driver.zip" -O driver.zip
    unzip -q driver.zip
    ( cd driver && bash install.sh )
    rm -rf driver.zip driver/
    echo "pipower5" > /etc/modules-load.d/pipower5.conf
    return 0
}

if ! install_prebuilt; then
    echo "No prebuilt driver for this kernel, falling back to source build"
    install_from_source || true
fi

# ---------------------------------------------------------------
# Shared setup: email templates, user, udev rules
# ---------------------------------------------------------------
echo "Setting up email templates"
wget -q "${RELEASE_BASE}/email_templates.zip" -O email_templates.zip
unzip -q -o email_templates.zip
mkdir -p /opt/pipower5
rm -rf /opt/pipower5/email_templates
mv email_templates/ /opt/pipower5/email_templates/
rm -rf email_templates.zip email_templates/

if ! id -u pipower5 > /dev/null 2>&1; then
    useradd -m -g pipower5 pipower5
fi
mkdir -p /etc/udev/rules.d
echo 'SUBSYSTEM=="pipower5", KERNEL=="pipower5", MODE="0660", GROUP="pipower5"' \
    > /etc/udev/rules.d/99-pipower5.rules
udevadm control --reload-rules 2>/dev/null || true
udevadm trigger 2>/dev/null || true

echo ""
echo "PiPower 5 driver installed for kernel $KERNEL_VERSION"
echo "Reboot (or 'modprobe pipower5') and verify with: pipower5 doctor"
