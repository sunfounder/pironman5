"""Config flow for the SunFounder Pironman 5 integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import PironmanApi, PironmanApiError
from .const import DEFAULT_HOST, DEFAULT_PORT, DOMAIN


class Pironman5ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for SunFounder Pironman 5."""

    VERSION = 1

    async def async_step_hassio(self, discovery_info: Any) -> config_entries.ConfigFlowResult:
        """Handle discovery from the Pironman 5 add-on (Supervisor discovery)."""
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        return await self.async_step_user()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = str(user_input[CONF_HOST]).strip()
            port = int(user_input[CONF_PORT])
            api = PironmanApi(async_get_clientsession(self.hass), host, port)
            try:
                info = await api.async_get_device_info()
            except PironmanApiError:
                errors["base"] = "cannot_connect"
            else:
                device_id = str(info.get("id") or "")
                if not device_id.startswith("pironman5"):
                    errors["base"] = "wrong_device"
                else:
                    await self.async_set_unique_id(device_id)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=str(info.get("name") or "Pironman 5"),
                        data={CONF_HOST: host, CONF_PORT: port},
                    )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
                    vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
                }
            ),
            errors=errors,
        )
