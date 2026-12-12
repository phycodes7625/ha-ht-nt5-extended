"""Config flow for HT-NT5 Extended."""

from __future__ import annotations

import asyncio
from typing import Any

from songpal import Device, SongpalException
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult

from .const import CONF_ENDPOINT, DEFAULT_ENDPOINT, DOMAIN


class HTNT5ExtendedConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for HT-NT5 Extended."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            endpoint = user_input[CONF_ENDPOINT].strip().rstrip("/")
            device = Device(endpoint)
            try:
                async with asyncio.timeout(10):
                    await device.get_supported_methods()
                    interface_info = await device.get_interface_information()
                    sysinfo = await device.get_system_info()
            except (SongpalException, TimeoutError, ValueError):
                errors["base"] = "cannot_connect"
            else:
                unique_id = (
                    sysinfo.macAddr
                    or sysinfo.wirelessMacAddr
                    or endpoint
                )
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                model = interface_info.modelName or "Sony audio device"
                return self.async_create_entry(
                    title=f"{model} Extended",
                    data={CONF_ENDPOINT: endpoint},
                )

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_ENDPOINT,
                    default=(
                        user_input.get(CONF_ENDPOINT, DEFAULT_ENDPOINT)
                        if user_input
                        else DEFAULT_ENDPOINT
                    ),
                ): str
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )
