from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import PeblarCoordinator


class PeblarEntity(CoordinatorEntity[PeblarCoordinator]):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PeblarCoordinator,
        key: str,
        connector: int | None = None,
    ) -> None:
        super().__init__(coordinator)
        self._key = key
        self._connector = connector
        serial = self.system_data.get("serial_number") or "unknown"
        suffix = f" {connector}" if connector else ""
        self._attr_unique_id = f"{serial}_{key}{suffix}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, serial)},
            manufacturer=MANUFACTURER,
            name=f"Peblar {serial}",
            model=self.system_data.get("product_number") or None,
            sw_version=self.system_data.get("firmware") or None,
            hw_version=(
                str(self.system_data.get("hardware_version"))
                if self.system_data.get("hardware_version") is not None
                else None
            ),
        )

    @property
    def system_data(self) -> dict[str, Any]:
        return self.coordinator.data["system"]

    @property
    def connector_data(self) -> dict[str, Any]:
        if self._connector is None:
            return {}
        return self.coordinator.data["connectors"].get(self._connector, {})

    @property
    def value(self) -> Any:
        if self._connector is None:
            return self.system_data.get(self._key)
        return self.connector_data.get(self._key)
