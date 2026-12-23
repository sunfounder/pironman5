"""Number entities for the SunFounder PiPower 5 integration."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode

from .const import DOMAIN
from .entity import PiPower5Entity

# config key, name, min, max, step, api path, json payload key
NUMBER_SPECS = [
    ("shutdown_percentage", "Shutdown percentage", 10, 100, 1, "set-shutdown-percentage", "shutdown-percentage"),
    ("pipower5_buzzer_volume", "Buzzer volume", 0, 10, 1, "set-pipower5-buzzer-volume", "volume"),
]


class PiPower5Number(PiPower5Entity, NumberEntity):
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
    async_add_entities([PiPower5Number(coordinator, spec) for spec in NUMBER_SPECS if spec[0] in config])
