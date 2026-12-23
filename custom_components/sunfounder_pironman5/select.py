"""Select entities for the SunFounder Pironman 5 integration."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity

from .const import DOMAIN
from .entity import PironmanEntity

# config key, name, options, api path, json payload key, value type, required peripheral
SELECT_SPECS = [
    ("temperature_unit", "Temperature unit", ["C", "F"], "set-temperature-unit", "unit", str, None),
    ("oled_rotation", "OLED rotation", ["0", "180"], "set-oled-rotation", "rotation", int, "oled"),
]


class PironmanSelect(PironmanEntity, SelectEntity):
    def __init__(self, coordinator, spec) -> None:
        super().__init__(coordinator, spec[0])
        self._spec = spec
        self._attr_name = spec[1]
        self._attr_options = spec[2]

    @property
    def current_option(self):
        value = (self.coordinator.data.get("config") or {}).get(self._spec[0])
        if value is None:
            return None
        text = str(value)
        return text if text in self._spec[2] else None

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.api.async_post(self._spec[3], {self._spec[4]: self._spec[5](option)})
        await self.coordinator.async_request_refresh()


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    config = coordinator.data.get("config") or {}
    peripherals = set(coordinator.data["info"].get("peripherals") or [])
    entities = []
    for spec in SELECT_SPECS:
        if spec[0] not in config:
            continue
        if spec[6] and spec[6] not in peripherals:
            continue
        entities.append(PironmanSelect(coordinator, spec))
    async_add_entities(entities)
