"""KKT Kolbe Oven integration for Home Assistant."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_DEVICE_ID, CONF_IP_ADDRESS, CONF_LOCAL_KEY, DOMAIN, PLATFORMS
from .tuya_device import KKTOvenDevice, KKTOvenError

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(seconds=5)


@dataclass
class KKTOvenData:
    """Runtime data of a config entry."""

    device: KKTOvenDevice
    coordinator: DataUpdateCoordinator[dict[str, Any]]


KKTOvenConfigEntry = ConfigEntry[KKTOvenData]


async def async_setup_entry(hass: HomeAssistant, entry: KKTOvenConfigEntry) -> bool:
    """Set up KKT Kolbe Oven from a config entry."""
    device = await hass.async_add_executor_job(
        KKTOvenDevice,
        entry.data[CONF_DEVICE_ID],
        entry.data[CONF_LOCAL_KEY],
        entry.data[CONF_IP_ADDRESS],
    )

    async def async_update_data() -> dict[str, Any]:
        """Fetch data from the oven."""
        try:
            return await hass.async_add_executor_job(device.update_status)
        except KKTOvenError as err:
            raise UpdateFailed(f"Backofen nicht erreichbar: {err}") from err

    coordinator: DataUpdateCoordinator[dict[str, Any]] = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"{DOMAIN}_{entry.entry_id}",
        update_method=async_update_data,
        update_interval=SCAN_INTERVAL,
    )

    try:
        await coordinator.async_config_entry_first_refresh()
    except ConfigEntryNotReady:
        await hass.async_add_executor_job(device.close)
        raise

    entry.runtime_data = KKTOvenData(device=device, coordinator=coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: KKTOvenConfigEntry) -> bool:
    """Unload a config entry and close the connection to the oven."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await hass.async_add_executor_job(entry.runtime_data.device.close)
    return unload_ok
