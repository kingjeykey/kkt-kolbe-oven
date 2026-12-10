"""Base entity for KKT Kolbe Oven."""
from __future__ import annotations

from typing import Any, Callable

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from . import KKTOvenConfigEntry
from .const import CONF_DEVICE_ID, DOMAIN, MANUFACTURER, MODEL
from .tuya_device import KKTOvenError


class KKTOvenEntity(CoordinatorEntity[DataUpdateCoordinator[dict[str, Any]]]):
    """Common base: device info, unique id, sending commands."""

    _attr_has_entity_name = True

    def __init__(self, entry: KKTOvenConfigEntry, key: str) -> None:
        super().__init__(entry.runtime_data.coordinator)
        self._device = entry.runtime_data.device
        device_id = entry.data[CONF_DEVICE_ID]
        self._attr_unique_id = f"{device_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=entry.title,
            manufacturer=MANUFACTURER,
            model=MODEL,
        )

    async def _async_send(self, func: Callable[..., None], *args: Any) -> None:
        """Send a command and show the new state right away."""
        try:
            await self.hass.async_add_executor_job(func, *args)
        except KKTOvenError as err:
            raise HomeAssistantError(
                f"Befehl an den Backofen fehlgeschlagen: {err}"
            ) from err
        self.coordinator.async_set_updated_data(self._device.snapshot())
