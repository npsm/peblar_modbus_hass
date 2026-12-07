from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant

from .client import PeblarModbusClient
from .const import (
    CONF_UNIT_ID,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DEFAULT_UNIT_ID,
    DOMAIN,
)
from .registers import SYSTEM_REGISTERS


async def _validate(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, str]:
    client = PeblarModbusClient(
        data[CONF_HOST], data[CONF_PORT], data[CONF_UNIT_ID], DEFAULT_TIMEOUT
    )
    try:
        if not await client.connect():
            raise ConnectionError("connect failed")
        major = await client.read_safe(SYSTEM_REGISTERS["api_version_major"])
        minor = await client.read_safe(SYSTEM_REGISTERS["api_version_minor"])
        if major != 1:
            raise ValueError(f"Unsupported Modbus API version {major}.{minor}")
        serial = await client.read_safe(SYSTEM_REGISTERS["serial_number"])
        product = await client.read_safe(SYSTEM_REGISTERS["product_number"])
        firmware = await client.read_safe(SYSTEM_REGISTERS["firmware"])
    finally:
        await hass.async_add_executor_job(client.close)
    if not serial:
        raise ConnectionError("no serial number")
    return {
        "serial_number": serial,
        "product_number": product or "",
        "firmware": firmware or "",
    }


class PeblarModbusConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                info = await _validate(self.hass, user_input)
            except ConnectionError:
                errors["base"] = "cannot_connect"
            except ValueError:
                errors["base"] = "invalid_modbus_api"
            except Exception:
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(info["serial_number"])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Peblar {info['serial_number']}", data=user_input
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST): str,
                    vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
                    vol.Required(CONF_UNIT_ID, default=DEFAULT_UNIT_ID): int,
                    vol.Required(
                        CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
                    ): vol.All(vol.Coerce(int), vol.Range(min=5, max=3600)),
                }
            ),
            errors=errors,
        )
