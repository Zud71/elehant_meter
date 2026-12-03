"""Diagnostics support for Elehant meters."""

from __future__ import annotations

from datetime import datetime
import logging
from typing import Any

from homeassistant.components.bluetooth import async_last_service_info
from homeassistant.core import HomeAssistant

from . import ElehantConfigEntry
from .const import MANUFACTURER_ID

_LOGGER = logging.getLogger(__name__)


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ElehantConfigEntry
) -> dict[str, Any]:
    """Вернуть отладочный дамп по записи конфигурации.

    Включает последний рекламный пакет (HEX), состояние координатора
    и накопленные данные процессора. Внимание: дамп содержит MAC-адрес
    счетчика — это сделано намеренно для удобства отладки.
    """
    _LOGGER.debug("async_get_config_entry_diagnostics: %s", entry.entry_id)

    coordinator = entry.runtime_data

    data: dict[str, Any] = {
        "config_entry": {
            "entry_id": entry.entry_id,
            "title": entry.title,
            "unique_id": entry.unique_id,
            "state": entry.state.value,
        },
        "coordinator": {
            "address": coordinator.address,
            "scanning_mode": str(coordinator.mode),
            "connectable": coordinator.connectable,
            "available": coordinator.available,
            "last_update_success": coordinator.last_update_success,
            "last_seen": coordinator.last_seen,
        },
    }

    service_info = async_last_service_info(
        hass, coordinator.address, coordinator.connectable
    )
    if service_info is not None:
        raw = service_info.manufacturer_data.get(MANUFACTURER_ID)
        data["last_advertisement"] = {
            "name": service_info.name,
            "address": service_info.address,
            "rssi": service_info.rssi,
            "source": service_info.source,
            "connectable": service_info.connectable,
            "time": service_info.time,
            "manufacturer_data": {
                str(mid): payload.hex(" ").upper()
                for mid, payload in service_info.manufacturer_data.items()
            },
            "elehant_raw_hex": raw.hex(" ").upper() if raw is not None else None,
        }
    else:
        data["last_advertisement"] = None

    processors: dict[str, Any] = {}
    for restore_key, restore_data in coordinator.async_get_restore_data().items():
        restore_data["entity_data"] = {
            key: value.isoformat() if isinstance(value, datetime) else value
            for key, value in restore_data["entity_data"].items()
        }
        processors[restore_key] = restore_data
    data["processors"] = processors

    return data