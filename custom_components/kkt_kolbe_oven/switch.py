"""Switch platform for KKT Kolbe Oven."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KKTOvenConfigEntry
from .entity import KKTOvenEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KKTOvenConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KKTOvenSwitch(entry)])


class KKTOvenSwitch(KKTOvenEntity, SwitchEntity):
    """Power switch."""

    _attr_name = None
    _attr_icon = "mdi:stove"

    def __init__(self, entry: KKTOvenConfigEntry) -> None:
        super().__init__(entry, "switch")

    @property
    def is_on(self) -> bool:
        return self._device.is_on

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._async_send(self._device.set_power, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_send(self._device.set_power, False)
