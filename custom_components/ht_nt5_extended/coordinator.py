"""Data coordinator for HT-NT5 Extended."""

from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable

from songpal import Device, SongpalException
from songpal.containers import Setting

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DOMAIN,
    GROUP_BLUETOOTH,
    GROUP_GOOGLECAST,
    GROUP_MISC,
    GROUP_POWER,
    GROUP_SOUND,
    UPDATE_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)


class HTNT5Coordinator(DataUpdateCoordinator[dict[str, dict[str, Setting]]]):
    """Coordinate polling and writes for the Sony soundbar."""

    def __init__(
        self,
        hass: HomeAssistant,
        device: Device,
        entry: ConfigEntry,
        sysinfo: Any,
        interface_info: Any,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
            config_entry=entry,
        )
        self.device = device
        self.entry = entry
        self.sysinfo = sysinfo
        self.interface_info = interface_info

    @staticmethod
    def _index(settings: list[Setting]) -> dict[str, Setting]:
        """Index available settings by Sony target name."""
        return {
            setting.target: setting
            for setting in settings
            if setting.target and setting.isAvailable is not False
        }

    async def _fetch_group(
        self,
        group: str,
        fetcher: Callable[[], Awaitable[list[Setting]]],
        *,
        required: bool = False,
    ) -> dict[str, Setting]:
        """Fetch one group, preserving the previous value for optional groups."""
        try:
            return self._index(await fetcher())
        except (SongpalException, KeyError, TypeError, ValueError) as err:
            if required:
                raise
            _LOGGER.debug("Unable to refresh optional %s settings: %s", group, err)
            if self.data:
                return self.data.get(group, {})
            return {}

    async def _async_update_data(self) -> dict[str, dict[str, Setting]]:
        """Read current values from the soundbar."""
        try:
            sound = await self._fetch_group(
                GROUP_SOUND, self.device.get_sound_settings, required=True
            )
        except (SongpalException, KeyError, TypeError, ValueError) as err:
            raise UpdateFailed(f"Unable to read HT-NT5 sound settings: {err}") from err

        bluetooth = await self._fetch_group(
            GROUP_BLUETOOTH, self.device.get_bluetooth_settings
        )
        power = await self._fetch_group(GROUP_POWER, self.device.get_power_settings)
        googlecast = await self._fetch_group(
            GROUP_GOOGLECAST, self.device.get_googlecast_settings
        )
        misc = await self._fetch_group(GROUP_MISC, self.device.get_misc_settings)

        return {
            GROUP_SOUND: sound,
            GROUP_BLUETOOTH: bluetooth,
            GROUP_POWER: power,
            GROUP_GOOGLECAST: googlecast,
            GROUP_MISC: misc,
        }

    async def async_set_setting(self, group: str, target: str, value: str) -> None:
        """Write a Sony setting and immediately refresh state."""
        if group == GROUP_SOUND:
            await self.device.set_sound_settings(target, value)
        elif group == GROUP_BLUETOOTH:
            await self.device.set_bluetooth_settings(target, value)
        elif group == GROUP_POWER:
            await self.device.set_power_settings(target, value)
        elif group == GROUP_GOOGLECAST:
            await self.device.set_googlecast_settings(target, value)
        elif group == GROUP_MISC:
            await self.device.set_misc_settings(target, value)
        else:
            raise ValueError(f"Unknown setting group: {group}")

        await self.async_request_refresh()
