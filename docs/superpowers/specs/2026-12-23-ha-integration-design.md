# Official Home Assistant integrations: SunFounder Pironman 5 + SunFounder PiPower 5

Date: 2026-12-23
Status: v1 in progress (sunfounder_pironman5 + sunfounder_pipower5 + bundled with add-ons)

## Goal

SunFounder's own Home Assistant integration(s): native entities (sensors + controls) for the
Pironman 5 family and for PiPower 5 — no HACS dependency, no third-party integration, no
hand-written YAML. Installing the add-on installs its companion integration and HA discovers it.

## The three install states

| State | Software | `get-device-info.id` | peripherals includes `pipower5` | integration |
|---|---|---|---|---|
| Pironman 5 base/max/pro-max + PiPower 5 plugin | pironman5 (v1, variant base/max/pro_max) | pironman5 / pironman5-max / pironman5-pro-max | yes | sunfounder_pironman5 |
| Pironman 5 Ultra | pironman5 (v1, variant ultra) | pironman5-ultra | yes | sunfounder_pironman5 |
| PiPower 5 standalone | pironman5 (v1, variant pipower5 persona) | pipower5 | yes | sunfounder_pipower5 |

Split = which integration/install entry; merge = entity creation driven by peripherals.

## Two integrations, one API

- `custom_components/sunfounder_pironman5` — domain `sunfounder_pironman5`, name
  "SunFounder Pironman 5". Shipped by the pironman5* add-ons (v1 target: pironman5-ultra first).
  Creates the Pironman 5 hub device + all core entities. If `peripherals` contains `pipower5`,
  also creates the PiPower 5 entities (same device, same config entry).
- `custom_components/sunfounder_pipower5` — domain `sunfounder_pipower5`, name
  "SunFounder PiPower 5". Shipped by the new `pipower5` add-on (standalone persona). Only
  PiPower 5 entities; no Pironman 5 naming.
- Both are local_polling over `http://<host>:34001/api/v1.0/` (same REST API the dashboard uses):
  `get-device-info` (id, name, version, peripherals), `get-data`, `get-config`, and the
  existing `set-*` POST endpoints.
- Shared protocol code (api.py/coordinator.py) is the same source in both folders for v1.

### Anti-duplication rules (config flow)

- `sunfounder_pironman5` accepts only ids starting with `pironman5`; otherwise error `wrong_device`.
- `sunfounder_pipower5` accepts only `id == "pipower5"`; otherwise error `wrong_device`.
- unique_id = device id (`async_set_unique_id`), and hassio discovery aborts if an entry exists.
- Only the add-on whose domain matches is shipped/discovered → a Pironman5 + PiPower5 (plugin or
  Ultra) install gets only sunfounder_pironman5; a standalone PiPower5 gets only sunfounder_pipower5.

## Entities (v1)

sunfounder_pironman5:
- sensor: CPU temperature, CPU usage, memory usage, CPU frequency, fan speed; when pipower5:
  battery level, battery voltage/current, input voltage/current, output voltage/current, power source (External/Battery).
- binary_sensor: Charging, Input plugged in.
- number: Shutdown percentage (10–100), Buzzer volume (0–10), RGB brightness (0–100), RGB speed (0–100), OLED sleep timeout (0–600).
- switch: RGB enabled, OLED enabled.
- select: Temperature unit (C/F), OLED rotation (0/180).
sunfounder_pipower5:
- sensor: battery level, battery voltage/current, input voltage/current, output voltage/current, power source.
- binary_sensor: Charging, Input plugged in.
- number: Shutdown percentage, Buzzer volume.

Entity values come from `get-data` / `get-config`; writes call the same `set-*` API. Poll interval 5 s.
Only entities whose key exists in config/data (and peripheral present) are created.

## Installation with the add-on

Add-on config.yaml:
- `map: - addon_config:rw` + `- homeassistant_config:rw`
- `homeassistant_api: true`
- `discovery: - sunfounder_pironman5` (pipower5 add-on: `sunfounder_pipower5`)

The add-on image bundles the integration source (Dockerfile COPY from the pironman5 v1 checkout
to /opt/sunfounder-ha/<domain>).
The add-on start script (before exec /docker-entrypoint.sh):
1. If /homeassistant/custom_components/<domain>/manifest.json differs from the bundled copy:
   replace the folder (rm -rf + cp -r) and send a persistent notification
   (Supervisor core API `persistent_notification/create`): restart Home Assistant to load it.
2. `POST http://supervisor/discovery` with {"service":"<domain>","config":{}} → Home Assistant
   shows the discovered integration (source hassio → config flow async_step_hassio → confirm).
   Re-posted on every start (Supervisor discovery dedupes).
3. exec the normal pironman5 entrypoint.

After the one required HA restart: Settings → Devices & services → discovered "SunFounder
Pironman 5" → configure → host defaults to 127.0.0.1, port 34001.

## v1 scope / not now

- Only the `pironman5-ultra` add-on ships sunfounder_pironman5; new `pipower5` add-on ships
  sunfounder_pipower5. The older pironman5 / pironman5-max / pironman5-mini add-ons stay as-is
  (they still run old software and will be migrated later).
- No HACS-only extra steps (the repo root custom_components also allows a HACS custom-repo
  install for HA Container users, but not required).
- Lights/color picker for RGB, buzzer event list editing, email settings: later.
