"""Sensor platform for Elehant meters (dynamic entities, localized)."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
import logging

from homeassistant.components.bluetooth import BluetoothServiceInfoBleak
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
    UnitOfApparentPower,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfFrequency,
    UnitOfPower,
    UnitOfReactiveEnergy,
    UnitOfReactivePower,
    UnitOfTemperature,
    UnitOfVolume,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import ElehantConfigEntry, parser as p
from .const import MANUFACTURER

_LOGGER = logging.getLogger(__name__)

SIGNAL_STRENGTH = "signal_strength"
TIMESTAMP = "timestamp"

_TEMPERATURE = SensorEntityDescription(
    key=p.TEMPERATURE,
    device_class=SensorDeviceClass.TEMPERATURE,
    native_unit_of_measurement=UnitOfTemperature.CELSIUS,
    state_class=SensorStateClass.MEASUREMENT,
)
_ENERGY = SensorEntityDescription(
    key=p.ENERGY_IMPORT,
    translation_key=p.ENERGY_IMPORT,
    device_class=SensorDeviceClass.ENERGY,
    native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
    state_class=SensorStateClass.TOTAL_INCREASING,
    suggested_display_precision=3,
)
_REACTIVE_ENERGY = SensorEntityDescription(
    key=p.REACTIVE_ENERGY_IMPORT,
    translation_key=p.REACTIVE_ENERGY_IMPORT,
    device_class=SensorDeviceClass.REACTIVE_ENERGY,
    native_unit_of_measurement=UnitOfReactiveEnergy.KILO_VOLT_AMPERE_REACTIVE_HOUR,
    state_class=SensorStateClass.TOTAL_INCREASING,
    suggested_display_precision=3,
)
_VOLTAGE = SensorEntityDescription(
    key=p.VOLTAGE,
    device_class=SensorDeviceClass.VOLTAGE,
    native_unit_of_measurement=UnitOfElectricPotential.VOLT,
    state_class=SensorStateClass.MEASUREMENT,
    suggested_display_precision=1,
)
_CURRENT = SensorEntityDescription(
    key=p.CURRENT,
    device_class=SensorDeviceClass.CURRENT,
    native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
    state_class=SensorStateClass.MEASUREMENT,
    suggested_display_precision=2,
)


def _descriptions() -> dict[str, SensorEntityDescription]:
    """Build descriptions of all values except meter-type dependent volume."""
    descriptions = [
        SensorEntityDescription(
            key=p.ENERGY,
            device_class=SensorDeviceClass.ENERGY,
            native_unit_of_measurement=UnitOfEnergy.GIGA_JOULE,
            state_class=SensorStateClass.TOTAL_INCREASING,
            suggested_display_precision=3,
        ),
        SensorEntityDescription(
            key=p.COOLANT_VOLUME, translation_key=p.COOLANT_VOLUME,
            device_class=SensorDeviceClass.VOLUME,
            native_unit_of_measurement=UnitOfVolume.CUBIC_METERS,
            state_class=SensorStateClass.TOTAL_INCREASING,
            suggested_display_precision=4,
        ),
        _TEMPERATURE,
        replace(_TEMPERATURE, key=p.TEMPERATURE_INLET, translation_key=p.TEMPERATURE_INLET),
        replace(_TEMPERATURE, key=p.TEMPERATURE_OUTLET, translation_key=p.TEMPERATURE_OUTLET),
        SensorEntityDescription(
            key=p.BATTERY,
            translation_key=p.BATTERY,
            device_class=SensorDeviceClass.BATTERY,
            native_unit_of_measurement=PERCENTAGE,
            state_class=SensorStateClass.MEASUREMENT,
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        SensorEntityDescription(
            key=SIGNAL_STRENGTH, translation_key=SIGNAL_STRENGTH,
            device_class=SensorDeviceClass.SIGNAL_STRENGTH,
            native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
            state_class=SensorStateClass.MEASUREMENT,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
        ),
        SensorEntityDescription(
            key=TIMESTAMP, translation_key=TIMESTAMP,
            device_class=SensorDeviceClass.TIMESTAMP,
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        _VOLTAGE,
        _CURRENT,
        replace(_CURRENT, key=p.NEUTRAL_CURRENT, translation_key=p.NEUTRAL_CURRENT),
        replace(_CURRENT, key=p.DIFFERENTIAL_CURRENT, translation_key=p.DIFFERENTIAL_CURRENT),
        SensorEntityDescription(
            key=p.APPARENT_POWER,
            device_class=SensorDeviceClass.APPARENT_POWER,
            native_unit_of_measurement=UnitOfApparentPower.VOLT_AMPERE,
            state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
        ),
        SensorEntityDescription(
            key=p.ACTIVE_POWER,
            device_class=SensorDeviceClass.POWER,
            native_unit_of_measurement=UnitOfPower.WATT,
            state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
        ),
        SensorEntityDescription(
            key=p.REACTIVE_POWER,
            device_class=SensorDeviceClass.REACTIVE_POWER,
            native_unit_of_measurement=UnitOfReactivePower.VOLT_AMPERE_REACTIVE,
            state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=0,
        ),
        SensorEntityDescription(
            key=p.FREQUENCY,
            device_class=SensorDeviceClass.FREQUENCY,
            native_unit_of_measurement=UnitOfFrequency.HERTZ,
            state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=2,
        ),
        SensorEntityDescription(
            key=p.POWER_FACTOR,
            device_class=SensorDeviceClass.POWER_FACTOR,
            state_class=SensorStateClass.MEASUREMENT, suggested_display_precision=2,
        ),
    ]
    for base, key in (
        (_ENERGY, p.ENERGY_IMPORT), (_ENERGY, p.ENERGY_EXPORT),
        (_REACTIVE_ENERGY, p.REACTIVE_ENERGY_IMPORT),
        (_REACTIVE_ENERGY, p.REACTIVE_ENERGY_EXPORT),
    ):
        descriptions.append(replace(base, key=key, translation_key=key))
        descriptions.extend(
            replace(base, key=p.tariff_key(key, tariff), translation_key=f"{key}_tariff",
                    translation_placeholders={"tariff": str(tariff)})
            for tariff in range(1, 5)
        )
    for phase in ("a", "b", "c"):
        descriptions.append(replace(_VOLTAGE, key=p.phase_key(p.VOLTAGE, phase),
                                    translation_key="voltage_phase",
                                    translation_placeholders={"phase": phase.upper()}))
        descriptions.append(replace(_CURRENT, key=p.phase_key(p.CURRENT, phase),
                                    translation_key="current_phase",
                                    translation_placeholders={"phase": phase.upper()}))
    descriptions.extend(
        replace(_VOLTAGE, key=p.phase_key(p.VOLTAGE, phases), translation_key="voltage_line",
                translation_placeholders={"phases": phases.upper()})
        for phases in ("ab", "bc", "ca")
    )
    return {d.key: d for d in descriptions}


DESCRIPTIONS = _descriptions()
_VOLUME_DEVICE_CLASSES = {
    p.MeterType.GAS: SensorDeviceClass.GAS,
    p.MeterType.WATER: SensorDeviceClass.WATER,
}


def _description(meter_type: p.MeterType, key: str) -> SensorEntityDescription:
    """Return the description of a decoded value."""
    if description := DESCRIPTIONS.get(key):
        _LOGGER.debug("KEY: %s -> device_class=%s", key, description.device_class)
        return description
    _LOGGER.debug("MAC-тип: %s, KEY: %s", meter_type.name, key)
    _LOGGER.debug("Выбран тип: %s", meter_type.name)
    description = SensorEntityDescription(
        key=key, translation_key="volume",
        device_class=_VOLUME_DEVICE_CLASSES[meter_type],
        native_unit_of_measurement=UnitOfVolume.CUBIC_METERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=4,
    )
    if key != p.VOLUME:
        tariff = key.rsplit("_", 1)[1]
        description = replace(description, translation_key="volume_tariff",
                              translation_placeholders={"tariff": tariff})
    return description


_DEVICE_KEYS = {
    p.MeterType.GAS: "gas_meter",
    p.MeterType.WATER: "water_meter",
    p.MeterType.ELECTRICITY: "electricity_meter",
    p.MeterType.HEAT: "heat_meter",
}


def _device_info(reading: p.ElehantReading) -> DeviceInfo:
    """Build localized device info."""
    info = reading.model_info
    placeholders = {"model": reading.model, "serial": reading.serial_str}
    if info.tariff and reading.packet_version != 5:
        key = "water_meter_tariff"
        placeholders["tariff"] = str(info.tariff)
    else:
        key = _DEVICE_KEYS[reading.meter_type]
    device_info = DeviceInfo(
        translation_key=key, translation_placeholders=placeholders,
        manufacturer=MANUFACTURER, model=reading.model,
        serial_number=reading.serial_str, sw_version=reading.firmware,
    )
    _LOGGER.debug("device_info: %s", device_info)
    return device_info


def service_info_to_bluetooth_data_update(
    service_info: BluetoothServiceInfoBleak,
) -> PassiveBluetoothDataUpdate[float | datetime]:
    """Decode an advertisement into entity updates."""
    reading = p.parse_manufacturer_data(service_info.address, service_info.manufacturer_data)
    if reading is None:
        _LOGGER.debug("sensor_update_to_bluetooth_data_update: пакет не прошёл проверку, "
                      "обновление пропущено (MAC: %s)", service_info.address)
        return PassiveBluetoothDataUpdate()
    values = {**reading.values, SIGNAL_STRENGTH: service_info.rssi, TIMESTAMP: dt_util.utcnow()}
    _LOGGER.debug("Сигнал: %s", service_info.rssi)
    _LOGGER.debug("Отметка времени: %s", values[TIMESTAMP])
    _LOGGER.debug("Обновление сущностей %s: %s", reading.title, values)
    result = PassiveBluetoothDataUpdate(
        devices={None: _device_info(reading)},
        entity_descriptions={
            PassiveBluetoothEntityKey(key, None): _description(reading.meter_type, key)
            for key in values
        },
        entity_names={},
        entity_data={PassiveBluetoothEntityKey(key, None): v for key, v in values.items()},
    )
    _LOGGER.debug("sensor_update_to_bluetooth_data_update: %s", result)
    return result

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ElehantConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Elehant sensors."""
    _LOGGER.debug("async_setup_entry (sensor): %s", entry.entry_id)
    coordinator = entry.runtime_data
    processor = PassiveBluetoothDataProcessor(service_info_to_bluetooth_data_update)
    entry.async_on_unload(
        processor.async_add_entities_listener(ElehantSensorEntity, async_add_entities)
    )
    entry.async_on_unload(
        coordinator.async_register_processor(processor, SensorEntityDescription)
    )


class ElehantSensorEntity(
    PassiveBluetoothProcessorEntity[
        PassiveBluetoothDataProcessor[float | datetime, BluetoothServiceInfoBleak]
    ],
    SensorEntity,
):
    """Representation of an Elehant meter sensor."""

    @property
    def native_value(self) -> float | datetime | None:
        """Return the native value."""
        value = self.processor.entity_data.get(self.entity_key)
        if (
            value is not None
            and self.entity_description.device_class == SensorDeviceClass.TIMESTAMP
            and isinstance(value, str)
        ):
            return dt_util.parse_datetime(value)
        return value