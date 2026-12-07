from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import PeblarCoordinator
from .entity import PeblarEntity


@dataclass(frozen=True, kw_only=True)
class PeblarBinarySensorDescription(BinarySensorEntityDescription):
    value_fn: Any = lambda v: v


CONNECTOR_BINARY_SENSORS: tuple[PeblarBinarySensorDescription, ...] = (
    PeblarBinarySensorDescription(
        key="lock_state",
        translation_key="lock_state",
        device_class=BinarySensorDeviceClass.LOCK,
    ),
    PeblarBinarySensorDescription(
        key="warnings_active",
        translation_key="warnings_active",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda data: any(
            data.get(f"warning_{i}") for i in range(1, 6)
        ),
    ),
    PeblarBinarySensorDescription(
        key="errors_active",
        translation_key="errors_active",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda data: any(data.get(f"error_{i}") for i in range(1, 6)),
    ),
)


class PeblarBinarySensor(PeblarEntity, BinarySensorEntity):
    entity_description: PeblarBinarySensorDescription

    def __init__(
        self,
        coordinator: PeblarCoordinator,
        description: PeblarBinarySensorDescription,
        connector: int,
    ) -> None:
        super().__init__(coordinator, description.key, connector)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        if self._key in ("warnings_active", "errors_active"):
            result = self.entity_description.value_fn(self.connector_data)
            return bool(result) if result is not None else None
        value = self.value
        return None if value is None else bool(value)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PeblarCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    async_add_entities(
        PeblarBinarySensor(coordinator, description, connector)
        for connector in range(1, coordinator.connector_count + 1)
        for description in CONNECTOR_BINARY_SENSORS
    )
