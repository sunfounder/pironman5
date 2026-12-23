"""Switch entities for the SunFounder Pironman 5 integration."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity

from .const import DOMAIN
from .entity import PironmanEntity

# config key, name, api path, json payload key, required peripheral
SWITCH_SPECS = [
    ("rgb_enable", "RGB enabled", "set-rgb-enable", "enable", "sf_rgb_led"),
    ("oled_enable", "OLED enabled", "set-oled-enable", "enable", "oled"),
]


class PironmanSwitch(PironmanEntity, SwitchEntity):
    def __init__(self, coordinator, spec) -> None:
        super().__init__(coordinator, spec[0])
        self._spec = spec
        self._attr_name = spec[1]

    @property
    def is_on(self):
        return bool((self.coordinator.data.get("config") or {}).get(self._spec[0]))

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.api.async_post(self._spec[2], {self._spec[3]: True})
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.api.async_post(self._spec[2], {self._spec[3]: False})
        await self.coordinator.async_request_refresh()


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    config = coordinator.data.get("config") or {}
    peripherals = set(coordinator.data["info"].get("peripherals") or [])
    entities = []
    for spec in SWITCH_SPECS:
        if spec[0] not in config:
            continue
        if spec[4] and spec[4] not in peripherals:
            continue
        entities.append(PironmanSwitch(coordinator, spec))
    async_add_entities(entities)
