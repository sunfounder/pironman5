"""Base entity for the SunFounder PiPower 5 integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


class PiPower5Entity(CoordinatorEntity):
    """Entity belonging to the PiPower 5 device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator)
        self._key = key
        info = coordinator.data["info"]
        device_id = info.get("id", "pipower5")
        self._attr_unique_id = f"{device_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=info.get("name", "PiPower 5"),
            manufacturer="SunFounder",
            model=info.get("name", "PiPower 5"),
            sw_version=info.get("version"),
        )
