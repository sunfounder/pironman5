"""Number entities for the SunFounder Pironman 5 integration."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode

from .const import DOMAIN
from .entity import PironmanEntity

# config key, name, min, max, step, api path, json payload key, required peripheral
NUMBER_SPECS = [
    ("shutdown_percentage", "Shutdown percentage", 10, 100, 1, "set-shutdown-percentage", "shutdown-percentage", "pipower5"),
    ("pipower5_buzzer_volume", "Buzzer volume", 0, 10, 1, "set-pipower5-buzzer-volume", "volume", "pipower5"),
    ("rgb_brightness", "RGB brightness", 0, 100, 1, "set-rgb-brightness", "brightness", "sf_rgb_led"),
    ("rgb_speed", "RGB speed", 0, 100, 1, "set-rgb-speed", "speed", "sf_rgb_led"),
    ("oled_sleep_timeout", "OLED sleep timeout", 0, 600, 1, "set-oled-sleep-timeout", "timeout", "oled"),
]


class PironmanNumber(PironmanEntity, NumberEntity):
    def __init__(self, coordinator, spec) -> None:
        super().__init__(coordinator, spec[0])
        self._spec = spec
        self._attr_name = spec[1]
        self._attr_native_min_value = spec[2]
        self._attr_native_max_value = spec[3]
        self._attr_native_step = spec[4]
        self._attr_mode = NumberMode.BOX

    @property
    def native_value(self):
        return (self.coordinator.data.get("config") or {}).get(self._spec[0])

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.api.async_post(self._spec[5], {self._spec[6]: int(round(value))})
        await self.coordinator.async_request_refresh()


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    config = coordinator.data.get("config") or {}
    peripherals = set(coordinator.data["info"].get("peripherals") or [])
    entities = []
    for spec in NUMBER_SPECS:
        if spec[0] not in config:
            continue
        if spec[7] and spec[7] not in peripherals:
            continue
        entities.append(PironmanNumber(coordinator, spec))
    async_add_entities(entities)
