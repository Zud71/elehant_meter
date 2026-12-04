"""Diagnostics support for Elehant meters (debug dumps)."""

from __future__ import annotations

from datetime import datetime
import logging
from typing import Any

from homeassistant.components.bluetooth import async_last_service_info
from homeassistant.core import HomeAssistant

from . import ElehantConfigEntry
from .parser import MANUFACTURER_ID, parse_manufacturer_data

_LOGGER = logging.getLogger(__name__)


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ElehantConfigEntry
) -> dict[str, Any]:
    """Return a debug dump for a config entry (contains the meter MAC on purpose)."""
    _LOGGER.debug("async_get_config_entry_diagnostics: %s", entry.entry_id)
    coordinator = entry.runtime_data
    data: dict[str, Any] = {
        "config_entry": {
            "entry_id": entry.entry_id, "title": entry.title,
            "unique_id": entry.unique_id, "state": entry.state.value,
        },
        "coordinator": {
            "address": coordinator.address, "scanning_mode": str(coordinator.mode),
            "connectable": coordinator.connectable, "available": coordinator.available,
            "last_update_success": coordinator.last_update_success,
            "last_seen": coordinator.last_seen,
        },
    }
    service_info = async_last_service_info(hass, coordinator.address, coordinator.connectable)
    if service_info is not None:
        raw = service_info.manufacturer_data.get(MANUFACTURER_ID)
        reading = parse_manufacturer_data(service_info.address, service_info.manufacturer_data)
        data["last_advertisement"] = {
            "name": service_info.name, "address": service_info.address,
            "rssi": service_info.rssi, "source": service_info.source,
            "time": service_info.time,
            "manufacturer_data": {
                str(mid): payload.hex(" ").upper()
                for mid, payload in service_info.manufacturer_data.items()
            },
            "elehant_raw_hex": raw.hex(" ").upper() if raw is not None else None,
            "decoded": dict(reading.values) if reading else None,
            "model": reading.model if reading else None,
            "serial": reading.serial_str if reading else None,
        }
    else:
        data["last_advertisement"] = None
    processors: dict[str, Any] = {}
    for restore_key, restore_data in coordinator.async_get_restore_data().items():
        restore_data["entity_data"] = {
            k: v.isoformat() if isinstance(v, datetime) else v
            for k, v in restore_data["entity_data"].items()
        }
        processors[restore_key] = restore_data
    data["processors"] = processors
    return data