"""HT-NT5 Extended integration."""

from __future__ import annotations

import asyncio

from songpal import Device, SongpalException

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import CONF_ENDPOINT, DOMAIN
from .coordinator import HTNT5Coordinator

PLATFORMS: list[Platform] = [Platform.SWITCH, Platform.SELECT, Platform.NUMBER]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up HT-NT5 Extended from a config entry."""
    endpoint: str = entry.data[CONF_ENDPOINT]
    device = Device(endpoint)

    try:
        async with asyncio.timeout(10):
            await device.get_supported_methods()
            sysinfo = await device.get_system_info()
            interface_info = await device.get_interface_information()
    except (SongpalException, TimeoutError) as err:
        raise ConfigEntryNotReady(f"Unable to connect to HT-NT5 at {endpoint}") from err

    coordinator = HTNT5Coordinator(
        hass=hass,
        device=device,
        entry=entry,
        sysinfo=sysinfo,
        interface_info=interface_info,
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unloaded
