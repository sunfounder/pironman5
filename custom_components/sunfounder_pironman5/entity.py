"""Base entities for the SunFounder Pironman 5 integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


class PironmanEntity(CoordinatorEntity):
    """Entity belonging to the Pironman 5 hub device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator)
        self._key = key
        info = coordinator.data["info"]
        self._attr_unique_id = f"{info.get('id', 'pironman5')}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, info.get("id", "pironman5"))},
            name=info.get("name", "Pironman 5"),
            manufacturer="SunFounder",
            model=info.get("name", "Pironman 5"),
            sw_version=info.get("version"),
        )


class PiPower5Entity(PironmanEntity):
    """Entity of the PiPower 5 UPS attached to / included in a Pironman 5."""

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator, key)
        info = coordinator.data["info"]
        hub_id = info.get("id", "pironman5")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{hub_id}_pipower5")},
            name="PiPower 5",
            manufacturer="SunFounder",
            model="PiPower 5",
            sw_version=info.get("version"),
            via_device=(DOMAIN, hub_id),
        )
