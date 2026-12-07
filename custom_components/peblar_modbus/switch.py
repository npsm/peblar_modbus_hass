from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import PeblarCoordinator
from .entity import PeblarEntity
from .registers import CONNECTOR_REGISTERS

MIN_CURRENT_MA = 6000


class PeblarForce1PhaseSwitch(PeblarEntity, SwitchEntity):
    _attr_translation_key = "force_1_phase"

    def __init__(self, coordinator: PeblarCoordinator, connector: int) -> None:
        super().__init__(coordinator, "force_1_phase", connector)

    @property
    def is_on(self) -> bool | None:
        value = self.value
        return None if value is None else bool(value)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.client.write(
            CONNECTOR_REGISTERS["force_1_phase"], True, self._connector
        )
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.client.write(
            CONNECTOR_REGISTERS["force_1_phase"], False, self._connector
        )
        await self.coordinator.async_request_refresh()


class PeblarChargingSwitch(PeblarEntity, SwitchEntity):
    _attr_translation_key = "charging_enabled"

    def __init__(self, coordinator: PeblarCoordinator, connector: int) -> None:
        super().__init__(coordinator, "charging_enabled", connector)

    @property
    def value(self) -> Any:
        return self.connector_data.get("modbus_current_limit")

    @property
    def is_on(self) -> bool | None:
        value = self.value
        return None if value is None else value > 0

    async def async_turn_on(self, **kwargs: Any) -> None:
        limit = self.coordinator.data.get("resume_current_ma", {}).get(self._connector)
        if not limit or limit < MIN_CURRENT_MA:
            actual = self.connector_data.get("current_limit_actual")
            limit = actual if actual and actual >= MIN_CURRENT_MA else MIN_CURRENT_MA
        await self.coordinator.client.write(
            CONNECTOR_REGISTERS["modbus_current_limit"], int(limit), self._connector
        )
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        current = self.value
        if current and current > 0:
            self.coordinator.data.setdefault("resume_current_ma", {})[
                self._connector
            ] = current
        await self.coordinator.client.write(
            CONNECTOR_REGISTERS["modbus_current_limit"], 0, self._connector
        )
        await self.coordinator.async_request_refresh()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PeblarCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    system = coordinator.data["system"]
    phase_count = system.get("phase_count") or 0
    independent_relay = bool(system.get("independent_relay"))

    entities: list[SwitchEntity] = []
    for connector in range(1, coordinator.connector_count + 1):
        entities.append(PeblarChargingSwitch(coordinator, connector))
        if independent_relay and phase_count > 1:
            entities.append(PeblarForce1PhaseSwitch(coordinator, connector))
    async_add_entities(entities)
