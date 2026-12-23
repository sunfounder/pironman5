# PiPower 5 kernel driver lifecycle: prebuilt module, kernel updates, doctor

Date: 2026-12-23
Status: doctor fix in pipower5 #26; kernel postinst hook in this PR (not merged)

## Facts (current code)

- `scripts/install_pipower5_driver.sh` installs a **prebuilt** `pipower5-<uname -r>-arm64.ko` from the
  pipower5 GitHub release (default tag `v2.1.6-pre3`) to
  `/lib/modules/<kver>/kernel/drivers/misc/pipower5.ko`; it also installs the dtbo and
  `/etc/modules-load.d/pipower5.conf`. Prebuilt install does **not** register DKMS.
  When no prebuilt asset exists it falls back to a source build + DKMS.
- `pipower5 doctor` previously checked only `extra/`, `updates/`, `updates/dkms/` for the module file
  and always required `dkms status pipower5` → two false failures on a healthy prebuilt install.
- The only kernel `postinst.d` hook was `sunfounder-dtbos` (re-copies dtbo files). Nothing
  reinstalled the kernel module after a kernel update.
- A prebuilt `.ko` is bound to one kernel version (vermagic) → after a kernel upgrade the old
  module cannot load and the battery data/buzzer/shutdown protection disappear until reinstalled.

## Changes

### doctor (pipower5 #26)

- `_check_module_file`: also checks `/lib/modules/<kver>/kernel/drivers/misc/pipower5.ko`
  and falls back to `modinfo -n pipower5`.
- The "DKMS registered" check is removed from the doctor checklist: DKMS is one install method,
  not a requirement. Prebuilt installs are valid without DKMS.
- `doctor --fix` still tries to rebuild via DKMS/source when the module file is really missing.

### Kernel postinst hook (this PR)

- New `scripts/sunfounder-pipower5-kernel-postinst` installed as
  `/etc/kernel/postinst.d/sunfounder-pipower5` by `install_pipower5_driver.sh`.
- Installer writes the release tag it used to `/etc/sunfounder/pipower5-driver-release`.
- On a kernel update the hook gets the new kernel version as `$1`:
  - skip if a pipower5.ko already exists for that kernel (prebuilt or DKMS output)
  - skip if `dkms status pipower5` manages that kernel
  - otherwise download `pipower5-<kver>-arm64.ko` from
    `https://github.com/sunfounder/pipower5/releases/download/<tag>/` (the tag from the release
    file), install it to `/lib/modules/<kver>/kernel/drivers/misc/pipower5.ko`, `depmod -a <kver>`
  - logs to `/var/log/sunfounder-pipower5-kernel.log`
- If the release has no prebuilt asset for the new kernel the hook logs it and leaves the driver
  uninstalled; rerun the installer after a matching release asset exists (source build needs
  kernel headers).

## Acceptance

1. Fresh install (prebuilt): `pipower5 doctor` passes with the module in kernel/drivers/misc and
   shows no DKMS failure.
2. After a kernel package upgrade, `/lib/modules/<new>/kernel/drivers/misc/pipower5.ko` exists
   (hook fetched it) and the next boot has /sys/class/pipower5 again.
3. With DKMS install: hook leaves DKMS to do its job.

## Open

- Power-failure simulation emits an extra battery_activated → power_disconnected → power_restored
  after the test completes: the input/power_source transitions have no debounce (only
  battery_activated has 2 s). Waiting for dmesg/events logs from the tester to confirm.
