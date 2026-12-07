# Peblar Modbus for Home Assistant

A HACS-compatible custom integration for Peblar Home and Peblar Business EV chargers, using the charger's local **Modbus TCP API** ([documentation](https://developer.peblar.com/modbus-api)).

The integration uses the `peblar_modbus` domain and can coexist with Home Assistant's built-in `peblar` integration (which uses the local REST API). All communication stays on your local network.

## Features

All data points of the Peblar Modbus API (API 1.x) are exposed:

**System level**
- Serial number, product number, firmware and hardware version
- Phase count, connector count, independent relay capability
- Wi-Fi and cellular signal strength, uptime
- Modbus API version

**Per connector** (a dual-connector Business charger gets entities for both connectors)
- Lifetime energy (kWh-compatible, `total_increasing`, suitable for the Energy Dashboard) and session energy
- Total and per-phase (L1/L2/L3) power, voltage and current
- Actual current limit and current limit source (enum)
- CP state (A–F, enum) and socket lock state
- 5 active warning and 5 active error codes, plus "warnings active" / "errors active" binary sensors

**Controls** (require Modbus access mode **ReadWrite** on the charger)
- Charge current limit (number, 6–32 A, written in mA to register 40000)
- Charging enabled switch (pauses by writing 0 mA and restores the previous limit)
- Force 1-phase charging switch (only when the charger has independent relays and more than one phase)

## Requirements

- Peblar firmware with Modbus API 1.x
- Modbus TCP API enabled in the charger's web interface (advanced settings)
- TCP port 502 reachable from Home Assistant
- Modbus unit ID 1 (default)

## Installation

### HACS
1. Add this repository as a **Custom repository** (category: Integration) in HACS.
2. Install **Peblar Modbus** and restart Home Assistant.
3. Go to **Settings > Devices & services > Add integration** and search for **Peblar Modbus**.

### Manual
Copy `custom_components/peblar_modbus` into the `custom_components` directory of your Home Assistant configuration and restart Home Assistant.

## Configuration

Enter the charger's hostname or IP address. Defaults: port `502`, Modbus unit ID `1`, polling interval `30` seconds.

> Peblar advises against pausing charging more than three times in ten minutes to protect the charger's relays.

## Notes

- On a 1-phase charger the L2/L3 entities are not created; on a 2-phase charger L3 is omitted.
- Register addresses, encodings and the connector offset (+1000 per connector) follow Peblar's official Modbus API reference client.

## License

MIT
