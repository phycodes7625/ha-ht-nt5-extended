"""Base entities for HT-NT5 Extended."""

from __future__ import annotations

from songpal.containers import Setting

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import HTNT5Coordinator


class HTNT5Entity(CoordinatorEntity[HTNT5Coordinator]):
    """Base class for HT-NT5 Extended entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HTNT5Coordinator,
        group: str,
        target: str,
        name: str,
        icon: str | None = None,
    ) -> None:
        """Initialize an entity."""
        super().__init__(coordinator)
        self.setting_group = group
        self.target = target
        self._attr_name = name
        self._attr_icon = icon

        mac = coordinator.sysinfo.macAddr or coordinator.sysinfo.wirelessMacAddr
        base_id = mac.replace(":", "") if mac else coordinator.entry.entry_id
        self._attr_unique_id = f"{base_id}_{group}_{target}"

    @property
    def setting(self) -> Setting | None:
        """Return the latest Sony setting."""
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get(self.setting_group, {}).get(self.target)

    @property
    def available(self) -> bool:
        """Return availability."""
        return super().available and self.setting is not None

    @property
    def device_info(self) -> DeviceInfo:
        """Return device registry information and merge with core SongPal by MAC."""
        sysinfo = self.coordinator.sysinfo
        interface_info = self.coordinator.interface_info
        mac = sysinfo.macAddr or sysinfo.wirelessMacAddr
        connections: set[tuple[str, str]] = set()
        if sysinfo.macAddr:
            connections.add((dr.CONNECTION_NETWORK_MAC, sysinfo.macAddr))
        if sysinfo.wirelessMacAddr:
            connections.add((dr.CONNECTION_NETWORK_MAC, sysinfo.wirelessMacAddr))

        identifiers = {(DOMAIN, mac)} if mac else {(DOMAIN, self.coordinator.entry.entry_id)}
        return DeviceInfo(
            identifiers=identifiers,
            connections=connections,
            manufacturer="Sony Corporation",
            model=interface_info.modelName or "HT-NT5",
            name=interface_info.modelName or "HT-NT5",
            sw_version=sysinfo.version,
        )
