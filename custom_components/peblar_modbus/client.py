from __future__ import annotations

import asyncio
from typing import Any

from pymodbus.client import AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException

from .registers import (
    Register,
    decode_registers,
    encode_registers,
    is_holding_register,
    register_address,
)


class PeblarModbusClient:
    def __init__(self, host: str, port: int, unit_id: int, timeout: int = 5) -> None:
        self._client = AsyncModbusTcpClient(host, port=port, timeout=timeout)
        self._unit_id = unit_id
        self._lock = asyncio.Lock()

    async def _call(self, method: Any, address: int, **kwargs: Any) -> Any:
        try:
            return await method(address, device_id=self._unit_id, **kwargs)
        except TypeError:
            return await method(address, slave=self._unit_id, **kwargs)

    async def connect(self) -> bool:
        return await self._client.connect()

    def close(self) -> None:
        self._client.close()

    async def read(self, register: Register, connector: int = 0) -> Any:
        address = register_address(register, connector)
        async with self._lock:
            if is_holding_register(address):
                response = await self._call(
                    self._client.read_holding_registers, address, count=register.size
                )
            else:
                response = await self._call(
                    self._client.read_input_registers, address, count=register.size
                )
        if response is None or response.isError():
            raise ModbusException(f"Error reading register {address}")
        return decode_registers(response.registers, register.data_type)

    async def read_safe(self, register: Register, connector: int = 0) -> Any:
        try:
            return await self.read(register, connector)
        except (ModbusException, ConnectionException, OSError):
            return None

    async def write(self, register: Register, value: Any, connector: int = 0) -> None:
        if not register.writable:
            raise ModbusException(f"Register {register.key} is read-only")
        address = register_address(register, connector)
        encoded = encode_registers(value, register.data_type, register.size)
        async with self._lock:
            if register.size == 1:
                response = await self._call(
                    self._client.write_register, address, value=encoded[0]
                )
            else:
                response = await self._call(
                    self._client.write_registers, address, values=encoded
                )
        if response is None or response.isError():
            raise ModbusException(f"Error writing register {address}")
