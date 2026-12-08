"""Config flow for the Elehant integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ADDRESS

from .const import DOMAIN
from .parser import MANUFACTURER_ID, identify_meter

_LOGGER = logging.getLogger(__name__)


def _log_discovery(discovery_info: BluetoothServiceInfoBleak) -> None:
    """Полный дамп обнаруженного устройства для отладки."""
    _LOGGER.debug("Обнаружено устройство BT: %s", discovery_info)
    if (md := discovery_info.manufacturer_data.get(MANUFACTURER_ID)) is not None:
        _LOGGER.debug("Данные в HEX: %s", md.hex().upper())


class ElehantConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Elehant meters."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._discovered_title: str | None = None
        self._discovered_devices: dict[str, str] = {}

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        """Handle the bluetooth discovery step."""
        _log_discovery(discovery_info)
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        reading = identify_meter(discovery_info.address, discovery_info.manufacturer_data)
        if reading is None:
            _LOGGER.debug("Обнаружено неподдерживаемое устройство: %s", discovery_info)
            return self.async_abort(reason="not_supported")
        self._discovered_title = reading.title
        _LOGGER.debug("Установка ID: %s, определён счётчик: %s",
                      discovery_info.address, reading.title)
        return await self.async_step_bluetooth_confirm()

    async def async_step_bluetooth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm discovery."""
        if self._discovered_title is None:
            return self.async_abort(reason="not_supported")
        _LOGGER.debug("async_step_bluetooth_confirm: %s", self._discovered_title)
        if user_input is not None:
            return self.async_create_entry(title=self._discovered_title, data={})
        self._set_confirm_only()
        placeholders = {"name": self._discovered_title}
        self.context["title_placeholders"] = placeholders
        return self.async_show_form(
            step_id="bluetooth_confirm", description_placeholders=placeholders
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the user step to pick a discovered meter."""
        if user_input is not None:
            address = user_input[CONF_ADDRESS]
            if address not in self._discovered_devices:
                return self.async_abort(reason="no_devices_found")
            await self.async_set_unique_id(address, raise_on_progress=False)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=self._discovered_devices[address], data={})

        current_addresses = self._async_current_ids(include_ignore=False)
        for discovery_info in async_discovered_service_info(self.hass, False):
            address = discovery_info.address
            if address in current_addresses or address in self._discovered_devices:
                continue
            _log_discovery(discovery_info)
            if reading := identify_meter(address, discovery_info.manufacturer_data):
                self._discovered_devices[address] = reading.title
        _LOGGER.debug("async_step_user: обнаружено поддерживаемых устройств: %s",
                      len(self._discovered_devices))
        if not self._discovered_devices:
            return self.async_abort(reason="no_devices_found")
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_ADDRESS): vol.In(self._discovered_devices)}
            ),
        )