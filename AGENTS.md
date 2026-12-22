# AGENTS.md — Pironman 5

Guide for coding agents working in `sunfounder/pironman5`.

## Repo scope

- `sunfounder/pironman5` is shared by **all** Pironman 5 products: base, max, pro-max, mini,
  ultra (plus the hidden `pipower5` variant).
- Default branch is `v1` (all variants). Previous lines: `1.3.x`, `v2`. Protected: go through
  a branch + PR.
- Version lives in `pironman5/version.py` — one value for every variant.
- Related repos: `pipower5` (kernel driver + `pipower5` CLI), `pm_auto`, `pm_dashboard`,
  `sf_rpi_status`, `home-assistant-addon`, `umbrel-community-app-store`.

## Docker image tags — `sunfounder/pironman5` is a shared repo

No single variant may own `latest` or a bare version tag (the old `latest` tag was removed).

- rolling per variant: `base`, `max`, `pro-max`, `mini`, `ultra`
- release (after pushing git tag `vX.Y.Z`): `<variant>-vX.Y.Z` … e.g. `ultra-v1.4.1`
- `flavor: latest=false` in `.github/workflows/docker-build.yml` must stay — without it
  metadata-action auto-adds `latest` to every variant on a tag build
- never re-add a `type=raw,value=latest` or bare `format('type=raw,value={0}', version)` rule
- a push to `v1` rebuilds all variant rolling tags; pushing a `vX.Y.Z` git tag builds the
  prefixed tags for every variant

## Install commands (what to give testers)

- Pironman 5 / Ultra:
  `curl -sSL https://raw.githubusercontent.com/sunfounder/pironman5/v1/install.sh | sudo bash -s -- --variant <base|max|pro-max|mini|ultra>`
- **PiPower 5**: the PiPower 5 installer lives in the **pipower5 repo** (`pipower5/install.sh`)
  and forwards `--variant pipower5` to this installer (plus --pironman5-branch/--pipower5-branch).
  Command: `curl -sSL https://raw.githubusercontent.com/sunfounder/pipower5/v2/install.sh | sudo bash`
  (wrapper merged to pipower5 v2 via PR #20, 44e5f78).
  Do NOT tell a PiPower 5 tester `--variant ultra` or `--pipower5`; `--pipower5` is only the
  plugin path on a Pironman 5 device.
- The CLI is the `pipower5` command (`pipower5 -sp 30`, `pipower5 -c`, `pipower5 --buzz-on` …);
  pironman5 CLI also imports the same option surface (`pironman5 -sp` …).
- Defaults: pipower5 branch `v2`, pm_auto branch `v2`, pironman5 branch `v1` (for all variants).

## PiPower 5 persona — one codebase, PiPower 5 branding

There is only ONE software stack (this repo). PiPower 5 is the hidden `pipower5` variant of it
(`--variant pipower5`), not a fork — keep it that way to simplify development and maintenance.
PiPower 5 users should see PiPower 5, as little Pironman 5 as possible: install via the
pipower5 repo's `install.sh` wrapper → `--variant pipower5` → `APP_NAME=pipower5`,
`/opt/pipower5`, `pipower5.service`, `pipower5` command, PiPower 5 dashboard.
Persona uses `SF_APP_NAME` / `SF_APP_HOME` (`pironman5/_constants.py`);
`pipower5.cli_ext._pm_config_path()` resolves /opt/pipower5/config.json (standalone) vs
/opt/pironman5/config.json (plugin).

## Config sync contract (`/opt/pironman5/config.json`)

Spec: `docs/superpowers/specs/2026-12-22-config-sync-design.md`.

- `/opt/pironman5/config.json` is the single source of truth when pironman5 is installed.
- `Pironman5.reload_config_if_changed()` (`pironman5/pironman5.py`) runs once per second from
  the `start()` loop: stat mtime → if changed: read file → `build_effective_config` → diff
  `self.config['system']` → update it in place → `update_config({'system': changed})`
  (pm_auto + pm_dashboard apply it). `update_config()` refreshes `self._config_mtime` after its
  own write, so it does not trigger itself.
- pipower5 CLI (`pipower5/__init__.py`): when `/opt/pironman5/config.json` exists its `system`
  values override the CLI's own `~/.config/pipower5/config.json` unconditionally. CLI writes
  still mirror into the pironman5 config (`sync_to_pironman5_config`).
- Do not reintroduce a CLI-local-precedence rule for keys that are non-default: that was the
  stale-value bug (pipower5 #24).
- Standalone PiPower 5 has no `/opt/pironman5/config.json` and keeps using its own file.

## HA add-on / Umbrel

- Home Assistant: `sunfounder/home-assistant-addon`, one add-on per product. The Ultra add-on
  `pironman5-ultra` has its own image `sunfounder/{arch}-pironman5-ultra` (Dockerfile + build.yaml
  in the add-on dir, listed in the docker-build workflow). `version` is always the image tag.
- Umbrel: `sunfounder/umbrel-community-app-store`, app `sunfounder-pironman5-ultra` pins
  `sunfounder/pironman5:ultra-vX.Y.Z@sha256:…`.
- umbrelOS: the root fs is an ephemeral overlay; only `/data` persists (rugix persist).
  Load the pipower5 kernel module from the official pre-start hook
  `/home/umbrel/umbrel/custom-hooks/pre-start` (umbrelOS 1.7.2+, run as root before umbreld):
  install the `.ko` from the persistent hook dir into `/lib/modules/$(uname -r)/…`, `depmod`,
  `modprobe pipower5`, `echo 'pipower5 0x5c' > /sys/bus/i2c/devices/i2c-1/new_device`.
  configfs DT overlay did not work there. Do not edit `/lib/modules`/`config.txt` by hand.

## Testing

```bash
curl -s http://localhost:34001/api/v1.0/get-device-info
curl -s http://localhost:34001/api/v1.0/get-data
sudo systemctl restart pironman5
```

- `sudo pipower5 -sp 30` then wait 1–2 s and refresh the dashboard: it must show 30% without a
  service restart; `sudo journalctl -u pironman5 -n 30 | grep 'Config file changed'`.
- Change the same value on the dashboard, then `pipower5 -sp` / `pipower5 -c` must show it.
