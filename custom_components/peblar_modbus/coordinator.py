from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import PeblarModbusClient
from .const import DOMAIN
from .registers import CONNECTOR_REGISTERS, SYSTEM_REGISTERS

_LOGGER = logging.getLogger(__name__)


class PeblarCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(
        self,
        hass: HomeAssistant,
        client: PeblarModbusClient,
        scan_interval: int,
        connector_count: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.client = client
        self.connector_count = connector_count

    async def _async_update_data(self) -> dict[str, Any]:
        system: dict[str, Any] = {}
        for key, register in SYSTEM_REGISTERS.items():
            system[key] = await self.client.read_safe(register)

        if system.get("api_version_major") != 1:
            raise UpdateFailed("Unsupported Peblar Modbus API version")

        connectors: dict[int, dict[str, Any]] = {}
        for connector in range(1, self.connector_count + 1):
            data: dict[str, Any] = {}
            for key, register in CONNECTOR_REGISTERS.items():
                data[key] = await self.client.read_safe(register, connector)
            connectors[connector] = data

        if all(
            value is None
            for connector in connectors.values()
            for key, value in connector.items()
            if key != "modbus_current_limit"
        ):
            raise UpdateFailed("No response from charger")

        return {"system": system, "connectors": connectors}
