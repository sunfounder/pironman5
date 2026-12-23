"""Data update coordinator for the SunFounder Pironman 5 integration."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import PironmanApi, PironmanApiError
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class PironmanCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Poll device info, live data and config from the local REST API."""

    def __init__(self, hass: HomeAssistant, api: PironmanApi) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.api = api

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            info = await self.api.async_get_device_info()
            data = await self.api.async_get_data()
            config = await self.api.async_get_config()
        except PironmanApiError as err:
            raise UpdateFailed(str(err)) from err
        return {"info": info, "data": data, "config": config}
