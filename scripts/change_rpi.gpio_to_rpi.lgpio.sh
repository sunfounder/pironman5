#!/bin/sh
# Replace RPi.GPIO with rpi-lgpio in the application venv (RPi.GPIO does not
# support the Raspberry Pi 5). The installer passes VENV_PIP in; when the
# script is run by hand, fall back to the venv of the installed product.
PIP="${VENV_PIP:-}"
if [ -z "$PIP" ]; then
    for _name in "${APP_NAME:-}" pipower5 pironman5; do
        [ -n "$_name" ] || continue
        if [ -x "/opt/$_name/venv/bin/pip" ]; then
            PIP="/opt/$_name/venv/bin/pip"
            break
        fi
    done
fi
if [ -z "$PIP" ]; then
    echo "change_rpi.gpio_to_rpi.lgpio.sh: no application venv found" >&2
    exit 1
fi
"$PIP" uninstall -y RPi.GPIO rpi.lgpio
"$PIP" install 'rpi.lgpio>=0.6'
