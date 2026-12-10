"""Config flow for KKT Kolbe Oven integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.core import HomeAssistant
import homeassistant.helpers.config_validation as cv

from .const import (
    CONF_DEVICE_ID,
    CONF_IP_ADDRESS,
    CONF_LOCAL_KEY,
    CONF_NAME,
    DEFAULT_NAME,
    DOMAIN,
)
from .tuya_device import KKTOvenDevice, KKTOvenError

_LOGGER = logging.getLogger(__name__)

DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_DEVICE_ID): cv.string,
        vol.Required(CONF_LOCAL_KEY): cv.string,
        vol.Required(CONF_IP_ADDRESS): cv.string,
        vol.Optional(CONF_NAME, default=DEFAULT_NAME): cv.string,
    }
)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> None:
    """Connect once to check the data; always close the test connection."""
    device = await hass.async_add_executor_job(
        KKTOvenDevice,
        data[CONF_DEVICE_ID],
        data[CONF_LOCAL_KEY],
        data[CONF_IP_ADDRESS],
    )
    try:
        status = await hass.async_add_executor_job(device.update_status)
    finally:
        await hass.async_add_executor_job(device.close)
    if not status:
        raise KKTOvenError("Keine Daten vom Gerät erhalten")


async def _async_try_connect(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, str]:
    """Return form errors (empty if the connection works)."""
    try:
        await validate_input(hass, data)
    except KKTOvenError as err:
        _LOGGER.debug("Connection test failed: %s", err)
        return {"base": "invalid_auth" if err.invalid_key else "cannot_connect"}
    except Exception:  # noqa: BLE001
        _LOGGER.exception("Unexpected exception")
        return {"base": "unknown"}
    return {}


class KKTOvenConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for KKT Kolbe Oven."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_DEVICE_ID])
            self._abort_if_unique_id_configured()
            errors = await _async_try_connect(self.hass, user_input)
            if not errors:
                return self.async_create_entry(
                    title=user_input.get(CONF_NAME) or DEFAULT_NAME, data=user_input
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(DATA_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change IP address or local key of an existing oven."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        assert entry is not None
        errors: dict[str, str] = {}

        if user_input is not None:
            data = {**entry.data, **user_input}
            # Many Tuya devices accept only one local connection: free it for the test.
            runtime_data = getattr(entry, "runtime_data", None)
            if runtime_data is not None:
                await self.hass.async_add_executor_job(runtime_data.device.close)
            errors = await _async_try_connect(self.hass, data)
            if not errors:
                return self.async_update_reload_and_abort(
                    entry, data=data, reason="reconfigure_successful"
                )

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_IP_ADDRESS, default=entry.data[CONF_IP_ADDRESS]
                ): cv.string,
                vol.Required(
                    CONF_LOCAL_KEY, default=entry.data[CONF_LOCAL_KEY]
                ): cv.string,
            }
        )
        return self.async_show_form(
            step_id="reconfigure", data_schema=schema, errors=errors
        )
