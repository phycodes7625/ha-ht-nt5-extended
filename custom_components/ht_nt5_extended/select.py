"""Select entities for HT-NT5 Extended."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN, GROUP_BLUETOOTH, GROUP_SOUND
from .coordinator import HTNT5Coordinator
from .entity import HTNT5Entity


@dataclass(frozen=True)
class SelectSpec:
    """Description of an enum Sony setting."""

    group: str
    target: str
    name: str
    icon: str
    entity_category: EntityCategory | None = None


SPECS = (
    SelectSpec(GROUP_SOUND, "voice", "Voice", "mdi:account-voice"),
    SelectSpec(GROUP_SOUND, "footballMode", "Football Mode", "mdi:stadium"),
    SelectSpec(GROUP_SOUND, "dualMono", "Dual Mono", "mdi:surround-sound"),
    SelectSpec(
        GROUP_BLUETOOTH,
        "mode",
        "Bluetooth Mode",
        "mdi:bluetooth",
        EntityCategory.CONFIG,
    ),
    SelectSpec(
        GROUP_BLUETOOTH,
        "ldacQuality",
        "LDAC Quality",
        "mdi:waveform",
        EntityCategory.CONFIG,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up selects."""
    coordinator: HTNT5Coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [
        HTNT5Select(coordinator, spec)
        for spec in SPECS
        if spec.target in coordinator.data.get(spec.group, {})
    ]
    async_add_entities(entities)


class HTNT5Select(HTNT5Entity, SelectEntity):
    """A writable enum Sony setting."""

    def __init__(self, coordinator: HTNT5Coordinator, spec: SelectSpec) -> None:
        """Initialize the select."""
        super().__init__(coordinator, spec.group, spec.target, spec.name, spec.icon)
        self._attr_entity_category = spec.entity_category

    def _candidate_map(self) -> dict[str, str]:
        """Map friendly labels to raw Sony values."""
        setting = self.setting
        if setting is None:
            return {}

        result: dict[str, str] = {}
        for candidate in setting.candidate:
            if candidate.isAvailable is False:
                continue
            raw = str(candidate.value)
            label = str(candidate.title).strip() if candidate.title else raw
            # Avoid duplicate labels while retaining every raw value.
            if label in result and result[label] != raw:
                label = f"{label} ({raw})"
            result[label] = raw
        return result

    @property
    def options(self) -> list[str]:
        """Return selectable friendly options."""
        return list(self._candidate_map())

    @property
    def current_option(self) -> str | None:
        """Return the active friendly option."""
        setting = self.setting
        if setting is None:
            return None
        current = str(setting.currentValue)
        for label, raw in self._candidate_map().items():
            if raw == current:
                return label
        return current

    async def async_select_option(self, option: str) -> None:
        """Select an option."""
        candidate_map = self._candidate_map()
        raw = candidate_map.get(option, option)
        await self.coordinator.async_set_setting(self.setting_group, self.target, raw)
