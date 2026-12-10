"""Button platform for KKT Kolbe Oven."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KKTOvenConfigEntry
from .const import COOKING_PROGRAMS, DEFAULT_PROGRAM
from .entity import KKTOvenEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KKTOvenConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KKTOvenStartButton(entry)])


class KKTOvenStartButton(KKTOvenEntity, ButtonEntity):
    """Start the oven with the selected program and temperature."""

    _attr_name = "Start"
    _attr_translation_key = "start"
    _attr_icon = "mdi:play"

    def __init__(self, entry: KKTOvenConfigEntry) -> None:
        super().__init__(entry, "start")

    async def async_press(self) -> None:
        # Keep the selected program; only fall back to the default if none is set.
        if self._device.current_mode not in COOKING_PROGRAMS:
            await self._async_send(self._device.set_mode, DEFAULT_PROGRAM)
        await self._async_send(self._device.set_power, True)
