"""Diagnostics for KKT Kolbe Oven (shows all raw DPs, e.g. to find the door DP)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import KKTOvenConfigEntry
from .const import CONF_DEVICE_ID, CONF_IP_ADDRESS, CONF_LOCAL_KEY

TO_REDACT = {CONF_LOCAL_KEY, CONF_DEVICE_ID, CONF_IP_ADDRESS}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: KKTOvenConfigEntry
) -> dict[str, Any]:
    data = entry.runtime_data
    return {
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "last_update_success": data.coordinator.last_update_success,
        "dps": data.device.snapshot(),
    }
