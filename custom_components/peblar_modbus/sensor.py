from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
    UnitOfSignalStrength,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import PeblarCoordinator
from .entity import PeblarEntity
from .registers import CP_STATES, CURRENT_LIMIT_SOURCES


@dataclass(frozen=True, kw_only=True)
class PeblarSensorDescription(SensorEntityDescription):
    value_fn: Callable[[Any], Any] = lambda v: v
    per_connector: bool = False


def _ma_to_a(value: Any) -> Any:
    return None if value is None else round(value / 1000, 3)


def _api_version(system: dict[str, Any]) -> Any:
    major = system.get("api_version_major")
    minor = system.get("api_version_minor")
    if major is None or minor is None:
        return None
    return f"{major}.{minor}"


SYSTEM_SENSORS: tuple[PeblarSensorDescription, ...] = (
    PeblarSensorDescription(
        key="serial_number",
        translation_key="serial_number",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="product_number",
        translation_key="product_number",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="firmware",
        translation_key="firmware",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="hardware_version",
        translation_key="hardware_version",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="phase_count",
        translation_key="phase_count",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="connector_count",
        translation_key="connector_count",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="wlan_signal_strength",
        translation_key="wlan_signal_strength",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfSignalStrength.DECIBELS_MILLIWATT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="cell_signal_strength",
        translation_key="cell_signal_strength",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfSignalStrength.DECIBELS_MILLIWATT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="uptime",
        translation_key="uptime",
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    PeblarSensorDescription(
        key="api_version",
        translation_key="api_version",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)

CONNECTOR_SENSORS: tuple[PeblarSensorDescription, ...] = (
    PeblarSensorDescription(
        key="energy_total",
        translation_key="energy_total",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.WATT_HOUR,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="session_energy",
        translation_key="session_energy",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL,
        native_unit_of_measurement=UnitOfEnergy.WATT_HOUR,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="power_total",
        translation_key="power_total",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="power_l1",
        translation_key="power_l1",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="power_l2",
        translation_key="power_l2",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="power_l3",
        translation_key="power_l3",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="voltage_l1",
        translation_key="voltage_l1",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="voltage_l2",
        translation_key="voltage_l2",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="voltage_l3",
        translation_key="voltage_l3",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="current_l1",
        translation_key="current_l1",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        value_fn=_ma_to_a,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="current_l2",
        translation_key="current_l2",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        value_fn=_ma_to_a,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="current_l3",
        translation_key="current_l3",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        value_fn=_ma_to_a,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="current_limit_actual",
        translation_key="current_limit_actual",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        value_fn=_ma_to_a,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="current_limit_source",
        translation_key="current_limit_source",
        device_class=SensorDeviceClass.ENUM,
        options=sorted(set(CURRENT_LIMIT_SOURCES.values())),
        value_fn=lambda v: CURRENT_LIMIT_SOURCES.get(v, "unknown") if v is not None else None,
        entity_category=EntityCategory.DIAGNOSTIC,
        per_connector=True,
    ),
    PeblarSensorDescription(
        key="cp_state",
        translation_key="cp_state",
        device_class=SensorDeviceClass.ENUM,
        options=CP_STATES,
        value_fn=lambda v: v if v in CP_STATES else None,
        per_connector=True,
    ),
    *(
        PeblarSensorDescription(
            key=f"warning_{i}",
            translation_key=f"warning_{i}",
            icon="mdi:alert",
            entity_category=EntityCategory.DIAGNOSTIC,
            per_connector=True,
        )
        for i in range(1, 6)
    ),
    *(
        PeblarSensorDescription(
            key=f"error_{i}",
            translation_key=f"error_{i}",
            icon="mdi:alert-circle",
            entity_category=EntityCategory.DIAGNOSTIC,
            per_connector=True,
        )
        for i in range(1, 6)
    ),
)

PHASE_KEYS = {
    "l2": ("power_l2", "voltage_l2", "current_l2"),
    "l3": ("power_l3", "voltage_l3", "current_l3"),
}


class PeblarSensor(PeblarEntity, SensorEntity):
    entity_description: PeblarSensorDescription

    def __init__(
        self,
        coordinator: PeblarCoordinator,
        description: PeblarSensorDescription,
        connector: int | None = None,
    ) -> None:
        super().__init__(coordinator, description.key, connector)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        if self._key == "api_version":
            return _api_version(self.system_data)
        return self.entity_description.value_fn(self.value)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PeblarCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    phase_count = coordinator.data["system"].get("phase_count") or 3
    skipped = set(PHASE_KEYS["l2"]) if phase_count < 2 else set()
    skipped |= set(PHASE_KEYS["l3"]) if phase_count < 3 else set()

    entities: list[PeblarSensor] = [
        PeblarSensor(coordinator, description) for description in SYSTEM_SENSORS
    ]
    for connector in range(1, coordinator.connector_count + 1):
        entities.extend(
            PeblarSensor(coordinator, description, connector)
            for description in CONNECTOR_SENSORS
            if description.key not in skipped
        )
    async_add_entities(entities)
