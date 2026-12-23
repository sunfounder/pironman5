"""Binary sensors for the SunFounder Pironman 5 integration."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity

from .const import DOMAIN
from .entity import PironmanEntity

BINARY_SENSOR_SPECS = [
    ("is_charging", "Charging", BinarySensorDeviceClass.BATTERY_CHARGING),
    ("is_input_plugged_in", "Input plugged in", BinarySensorDeviceClass.PLUG),
]


class PironmanBinarySensor(PironmanEntity, BinarySensorEntity):
    def __init__(self, coordinator, spec) -> None:
        super().__init__(coordinator, spec[0])
        self._spec = spec
        self._attr_name = spec[1]
        self._attr_device_class = spec[2]

    @property
    def is_on(self):
        raw = (self.coordinator.data.get("data") or {}).get(self._spec[0])
        if raw is None:
            return None
        try:
            return bool(int(raw))
        except (TypeError, ValueError):
            return bool(raw)


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    data = coordinator.data.get("data") or {}
    peripherals = set(coordinator.data["info"].get("peripherals") or [])
    if "pipower5" not in peripherals:
        return
    entities = [PironmanBinarySensor(coordinator, spec) for spec in BINARY_SENSOR_SPECS if spec[0] in data]
    async_add_entities(entities)
