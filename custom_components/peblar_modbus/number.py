from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfElectricCurrent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import PeblarCoordinator
from .entity import PeblarEntity
from .registers import CONNECTOR_REGISTERS

MIN_CURRENT_A = 6.0
MAX_CURRENT_A = 32.0


class PeblarCurrentLimitNumber(PeblarEntity, NumberEntity):
    _attr_translation_key = "modbus_current_limit"
    _attr_device_class = None
    _attr_native_unit_of_measurement = UnitOfElectricCurrent.AMPERE
    _attr_native_min_value = MIN_CURRENT_A
    _attr_native_max_value = MAX_CURRENT_A
    _attr_native_step = 0.1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: PeblarCoordinator, connector: int) -> None:
        super().__init__(coordinator, "modbus_current_limit", connector)

    @property
    def native_value(self) -> float | None:
        value = self.value
        return None if value is None else round(value / 1000, 3)

    async def async_set_native_value(self, value: float) -> None:
        client = self.coordinator.client
        await client.write(
            CONNECTOR_REGISTERS["modbus_current_limit"],
            round(value * 1000),
            self._connector,
        )
        await self.coordinator.async_request_refresh()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PeblarCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    async_add_entities(
        PeblarCurrentLimitNumber(coordinator, connector)
        for connector in range(1, coordinator.connector_count + 1)
    )
