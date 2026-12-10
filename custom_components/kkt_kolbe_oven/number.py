"""Number platform for KKT Kolbe Oven."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import KKTOvenConfigEntry
from .const import TEMP_MAX, TEMP_MIN, TIME_MAX, TIME_MIN
from .entity import KKTOvenEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: KKTOvenConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([KKTOvenTemperature(entry), KKTOvenTime(entry)])


class KKTOvenTemperature(KKTOvenEntity, NumberEntity):
    """Target temperature."""

    _attr_name = "Temperatur"
    _attr_icon = "mdi:thermometer"
    _attr_native_min_value = TEMP_MIN
    _attr_native_max_value = TEMP_MAX
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_mode = NumberMode.BOX

    def __init__(self, entry: KKTOvenConfigEntry) -> None:
        super().__init__(entry, "temperature")

    @property
    def native_value(self) -> float | None:
        return self._device.current_temperature

    async def async_set_native_value(self, value: float) -> None:
        await self._async_send(self._device.set_temperature, int(value))


class KKTOvenTime(KKTOvenEntity, NumberEntity):
    """Timer in minutes."""

    _attr_name = "Zeit"
    _attr_icon = "mdi:timer-outline"
    _attr_native_min_value = TIME_MIN
    _attr_native_max_value = TIME_MAX
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_mode = NumberMode.BOX

    def __init__(self, entry: KKTOvenConfigEntry) -> None:
        super().__init__(entry, "time")

    @property
    def native_value(self) -> float | None:
        return self._device.current_time

    async def async_set_native_value(self, value: float) -> None:
        await self._async_send(self._device.set_time, int(value))
