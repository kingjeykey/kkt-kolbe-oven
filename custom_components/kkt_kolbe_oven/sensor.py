"""Sensor platform for KKT Kolbe Oven."""
from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KKTOvenConfigEntry
from .entity import KKTOvenEntity

STATE_OFF = "off"
STATE_HEATING = "heating"


async def async_setup_entry(
    hass: HomeAssistant, entry: KKTOvenConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KKTOvenStatusSensor(entry)])


class KKTOvenStatusSensor(KKTOvenEntity, SensorEntity):
    """Operating status: off or heating (from the power DP 105).

    The meaning of the raw status DP 104 is unknown, so it is only kept
    as the attribute "raw_status" for later analysis.
    """

    _attr_name = "Status"
    _attr_translation_key = "status"
    _attr_icon = "mdi:stove"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = [STATE_OFF, STATE_HEATING]

    def __init__(self, entry: KKTOvenConfigEntry) -> None:
        super().__init__(entry, "status")

    @property
    def native_value(self) -> str:
        return STATE_HEATING if self._device.is_on else STATE_OFF

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "raw_status": self._device.status,
            # all raw data points, to find the door and the current temperature
            "dps": self._device.snapshot(),
        }
