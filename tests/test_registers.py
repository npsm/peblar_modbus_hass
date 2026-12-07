import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "registers",
    Path(__file__).parent.parent
    / "custom_components"
    / "peblar_modbus"
    / "registers.py",
)
registers = importlib.util.module_from_spec(_spec)
sys.modules["registers"] = registers
_spec.loader.exec_module(registers)

CONNECTOR_REGISTERS = registers.CONNECTOR_REGISTERS
SYSTEM_REGISTERS = registers.SYSTEM_REGISTERS
DataType = registers.DataType
decode_registers = registers.decode_registers
encode_registers = registers.encode_registers
register_address = registers.register_address


def test_decode_int64():
    assert decode_registers([0, 0, 0, 0x3039], DataType.INT64) == 12345
    assert decode_registers([0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF], DataType.INT64) == -1


def test_decode_int32_signed():
    assert decode_registers([0, 100], DataType.INT32) == 100
    assert decode_registers([0xFFFF, 0xFF9C], DataType.INT32) == -100


def test_decode_uint32():
    assert decode_registers([0x0001, 0x7A69], DataType.UINT32) == 0x00017A69
    assert decode_registers([0, 6000], DataType.UINT32) == 6000


def test_decode_uint16_and_bool():
    assert decode_registers([6], DataType.UINT16) == 6
    assert decode_registers([1], DataType.BOOLEAN) is True
    assert decode_registers([0], DataType.BOOLEAN) is False


def test_decode_string():
    raw = "25-12-A2V-B3W".encode("ascii")
    regs = [int.from_bytes(raw[i : i + 2].ljust(2, b"\x00"), "big") for i in range(0, 24, 2)]
    assert decode_registers(regs, DataType.STRING) == "25-12-A2V-B3W"


def test_encode_roundtrip():
    for value, dt, size in [(6000, DataType.UINT32, 2), (-100, DataType.INT32, 2), (1, DataType.BOOLEAN, 1)]:
        assert decode_registers(encode_registers(value, dt, size), dt) == value


def test_connector_offset():
    assert register_address(CONNECTOR_REGISTERS["energy_total"], 0) == 30000
    assert register_address(CONNECTOR_REGISTERS["energy_total"], 1) == 31000
    assert register_address(CONNECTOR_REGISTERS["energy_total"], 2) == 32000
    assert register_address(CONNECTOR_REGISTERS["modbus_current_limit"], 2) == 42000
    assert register_address(SYSTEM_REGISTERS["serial_number"], 0) == 30050


def test_all_registers_have_keys_and_addresses():
    for reg in (*SYSTEM_REGISTERS.values(), *CONNECTOR_REGISTERS.values()):
        assert reg.key and reg.address >= 30000 and reg.size >= 1
