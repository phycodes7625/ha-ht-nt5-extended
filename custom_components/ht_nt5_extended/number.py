"""Number entities for HT-NT5 Extended."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN, GROUP_SOUND
from .coordinator import HTNT5Coordinator
from .entity import HTNT5Entity


@dataclass(frozen=True)
class NumberSpec:
    """Description of an integer Sony setting."""

    group: str
    target: str
    name: str
    icon: str
    fallback_min: float
    fallback_max: float
    fallback_step: float
    unit: str | None = None


SPECS = (
    NumberSpec(
        GROUP_SOUND,
        "subwooferLevel",
        "Subwoofer Level",
        "mdi:speaker-wireless",
        -6,
        6,
        1,
    ),
    NumberSpec(
        GROUP_SOUND,
        "avSyncMs",
        "A/V Sync",
        "mdi:sync",
        0,
        300,
        25,
        "ms",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up number entities."""
    coordinator: HTNT5Coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [
        HTNT5Number(coordinator, spec)
        for spec in SPECS
        if spec.target in coordinator.data.get(spec.group, {})
    ]
    async_add_entities(entities)


class HTNT5Number(HTNT5Entity, NumberEntity):
    """A writable numeric Sony setting."""

    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: HTNT5Coordinator, spec: NumberSpec) -> None:
        """Initialize the number entity."""
        super().__init__(coordinator, spec.group, spec.target, spec.name, spec.icon)
        self.spec = spec
        self._attr_native_unit_of_measurement = spec.unit

    def _limits(self) -> tuple[float, float, float]:
        """Read min/max/step from Sony's candidate metadata when provided."""
        setting = self.setting
        if setting is not None:
            for candidate in setting.candidate:
                if candidate.min is None and candidate.max is None and candidate.step is None:
                    continue
                try:
                    min_value = (
                        float(candidate.min)
                        if candidate.min is not None
                        else self.spec.fallback_min
                    )
                    max_value = (
                        float(candidate.max)
                        if candidate.max is not None
                        else self.spec.fallback_max
                    )
                    step = (
                        float(candidate.step)
                        if candidate.step is not None
                        else self.spec.fallback_step
                    )
                    return min_value, max_value, step
                except (TypeError, ValueError):
                    pass
        return self.spec.fallback_min, self.spec.fallback_max, self.spec.fallback_step

    @property
    def native_min_value(self) -> float:
        """Return minimum."""
        return self._limits()[0]

    @property
    def native_max_value(self) -> float:
        """Return maximum."""
        return self._limits()[1]

    @property
    def native_step(self) -> float:
        """Return step."""
        return self._limits()[2]

    @property
    def native_value(self) -> float | None:
        """Return current value."""
        setting = self.setting
        if setting is None:
            return None
        try:
            return float(setting.currentValue)
        except (TypeError, ValueError):
            return None

    async def async_set_native_value(self, value: float) -> None:
        """Set numeric value."""
        step = self.native_step
        if step.is_integer() and float(value).is_integer():
            raw = str(int(value))
        else:
            raw = str(value)
        await self.coordinator.async_set_setting(self.setting_group, self.target, raw)
