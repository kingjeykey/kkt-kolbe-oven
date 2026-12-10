"""Binary sensor platform for KKT Kolbe Oven."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KKTOvenConfigEntry
from .entity import KKTOvenEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KKTOvenConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KKTOvenDoorSensor(entry)])


class KKTOvenDoorSensor(KKTOvenEntity, BinarySensorEntity):
    """Door sensor (DP 107, on = open)."""

    _attr_name = "Tür"
    _attr_device_class = BinarySensorDeviceClass.DOOR

    def __init__(self, entry: KKTOvenConfigEntry) -> None:
        super().__init__(entry, "door")

    @property
    def is_on(self) -> bool | None:
        return self._device.door_open
