"""Sensor entities for the SunFounder PiPower 5 integration."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass

from .const import DOMAIN
from .entity import PiPower5Entity

# key, name, unit, device_class, state_class, divisor
SENSOR_SPECS = [
    ("battery_percentage", "Battery level", "%", SensorDeviceClass.BATTERY, SensorStateClass.MEASUREMENT, 1),
    ("battery_voltage", "Battery voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT, 1000),
    ("battery_current", "Battery current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT, 1000),
    ("input_voltage", "Input voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT, 1000),
    ("input_current", "Input current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT, 1000),
    ("output_voltage", "Output voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT, 1000),
    ("output_current", "Output current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT, 1000),
    ("power_source", "Power source", None, SensorDeviceClass.ENUM, None, 1),
]

POWER_SOURCE_LABELS = {0: "External", 1: "Battery"}


class PiPower5Sensor(PiPower5Entity, SensorEntity):
    def __init__(self, coordinator, spec) -> None:
        super().__init__(coordinator, spec[0])
        self._spec = spec
        self._attr_name = spec[1]
        self._attr_native_unit_of_measurement = spec[2]
        self._attr_device_class = spec[3]
        self._attr_state_class = spec[4]
        if spec[0] == "power_source":
            self._attr_options = ["External", "Battery"]

    @property
    def native_value(self):
        raw = (self.coordinator.data.get("data") or {}).get(self._spec[0])
        if raw is None:
            return None
        if self._spec[0] == "power_source":
            try:
                return POWER_SOURCE_LABELS.get(int(raw), str(raw))
            except (TypeError, ValueError):
                return None
        divisor = self._spec[5]
        if divisor != 1:
            try:
                return round(float(raw) / divisor, 3)
            except (TypeError, ValueError):
                return None
        return raw


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    data = coordinator.data.get("data") or {}
    async_add_entities([PiPower5Sensor(coordinator, spec) for spec in SENSOR_SPECS if spec[0] in data])
