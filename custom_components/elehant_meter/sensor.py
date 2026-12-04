"""Support for Elehant sensors."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
import logging
from typing import TYPE_CHECKING

from homeassistant.components.bluetooth.passive_update_processor import (
    PassiveBluetoothDataProcessor,
    PassiveBluetoothDataUpdate,
    PassiveBluetoothEntityKey,
    PassiveBluetoothProcessorEntity,
)
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfEnergy,
    UnitOfTemperature,
    UnitOfVolume,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import ElehantConfigEntry
from .const import ElehantData, MeterType, parse_mac

if TYPE_CHECKING:
    from bleak.backends.device import BLEDevice

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class ElehantSensorEntityDescription(SensorEntityDescription):
    """Class to describe an Elehant sensor entity."""

    name: str | None = None


SENSOR_DESCRIPTIONS: dict[str, ElehantSensorEntityDescription] = {
    "temperature": ElehantSensorEntityDescription(
        key="temperature",
        translation_key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    "meter_reading": ElehantSensorEntityDescription(
        key="meter_reading",
        translation_key="meter_reading",
        device_class=None,
        native_unit_of_measurement=UnitOfVolume.CUBIC_METERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    "battery": ElehantSensorEntityDescription(
        key="battery",
        translation_key="battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "rssi": ElehantSensorEntityDescription(
        key="rssi",
        translation_key="rssi",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "timestamp": ElehantSensorEntityDescription(
        key="timestamp",
        translation_key="timestamp",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=True,
        icon="mdi:invoice-clock-outline",
    ),
}


def _device_key_to_bluetooth_entity_desc(
    device: BLEDevice,
    key: str,
    desc: ElehantSensorEntityDescription,
) -> ElehantSensorEntityDescription:
    """Подобрать device_class/единицы под тип счетчика.

    Описание не мутируется: возвращается копия через dataclasses.replace,
    чтобы разные типы счетчиков не влияли друг на друга.
    """
    _LOGGER.debug("_device_key_to_bluetooth_entity_desc")

    if key != "meter_reading":
        return desc

    mac = device.address.lower()
    _LOGGER.debug("MAC: %s", mac)
    _LOGGER.debug("KEY: %s", key)

    macdata = parse_mac(mac)
    _LOGGER.debug("metertype: %s", macdata.mtype)

    if not macdata.sign_valid:
        _LOGGER.warning("Неизвестное устройство, MAC: %s", mac)
        return desc

    if macdata.mtype == MeterType.GAS:
        _LOGGER.debug("Выбран тип: GAS")
        return replace(desc, device_class=SensorDeviceClass.GAS)

    if macdata.mtype == MeterType.WATER:
        _LOGGER.debug("Выбран тип: WATER")
        return replace(desc, device_class=SensorDeviceClass.WATER)

    if macdata.mtype == MeterType.ELECTRIC:
        _LOGGER.debug("Выбран тип: ELECTRIC")
        return replace(
            desc,
            device_class=SensorDeviceClass.ENERGY,
            native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        )

    if macdata.mtype == MeterType.HEAT:
        _LOGGER.debug("Выбран тип: HEAT")
        return replace(
            desc,
            device_class=SensorDeviceClass.ENERGY,
            native_unit_of_measurement=UnitOfEnergy.GIGA_CALORIE,
        )

    return desc


def _device_key_to_bluetooth_entity_key(
    device: BLEDevice,
    key: str,
) -> PassiveBluetoothEntityKey:
    """Convert a device key to an entity key."""
    return PassiveBluetoothEntityKey(key, device.address)


def _sensor_device_info_to_hass(
    adv: ElehantData,
) -> DeviceInfo:
    """Convert a sensor device info to hass device info."""
    hass_device_info = DeviceInfo(
        translation_key=adv.device_translation_key,
        translation_placeholders={
            "model": adv.name_model or "",
            "serial": adv.id_meter or "",
        },
        serial_number=adv.id_meter,
        model=adv.name_model,
        hw_version=adv.firmware,
        manufacturer="Elehant",
    )

    _LOGGER.debug("sensor_device_info_to_hass: %s", hass_device_info)
    return hass_device_info


def sensor_update_to_bluetooth_data_update(
    adv: ElehantData,
) -> PassiveBluetoothDataUpdate:
    """Convert a sensor update to a Bluetooth data update."""
    if adv.device is None or not adv.macdata.sign_valid:
        _LOGGER.debug(
            "sensor_update_to_bluetooth_data_update: пакет не прошёл проверку, обновление пропущено (MAC: %s)",
            adv.device.address if adv.device is not None else None,
        )
        return PassiveBluetoothDataUpdate()

    result = PassiveBluetoothDataUpdate(
        devices={adv.device.address: _sensor_device_info_to_hass(adv)},
        entity_descriptions={
            _device_key_to_bluetooth_entity_key(adv.device, key): (
                _device_key_to_bluetooth_entity_desc(adv.device, key, desc)
            )
            for key, desc in SENSOR_DESCRIPTIONS.items()
        },
        entity_data={
            _device_key_to_bluetooth_entity_key(adv.device, key): getattr(adv, key, None)
            for key in SENSOR_DESCRIPTIONS
        },
        entity_names={
            _device_key_to_bluetooth_entity_key(adv.device, key): desc.name
            for key, desc in SENSOR_DESCRIPTIONS.items()
        },
    )
    _LOGGER.debug("sensor_update_to_bluetooth_data_update: %s", result)

    return result


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ElehantConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Elehant sensors."""
    _LOGGER.debug("async_setup_entry: %s", entry)

    coordinator = entry.runtime_data

    processor = PassiveBluetoothDataProcessor(sensor_update_to_bluetooth_data_update)

    entry.async_on_unload(
        processor.async_add_entities_listener(
            ElehantBluetoothSensorEntity, async_add_entities
        )
    )

    # entity_description_class включает восстановление данных после перезапуска HA
    entry.async_on_unload(
        coordinator.async_register_processor(processor, ElehantSensorEntityDescription)
    )


class ElehantBluetoothSensorEntity(
    PassiveBluetoothProcessorEntity[
        PassiveBluetoothDataProcessor[float | int | datetime | None, ElehantData]
    ],
    SensorEntity,
):
    """Representation of an Elehant sensor."""

    @property
    def available(self) -> bool:
        """Return whether the entity was available in the last update."""
        return (
            super().available
            and self.processor.entity_data.get(self.entity_key) is not None
        )

    @property
    def native_value(self) -> float | int | datetime | None:
        """Return the native value."""
        value = self.processor.entity_data.get(self.entity_key)

        # Конвертация строки в datetime после восстановления из хранилища
        if (
            value is not None
            and self.entity_description.device_class == SensorDeviceClass.TIMESTAMP
            and isinstance(value, str)
        ):
            return dt_util.parse_datetime(value)

        return value

    @property
    def icon(self) -> str | None:
        """Return the icon to use in the frontend, if any."""
        value = self.native_value
        if value is None:
            return super().icon

        key = self.entity_key.key
        if key == "rssi":
            if value < -85:
                level = 1
            elif value < -60:
                level = 2
            else:
                level = 3
            return f"mdi:signal-cellular-{level}"

        if key == "battery":
            if value >= 90:
                level = "high"
            elif value >= 60:
                level = "medium"
            else:
                level = "low"
            return f"mdi:battery-{level}"

        return super().icon