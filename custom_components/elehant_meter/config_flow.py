"""Config flow for Elehant integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.const import CONF_ADDRESS
from homeassistant.data_entry_flow import AbortFlow

from .const import DOMAIN, MANUFACTURER_ID, ElehantData

_LOGGER = logging.getLogger(__name__)


class ElehantConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Elehant."""

    VERSION = 1

    def __init__(self) -> None:
        """Set up a new config flow for Elehant."""
        self._discovery_info: BluetoothServiceInfoBleak | None = None
        self._discovered_device: ElehantData | None = None
        self._discovered_devices: dict[str, tuple[str, ElehantData]] = {}

    @staticmethod
    def _raise_for_advertisement_errors(adv: ElehantData) -> None:
        """Прервать flow, если пакет не от поддерживаемого счетчика."""
        if not adv.macdata.sign_valid:
            raise AbortFlow("not_supported")

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        """Handle the Bluetooth discovery step."""
        _LOGGER.debug("Обнаружено устройство BT: %s", discovery_info)
        manufacturer_data = discovery_info.manufacturer_data.get(MANUFACTURER_ID)
        if manufacturer_data is not None:
            _LOGGER.debug("Данные в HEX: %s", manufacturer_data.hex().upper())

        adv = ElehantData(discovery_info.device, discovery_info.advertisement)

        if not adv.macdata.sign_valid:
            _LOGGER.debug("Обнаружено неподдерживаемое устройство: %s", discovery_info)
            return self.async_abort(reason="not_supported")

        _LOGGER.debug("Установка ID: %s", discovery_info.address)
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()

        _LOGGER.debug("Пройдена установка ID")

        self._discovery_info = discovery_info
        self._discovered_device = adv
        return await self.async_step_bluetooth_confirm()

    async def async_step_bluetooth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm discovery."""
        if self._discovered_device is None:
            return self.async_abort(reason="not_supported")

        adv = self._discovered_device
        _LOGGER.debug("async_step_bluetooth_confirm: %s", adv)

        if not adv.macdata.sign_valid:
            _LOGGER.debug("Confirm discovery - не пройден: %s", adv)
            return self.async_abort(reason="not_supported")

        title = adv.name
        if not title:
            _LOGGER.debug("Confirm discovery - пустой заголовок: %s", adv)
            return self.async_abort(reason="not_supported")

        if user_input is not None:
            return self.async_create_entry(title=title, data={})

        self._set_confirm_only()
        placeholders = {"name": title}
        self.context["title_placeholders"] = placeholders
        return self.async_show_form(
            step_id="bluetooth_confirm", description_placeholders=placeholders
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the user step to pick discovered device."""
        if user_input is not None:
            address = user_input[CONF_ADDRESS]
            if address not in self._discovered_devices:
                return self.async_abort(reason="no_devices_found")

            adv = self._discovered_devices[address][1]
            self._raise_for_advertisement_errors(adv)

            await self.async_set_unique_id(address, raise_on_progress=False)
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=self._discovered_devices[address][0], data={}
            )

        current_addresses = self._async_current_ids()
        for discovery_info in async_discovered_service_info(self.hass, False):
            address = discovery_info.address
            if address in current_addresses or address in self._discovered_devices:
                continue

            adv = ElehantData(discovery_info.device, discovery_info.advertisement)
            if adv.macdata.sign_valid:
                self._discovered_devices[address] = (adv.name or address, adv)

        _LOGGER.debug(
            "async_step_user: обнаружено поддерживаемых устройств: %s",
            len(self._discovered_devices),
        )

        if not self._discovered_devices:
            return self.async_abort(reason="no_devices_found")

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ADDRESS): vol.In(
                        {
                            addr: dev[0]
                            for (addr, dev) in self._discovered_devices.items()
                        }
                    )
                }
            ),
        )