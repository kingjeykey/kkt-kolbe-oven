"""Tuya local device communication for KKT Kolbe Oven."""
from __future__ import annotations

import logging
import threading
from typing import Any, Callable

import tinytuya

from .const import (
    DP_DOOR_STATE,
    DP_MODE,
    DP_STATUS,
    DP_SWITCH,
    DP_TEMPERATURE,
    DP_TIME,
    MAX_FAILURES,
)

_LOGGER = logging.getLogger(__name__)

# tinytuya error code for "Check device key or version"
ERR_KEY_OR_VERSION = "914"


class KKTOvenError(Exception):
    """Communication with the oven failed."""

    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        self.code = code

    @property
    def invalid_key(self) -> bool:
        """Return True if the error points to a wrong local key."""
        return self.code == ERR_KEY_OR_VERSION


class KKTOvenDevice:
    """Representation of a KKT Kolbe Oven using local Tuya protocol.

    All methods do blocking network I/O and must run in the executor.
    Every call to the device goes through one lock, because polling and
    commands must not overlap.
    """

    def __init__(self, device_id: str, local_key: str, ip_address: str) -> None:
        self.device_id = device_id
        self.ip_address = ip_address
        self._lock = threading.Lock()
        self._status: dict[str, Any] = {}
        self._failures = 0
        self._device = tinytuya.Device(
            dev_id=device_id,
            address=ip_address,
            local_key=local_key,
            version=3.3,
        )
        # A new connection for every call: with a persistent socket the oven's
        # unsolicited messages queue up and status() returned stale values
        # (door and power showed up late or not at all).
        self._device.set_socketPersistent(False)

    def _drop_connection(self) -> None:
        """Close the socket; tinytuya opens a new one on the next call."""
        try:
            self._device.close()
        except Exception:  # noqa: BLE001
            pass

    def _call(self, func: Callable[..., Any], *args: Any) -> Any:
        """Run a tinytuya call, raising KKTOvenError on any failure.

        tinytuya mostly reports errors as {"Error": ..., "Err": code}
        instead of raising, so both cases are handled here.
        """
        with self._lock:
            try:
                result = func(*args)
            except Exception as err:
                self._drop_connection()
                raise KKTOvenError(str(err)) from err
            if isinstance(result, dict) and "Error" in result:
                self._drop_connection()
                raise KKTOvenError(
                    str(result["Error"]), str(result.get("Err") or "") or None
                )
            return result

    def update_status(self) -> dict[str, Any]:
        """Query the device and merge the (possibly partial) DPs.

        Single failures keep the last known values; after MAX_FAILURES in a
        row (or when no data was ever received) the error is raised.
        """
        try:
            result = self._call(self._device.status)
        except KKTOvenError as err:
            self._failures += 1
            if not self._status or self._failures >= MAX_FAILURES:
                raise
            _LOGGER.debug(
                "Status query failed (%s/%s): %s", self._failures, MAX_FAILURES, err
            )
            return self.snapshot()

        self._failures = 0
        _LOGGER.debug("Raw status from device: %s", result)
        if isinstance(result, dict) and isinstance(result.get("dps"), dict):
            self._status.update(result["dps"])
        else:
            _LOGGER.debug("Status response without DPs: %s", result)
        return self.snapshot()

    def _set(self, dp: str, value: Any) -> None:
        result = self._call(self._device.set_value, dp, value)
        _LOGGER.debug("Set DP %s to %s: %s", dp, value, result)
        # Show the new value right away; a real answer from the device wins.
        self._status[dp] = value
        if isinstance(result, dict) and isinstance(result.get("dps"), dict):
            self._status.update(result["dps"])

    def set_power(self, state: bool) -> None:
        self._set(DP_SWITCH, state)

    def set_mode(self, mode: str) -> None:
        self._set(DP_MODE, mode)

    def set_temperature(self, temperature: int) -> None:
        self._set(DP_TEMPERATURE, temperature)

    def set_time(self, minutes: int) -> None:
        self._set(DP_TIME, minutes)

    def close(self) -> None:
        """Close the connection to the device."""
        with self._lock:
            self._drop_connection()

    def snapshot(self) -> dict[str, Any]:
        """Return a copy of all known DPs."""
        return dict(self._status)

    @property
    def is_on(self) -> bool:
        return bool(self._status.get(DP_SWITCH, False))

    @property
    def current_mode(self) -> str | None:
        mode = self._status.get(DP_MODE)
        return None if mode is None else str(mode)

    @property
    def current_temperature(self) -> int | None:
        return self._status.get(DP_TEMPERATURE)

    @property
    def current_time(self) -> int | None:
        return self._status.get(DP_TIME)

    @property
    def door_open(self) -> bool | None:
        value = self._status.get(DP_DOOR_STATE)
        return None if value is None else bool(value)

    @property
    def status(self) -> str | None:
        value = self._status.get(DP_STATUS)
        return None if value is None else str(value)
