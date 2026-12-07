from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .client import PeblarModbusClient
from .const import DEFAULT_TIMEOUT, DOMAIN
from .coordinator import PeblarCoordinator
from .registers import SYSTEM_REGISTERS

PLATFORMS = ["binary_sensor", "number", "sensor", "switch"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    client = PeblarModbusClient(
        entry.data["host"],
        entry.data["port"],
        entry.data["unit_id"],
        DEFAULT_TIMEOUT,
    )
    if not await client.connect():
        await hass.async_add_executor_job(client.close)
        raise ConfigEntryNotReady(f"Cannot connect to {entry.data['host']}")

    connector_count = await client.read_safe(SYSTEM_REGISTERS["connector_count"])
    if connector_count not in (1, 2):
        connector_count = 1

    coordinator = PeblarCoordinator(
        hass, client, entry.data["scan_interval"], connector_count
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "client": client,
        "coordinator": coordinator,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        data = hass.data[DOMAIN].pop(entry.entry_id)
        await hass.async_add_executor_job(data["client"].close)
    return unload_ok
