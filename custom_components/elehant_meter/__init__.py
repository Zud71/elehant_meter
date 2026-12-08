"""The Elehant integration (best of elehant_meter + raxers/elehant_water)."""

from __future__ import annotations

import logging
from typing import TypeAlias

from homeassistant.components.bluetooth import (
    BluetoothScanningMode,
    BluetoothServiceInfoBleak,
)
from homeassistant.components.bluetooth.passive_update_processor import (
    PassiveBluetoothProcessorCoordinator,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryError

from .const import DOMAIN

PLATFORMS: list[Platform] = [Platform.SENSOR]
_LOGGER = logging.getLogger(__name__)

ElehantConfigEntry: TypeAlias = ConfigEntry[
    PassiveBluetoothProcessorCoordinator[BluetoothServiceInfoBleak]
]


@callback
def _pass_through(service_info: BluetoothServiceInfoBleak) -> BluetoothServiceInfoBleak:
    """Advertisements are decoded by the platform processor."""
    _LOGGER.debug("Получено объявление: %s rssi=%s", service_info.address, service_info.rssi)
    return service_info


async def async_setup_entry(hass: HomeAssistant, entry: ElehantConfigEntry) -> None:
    """Set up an Elehant meter from a config entry."""
    _LOGGER.debug("async_setup_entry: %s", entry)
    address = entry.unique_id
    if address is None:
        _LOGGER.error("Отсутствует unique_id для entry: %s", entry.entry_id)
        raise ConfigEntryError(translation_domain=DOMAIN, translation_key="missing_unique_id")
    coordinator = PassiveBluetoothProcessorCoordinator(
        hass, _LOGGER, address=address, mode=BluetoothScanningMode.PASSIVE,
        update_method=_pass_through,
    )
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(coordinator.async_start())
    _LOGGER.debug("Координатор запущен: адрес=%s entry_id=%s", address, entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ElehantConfigEntry) -> None:
    """Unload a config entry."""
    _LOGGER.debug("async_unload_entry: %s", entry.entry_id)
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)