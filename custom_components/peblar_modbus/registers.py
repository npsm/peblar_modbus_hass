from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

INPUT_REGISTER_BASE = 30_000
HOLDING_REGISTER_BASE = 40_000
CONNECTOR_OFFSET = 1_000


class DataType(Enum):
    INT64 = "int64"
    INT32 = "int32"
    UINT32 = "uint32"
    UINT16 = "uint16"
    STRING = "string"
    BOOLEAN = "boolean"


@dataclass(frozen=True)
class Register:
    key: str
    address: int
    size: int
    data_type: DataType
    per_connector: bool = False
    writable: bool = False


def decode_registers(registers: list[int], data_type: DataType) -> Any:
    raw = b"".join(reg.to_bytes(2, "big") for reg in registers)
    if data_type is DataType.INT64:
        return int.from_bytes(raw, "big", signed=True)
    if data_type is DataType.INT32:
        return int.from_bytes(raw, "big", signed=True)
    if data_type is DataType.UINT32:
        return int.from_bytes(raw, "big", signed=False)
    if data_type is DataType.UINT16:
        return int.from_bytes(raw, "big", signed=False)
    if data_type is DataType.BOOLEAN:
        return int.from_bytes(raw, "big", signed=False) == 1
    if data_type is DataType.STRING:
        return raw.decode("ascii", errors="ignore").strip("\x00").strip()
    raise ValueError(f"Unsupported data type: {data_type}")


def encode_registers(value: Any, data_type: DataType, size: int) -> list[int]:
    if data_type is DataType.BOOLEAN:
        raw = (1 if value else 0).to_bytes(size * 2, "big")
    elif data_type in (DataType.INT64, DataType.INT32):
        raw = int(value).to_bytes(size * 2, "big", signed=True)
    elif data_type in (DataType.UINT32, DataType.UINT16):
        raw = int(value).to_bytes(size * 2, "big", signed=False)
    elif data_type is DataType.STRING:
        raw = str(value).encode("ascii")[: size * 2].ljust(size * 2, b"\x00")
    else:
        raise ValueError(f"Unsupported data type: {data_type}")
    return [int.from_bytes(raw[i : i + 2], "big") for i in range(0, len(raw), 2)]


CURRENT_LIMIT_SOURCES = {
    0: "unknown",
    1: "fixed_cable",
    2: "high_temperature",
    3: "installation_limit",
    4: "dynamic_load_balancing",
    5: "group_load_balancing",
    6: "charging_cable",
    7: "overcurrent_protection",
    8: "hardware_limitation",
    9: "power_factor",
    10: "ocpp_smart_charging",
    11: "phase_imbalance",
    12: "local_scheduled_charging",
    13: "solar_charging",
    14: "current_limiter",
    15: "local_rest_api",
    16: "local_modbus_api",
    17: "external_power_limit",
    18: "household_power_limit",
    19: "reserved",
    20: "internal_power_limiter",
    21: "dynamic_rate_charging",
    22: "cpu_over_temperature",
    23: "randomized_start_delay",
    24: "mcb_trip",
}

CP_STATES = ["A", "B", "C", "D", "E", "F"]

SYSTEM_REGISTERS: dict[str, Register] = {
    reg.key: reg
    for reg in [
        Register("serial_number", 30_050, 12, DataType.STRING),
        Register("product_number", 30_062, 12, DataType.STRING),
        Register("firmware", 30_074, 12, DataType.STRING),
        Register("hardware_version", 30_122, 1, DataType.UINT16),
        Register("phase_count", 30_092, 1, DataType.UINT16),
        Register("independent_relay", 30_093, 1, DataType.UINT16),
        Register("connector_count", 30_094, 1, DataType.UINT16),
        Register("wlan_signal_strength", 30_086, 2, DataType.INT32),
        Register("cell_signal_strength", 30_088, 2, DataType.INT32),
        Register("uptime", 30_090, 2, DataType.UINT32),
        Register("api_version_major", 30_123, 1, DataType.UINT16),
        Register("api_version_minor", 30_124, 1, DataType.UINT16),
    ]
}

CONNECTOR_REGISTERS: dict[str, Register] = {
    reg.key: reg
    for reg in [
        Register("energy_total", 30_000, 4, DataType.INT64, per_connector=True),
        Register("session_energy", 30_004, 4, DataType.INT64, per_connector=True),
        Register("power_l1", 30_008, 2, DataType.INT32, per_connector=True),
        Register("power_l2", 30_010, 2, DataType.INT32, per_connector=True),
        Register("power_l3", 30_012, 2, DataType.INT32, per_connector=True),
        Register("power_total", 30_014, 2, DataType.INT32, per_connector=True),
        Register("voltage_l1", 30_016, 2, DataType.INT32, per_connector=True),
        Register("voltage_l2", 30_018, 2, DataType.INT32, per_connector=True),
        Register("voltage_l3", 30_020, 2, DataType.INT32, per_connector=True),
        Register("current_l1", 30_022, 2, DataType.INT32, per_connector=True),
        Register("current_l2", 30_024, 2, DataType.INT32, per_connector=True),
        Register("current_l3", 30_026, 2, DataType.INT32, per_connector=True),
        Register("cp_state", 30_110, 1, DataType.STRING, per_connector=True),
        Register("lock_state", 30_111, 1, DataType.BOOLEAN, per_connector=True),
        Register("warning_1", 30_100, 1, DataType.UINT16, per_connector=True),
        Register("warning_2", 30_101, 1, DataType.UINT16, per_connector=True),
        Register("warning_3", 30_102, 1, DataType.UINT16, per_connector=True),
        Register("warning_4", 30_103, 1, DataType.UINT16, per_connector=True),
        Register("warning_5", 30_104, 1, DataType.UINT16, per_connector=True),
        Register("error_1", 30_105, 1, DataType.UINT16, per_connector=True),
        Register("error_2", 30_106, 1, DataType.UINT16, per_connector=True),
        Register("error_3", 30_107, 1, DataType.UINT16, per_connector=True),
        Register("error_4", 30_108, 1, DataType.UINT16, per_connector=True),
        Register("error_5", 30_109, 1, DataType.UINT16, per_connector=True),
        Register("current_limit_source", 30_112, 1, DataType.UINT16, per_connector=True),
        Register("current_limit_actual", 30_113, 2, DataType.UINT32, per_connector=True),
        Register("modbus_current_limit", 40_000, 2, DataType.UINT32, per_connector=True, writable=True),
        Register("force_1_phase", 40_002, 1, DataType.BOOLEAN, per_connector=True, writable=True),
    ]
}


def register_address(register: Register, connector: int = 0) -> int:
    if register.per_connector:
        return register.address + connector * CONNECTOR_OFFSET
    return register.address


def is_holding_register(address: int) -> bool:
    return address >= HOLDING_REGISTER_BASE
