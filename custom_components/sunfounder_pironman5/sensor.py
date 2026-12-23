"""Sensor entities for the SunFounder Pironman 5 integration."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass

from .const import DOMAIN
from .entity import PironmanEntity

# key, name, unit, device_class, state_class, divisor, pipower5_only
SENSOR_SPECS = [
    ("cpu_temperature", "CPU temperature", "°C", SensorDeviceClass.TEMPERATURE, SensorStateClass.MEASUREMENT, 1, False),
    ("cpu_percent", "CPU usage", "%", None, SensorStateClass.MEASUREMENT, 1, False),
    ("memory_percent", "Memory usage", "%", None, SensorStateClass.MEASUREMENT, 1, False),
    ("cpu_freq", "CPU frequency", "MHz", None, SensorStateClass.MEASUREMENT, 1, False),
    ("pwm_fan_speed", "Fan speed", "RPM", None, SensorStateClass.MEASUREMENT, 1, False),
    ("battery_percentage", "Battery level", "%", SensorDeviceClass.BATTERY, SensorStateClass.MEASUREMENT, 1, True),
    ("battery_voltage", "Battery voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT, 1000, True),
    ("battery_current", "Battery current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT, 1000, True),
    ("input_voltage", "Input voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT, 1000, True),
    ("input_current", "Input current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT, 1000, True),
    ("output_voltage", "Output voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT, 1000, True),
    ("output_current", "Output current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT, 1000, True),
    ("power_source", "Power source", None, None, None, 1, True),
]

POWER_SOURCE_LABELS = {0: "External", 1: "Battery"}


class PironmanSensor(PironmanEntity, SensorEntity):
    def __init__(self, coordinator, spec) -> None:
        super().__init__(coordinator, spec[0])
        self._spec = spec
        self._attr_name = spec[1]
        self._attr_native_unit_of_measurement = spec[2]
        self._attr_device_class = spec[3]
        self._attr_state_class = spec[4]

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
    peripherals = set(coordinator.data["info"].get("peripherals") or [])
    entities = []
    for spec in SENSOR_SPECS:
        if spec[0] not in data:
            continue
        if spec[6] and "pipower5" not in peripherals:
            continue
        entities.append(PironmanSensor(coordinator, spec))
    async_add_entities(entities)
