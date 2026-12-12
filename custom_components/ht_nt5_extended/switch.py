"""Switch entities for HT-NT5 Extended."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    DOMAIN,
    GROUP_BLUETOOTH,
    GROUP_GOOGLECAST,
    GROUP_MISC,
    GROUP_POWER,
    GROUP_SOUND,
)
from .coordinator import HTNT5Coordinator
from .entity import HTNT5Entity


@dataclass(frozen=True)
class SwitchSpec:
    """Description of a boolean Sony setting."""

    group: str
    target: str
    name: str
    icon: str
    entity_category: EntityCategory | None = None


SPECS = (
    SwitchSpec(GROUP_SOUND, "nightMode", "Night Mode", "mdi:weather-night"),
    SwitchSpec(
        GROUP_BLUETOOTH,
        "standby",
        "Bluetooth Standby",
        "mdi:bluetooth-connect",
        EntityCategory.CONFIG,
    ),
    SwitchSpec(
        GROUP_BLUETOOTH,
        "aac",
        "Bluetooth AAC",
        "mdi:bluetooth-audio",
        EntityCategory.CONFIG,
    ),
    SwitchSpec(
        GROUP_BLUETOOTH,
        "ldac",
        "Bluetooth LDAC",
        "mdi:bluetooth-audio",
        EntityCategory.CONFIG,
    ),
    SwitchSpec(
        GROUP_POWER,
        "quickStartMode",
        "Quick Start / Network Standby",
        "mdi:power-sleep",
        EntityCategory.CONFIG,
    ),
    SwitchSpec(
        GROUP_POWER,
        "wolMode",
        "Remote Start / Wake-on-LAN",
        "mdi:lan-connect",
        EntityCategory.CONFIG,
    ),
    SwitchSpec(
        GROUP_MISC,
        "swAutoUpdate",
        "Automatic Software Update",
        "mdi:update",
        EntityCategory.CONFIG,
    ),
    SwitchSpec(
        GROUP_GOOGLECAST,
        "privacySetting",
        "Google Cast Share Usage Data",
        "mdi:shield-account",
        EntityCategory.CONFIG,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up switches."""
    coordinator: HTNT5Coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [
        HTNT5Switch(coordinator, spec)
        for spec in SPECS
        if spec.target in coordinator.data.get(spec.group, {})
    ]
    async_add_entities(entities)


class HTNT5Switch(HTNT5Entity, SwitchEntity):
    """A writable boolean Sony setting."""

    def __init__(self, coordinator: HTNT5Coordinator, spec: SwitchSpec) -> None:
        """Initialize the switch."""
        super().__init__(coordinator, spec.group, spec.target, spec.name, spec.icon)
        self._attr_entity_category = spec.entity_category

    @property
    def is_on(self) -> bool | None:
        """Return true if the setting is on."""
        setting = self.setting
        if setting is None:
            return None
        return str(setting.currentValue).lower() == "on"

    async def async_turn_on(self, **kwargs) -> None:
        """Turn setting on."""
        await self.coordinator.async_set_setting(self.setting_group, self.target, "on")

    async def async_turn_off(self, **kwargs) -> None:
        """Turn setting off."""
        await self.coordinator.async_set_setting(self.setting_group, self.target, "off")
