"""Select platform for KKT Kolbe Oven."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KKTOvenConfigEntry
from .const import COOKING_PROGRAMS, PROGRAM_TO_CODE
from .entity import KKTOvenEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KKTOvenConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KKTOvenProgramSelect(entry)])


class KKTOvenProgramSelect(KKTOvenEntity, SelectEntity):
    """Program selector."""

    _attr_name = "Programm"
    _attr_icon = "mdi:format-list-bulleted"
    _attr_options = list(COOKING_PROGRAMS.values())

    def __init__(self, entry: KKTOvenConfigEntry) -> None:
        super().__init__(entry, "program")

    @property
    def current_option(self) -> str | None:
        return COOKING_PROGRAMS.get(self._device.current_mode or "")

    async def async_select_option(self, option: str) -> None:
        code = PROGRAM_TO_CODE.get(option)
        if code is None:
            raise ServiceValidationError(f"Unbekanntes Programm: {option}")
        await self._async_send(self._device.set_mode, code)
