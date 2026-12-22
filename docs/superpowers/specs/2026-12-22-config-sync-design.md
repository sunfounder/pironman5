# Config sync: pipower5 CLI ↔ Pironman 5 web dashboard

Date: 2026-12-22
Status: implemented — pironman5 #145 (c727ac5f), pipower5 #24 (9fa03d4)
Scope: pironman5 `v1`, pipower5 `v2`

## Problem

On a Pironman 5 + PiPower 5 install (PiPower 5 as a plugin of the full Pironman 5 software),
a setting changed on one side takes effect, but the other side still showed the old value.

- `sudo pipower5 -sp 30` changes the hardware at once and writes `/opt/pironman5/config.json`
  (`sync_to_pironman5_config`). The running pironman5 service keeps its startup copy of the
  config in memory; `GET /api/v1.0/get-config` serves `Pironman5.read_config()` → `self.config`.
  So the dashboard showed the old value until `systemctl restart pironman5`.
- Changing the setting on the dashboard goes through `Pironman5.update_config()`: memory,
  `/opt/pironman5/config.json` and the hardware are updated. But the pipower5 CLI reads
  `~/.config/pipower5/config.json` first and merged `/opt/pironman5/config.json` only for
  keys that were missing or still equal to the default in its own file. A value that had ever
  been set from the CLI kept shadowing the dashboard value, so `pipower5 -c` / `pipower5 --buzz-on`
  showed the old value.

(Prior attempt: pm_auto #33 synced hardware → config from the addon loop; closed because the
running service not reloading the file was the real gap.)

## Design

`/opt/pironman5/config.json` is the single source of truth whenever pironman5 is installed.

### pironman5 — reload on external config change

`pironman5/pironman5.py`, class `Pironman5`:

- `self._config_mtime` = `st_mtime_ns` of the config path; set in `__init__` after the initial
  write, and refreshed in `update_config()` after its own write.
- `reload_config_if_changed()` runs from the `start()` loop once per second (after the existing
  `time.sleep(1)`):
  - `os.stat()` the config path; return when mtime is unchanged
  - read the file → `build_effective_config()` → diff against `self.config['system']`
  - nothing changed → return
  - `self.config['system'].update(changed)` in place (pm_dashboard holds the same dict)
  - `self.update_config({'system': changed})` → pm_auto applies hardware changes and returns its
    patch, pm_dashboard applies its settings; the config is written back and `_config_mtime`
    refreshed.
- Cost: one `os.stat` per second (~3 µs on a cached inode, no file read / JSON parse unless
  the mtime changed).

### pipower5 CLI — prefer the pironman5 config when installed

`pipower5/__init__.py` (main): when `/opt/pironman5/config.json` exists, its `system` values
override the CLI's own `~/.config/pipower5/config.json` unconditionally (before: only when
the local value was missing or default).

CLI writes are unchanged: `cli_ext.save()` writes the pipower5 config and mirrors the patch
into `/opt/pironman5/config.json` (`sync_to_pironman5_config`), which the pironman5 watcher
then picks up.

Standalone PiPower 5 (no `/opt/pironman5/config.json`): unchanged, CLI uses its own config.

## Acceptance

1. `sudo pipower5 -sp 30` → without restarting pironman5, within ~1 s
   `journalctl -u pironman5` logs `Config file changed, applying: ['shutdown_percentage']`;
   after a page refresh the dashboard shows 30%, and `sudo pipower5 -sp` shows 30%.
2. Change shutdown percentage on the dashboard to 25 → `pipower5 -sp` shows 25% and
   `pipower5 -c` shows `shutdown_percentage: 25`, without restarting anything.
3. Same for config-stored settings, e.g. `sudo pipower5 --buzz-on …` / `--buzzer-volume`.
4. Standalone PiPower 5: CLI behaves as before (own config file still works).
5. No self-trigger loop: after `update_config()` writes the file, the next mtime check sees
   no diff.

## Out of scope

- Values that exist only on the hardware and not in the config.
- Live push to an already-open browser tab (a page refresh is required).
- pm_auto hardware → config sync (closed PR #33).
