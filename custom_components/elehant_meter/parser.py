"""Decoder for Elehant meter BLE advertisements.

Pure, Home Assistant-independent parser (stdlib only), adapted from
raxers/elehant_water (GPL v3) with debug logging preserved/extended.

Address: <prefix>:<model>:<type>:<serial, 3 bytes big endian>. Prefixes B0/C0
carry readings, B1 encrypted (ignored). Manufacturer data (0xFFFF) is 17 bytes:
byte0 flags (0x80 valid, 0x04 high res), byte3 version, byte4 type, byte5 model,
bytes6-8 serial. Versions: 1 gas/water/heat, 5 two-tariff water, 8 history
(ignored), 9 coolant, electricity (type 3) rotates 0-49.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from enum import IntEnum
import logging

_LOGGER = logging.getLogger(__name__)

MANUFACTURER_ID = 0xFFFF
_VALID_FLAG = 0x80
_HIGH_RESOLUTION_FLAG = 0x04
_ADDRESS_PREFIXES = (0xB0, 0xC0)
_PAYLOAD_LENGTH = 17

VOLUME = "volume"
ENERGY = "energy"
COOLANT_VOLUME = "coolant_volume"
TEMPERATURE = "temperature"
TEMPERATURE_INLET = "temperature_inlet"
TEMPERATURE_OUTLET = "temperature_outlet"
BATTERY = "battery"
ENERGY_IMPORT = "energy_import"
ENERGY_EXPORT = "energy_export"
REACTIVE_ENERGY_IMPORT = "reactive_energy_import"
REACTIVE_ENERGY_EXPORT = "reactive_energy_export"
VOLTAGE = "voltage"
CURRENT = "current"
NEUTRAL_CURRENT = "neutral_current"
DIFFERENTIAL_CURRENT = "differential_current"
APPARENT_POWER = "apparent_power"
ACTIVE_POWER = "active_power"
REACTIVE_POWER = "reactive_power"
FREQUENCY = "frequency"
POWER_FACTOR = "power_factor"

# Русские подписи для отладочного вывода (значения传感器的)
_LOG_LABELS: dict[str, str] = {
    VOLUME: "Показания",
    ENERGY: "Показания",
    COOLANT_VOLUME: "Объём теплоносителя",
    TEMPERATURE: "Температура",
    TEMPERATURE_INLET: "Температура на входе",
    TEMPERATURE_OUTLET: "Температура на выходе",
    BATTERY: "Батарея",
    ENERGY_IMPORT: "Энергия A+",
    ENERGY_EXPORT: "Энергия A−",
    REACTIVE_ENERGY_IMPORT: "Реактивная энергия R+",
    REACTIVE_ENERGY_EXPORT: "Реактивная энергия R−",
    VOLTAGE: "Напряжение",
    CURRENT: "Ток",
    NEUTRAL_CURRENT: "Ток нейтрали",
    DIFFERENTIAL_CURRENT: "Дифференциальный ток",
    APPARENT_POWER: "Полная мощность",
    ACTIVE_POWER: "Активная мощность",
    REACTIVE_POWER: "Реактивная мощность",
    FREQUENCY: "Частота",
    POWER_FACTOR: "Коэффициент мощности",
}


def tariff_key(key: str, tariff: int) -> str:
    """Return the key of a per-tariff value."""
    return f"{key}_tariff_{tariff}"


def phase_key(key: str, phase: str) -> str:
    """Return the key of a per-phase value (a or line ab)."""
    return f"{key}_{phase}"


class MeterType(IntEnum):
    """Kind of the metered resource."""

    GAS = 1
    WATER = 2
    ELECTRICITY = 3
    HEAT = 4


@dataclass(frozen=True, slots=True)
class ModelInfo:
    """Properties of a meter model, as described by the official app."""

    name: str
    temperature: bool = False
    temperature_firmware_exceptions: frozenset[int] = frozenset()
    tariff: int | None = None
    paired_model: int | None = None

    def has_temperature(self, firmware: int) -> bool:
        """Return whether the temperature is valid for the firmware."""
        return self.temperature != (firmware in self.temperature_firmware_exceptions)


HAS_BATTERY: dict[MeterType, bool] = {
    MeterType.GAS: True, MeterType.WATER: True,
    MeterType.ELECTRICITY: False, MeterType.HEAT: True,
}


def _tariff_pair(name: str, first: int, second: int) -> dict[int, ModelInfo]:
    return {
        first: ModelInfo(name, temperature=True, tariff=1, paired_model=second),
        second: ModelInfo(name, temperature=True, tariff=2, paired_model=first),
    }


MODELS: dict[MeterType, dict[int, ModelInfo]] = {
    MeterType.GAS: {
        m: ModelInfo(n) for m, n in {
            1: "СГБ-1.8", 2: "СГБ-3.2", 3: "СГБ-4.0", 4: "СГБ-6.0", 5: "СГБ-1.6",
            16: "СГБД-1.8", 17: "СГБД-3.2", 18: "СГБД-4.0", 19: "СГБД-6.0", 20: "СГБД-1.6",
            32: "СОНИК-G1.6", 33: "СОНИК-G2.5", 34: "СОНИК-G4", 35: "СОНИК-G6", 36: "СОНИК-G10",
            48: "СГБД-1.8ТК", 49: "СГБД-3.2ТК", 50: "СГБД-4.0ТК", 51: "СГБД-6.0ТК", 52: "СГБД-1.6ТК",
            64: "СОНИК-G1.6ТК", 65: "СОНИК-G2.5ТК", 66: "СОНИК-G4ТК", 67: "СОНИК-G6ТК", 68: "СОНИК-G10ТК",
            80: "СГБ-1.8ТК", 81: "СГБ-3.2ТК", 82: "СГБ-4.0ТК", 83: "СГБ-6.0ТК", 84: "СГБ-1.6ТК",
        }.items()
    },
    MeterType.WATER: {
        1: ModelInfo("СВД-15", temperature=True,
                     temperature_firmware_exceptions=frozenset({14, 16, 17, 18})),
        2: ModelInfo("СВД-20", temperature=True,
                     temperature_firmware_exceptions=frozenset({14, 16, 17, 18, 19})),
        **_tariff_pair("СВТ-15", 4, 3),
        **_tariff_pair("СВТ-20", 6, 5),
        7: ModelInfo("СВДУ-15"), 8: ModelInfo("СВДУ-20"),
        **_tariff_pair("СВТУ-15", 10, 9),
        **_tariff_pair("СВТУ-20", 12, 11),
        13: ModelInfo("SWTU-15"), 14: ModelInfo("SWTU-20"),
        **_tariff_pair("TWM-15", 16, 15),
        **_tariff_pair("TWM-20", 18, 17),
    },
    MeterType.ELECTRICITY: {
        1: ModelInfo("МИР С-01"), 4: ModelInfo("МИР С-04"),
        5: ModelInfo("МИР С-05"), 7: ModelInfo("МИР С-07"),
    },
    MeterType.HEAT: {1: ModelInfo("СТЭ", temperature=True)},
}


@dataclass(frozen=True, slots=True)
class ElehantReading:
    """Values decoded from a single advertisement."""

    meter_type: MeterType
    model_id: int
    serial: int
    packet_version: int
    firmware: str | None
    values: Mapping[str, float] = field(default_factory=dict)

    @property
    def model_info(self) -> ModelInfo:
        return MODELS[self.meter_type][self.model_id]

    @property
    def model(self) -> str:
        return self.model_info.name

    @property
    def serial_str(self) -> str:
        """Серийник как на счётчике: с ведущими нулями до 7 знаков.

        Значения больше 7 знаков не обрезаются (3 байта дают до 8 цифр).
        """
        return f"{self.serial:07d}"

    @property
    def title(self) -> str:
        title = f"{self.model} {self.serial_str}"
        if (tariff := self.model_info.tariff) and self.packet_version != 5:
            title = f"{title}, тариф {tariff}"
        return title


def _u16(data: bytes, offset: int) -> int:
    return int.from_bytes(data[offset:offset + 2], "little")


def _u32(data: bytes, offset: int) -> int:
    return int.from_bytes(data[offset:offset + 4], "little")


def _normalize_mac(address: str | None) -> bytes | None:
    """Normalize a MAC to 6 bytes.

    Принимает любой регистр, разделители ':' и '-', а также запись без
    разделителей; пробелы по краям обрезаются. None/мусор -> None.
    """
    if not address:
        return None
    hexpart = str(address).strip().lower().replace("-", ":").replace(":", "")
    if len(hexpart) != 12:
        return None
    try:
        return bytes.fromhex(hexpart)
    except ValueError:
        return None


def _battery(raw: int, max_valid: int) -> int:
    """Convert the battery byte the way the official app does."""
    if raw < 1 or raw > max_valid:
        _LOGGER.debug("Батарея: сырое %s вне 1..%s -> 1%%", raw, max_valid)
        return 1
    result = min(raw, 100)
    _LOGGER.debug("Батарея: сырое %s -> %s%%", raw, result)
    return result


def parse_address(address: str | None) -> tuple[MeterType, int, int] | None:
    """Return meter type, model id and serial encoded in a MAC address."""
    _LOGGER.debug("parse_mac: %s", address)
    mac = _normalize_mac(address)
    if mac is None:
        _LOGGER.debug("parse_mac - MAC слишком короткий или не MAC: %s", address)
        return None

    if mac[0] == 0xB1:
        _LOGGER.debug(
            "parse_mac Устройство Елехант (B1). Данные не расшифрованны, "
            "игнорирование, результат: B1"
        )
        _LOGGER.debug("parse_mac signValid: False")
        return None
    if mac[0] not in _ADDRESS_PREFIXES:
        _LOGGER.debug(
            "parse_mac Устройство не Елехант только (B0 или В1) , результат: %02X", mac[0]
        )
        _LOGGER.debug("parse_mac signValid: False")
        return None

    try:
        meter_type = MeterType(mac[2])
    except ValueError:
        _LOGGER.debug("parse_mac - неизвестный тип счетчика: %s, MAC: %s", mac[2], address)
        _LOGGER.debug("parse_mac signValid: False")
        return None

    model_id = mac[1]
    if model_id not in MODELS[meter_type]:
        _LOGGER.debug(
            "parse_mac - неизвестные тип/модель в MAC: тип=%s, модель=%s, MAC: %s",
            meter_type.name, model_id, address,
        )
        _LOGGER.debug("parse_mac signValid: False")
        return None

    _LOGGER.debug("Тип мас: %s", meter_type.name)
    _LOGGER.debug("Модель мас: %s", model_id)
    _LOGGER.debug("parse_mac signValid: True")
    return meter_type, model_id, int.from_bytes(mac[3:6], "big")


def parse_meter(address: str, data: bytes) -> ElehantReading | None:
    """Identify a supported meter from any of its packets, without values."""
    if len(data) < _PAYLOAD_LENGTH:
        _LOGGER.debug("parse_meter: короче %s байт (%s): %s", _PAYLOAD_LENGTH, len(data), address)
        return None
    if not data[0] & _VALID_FLAG:
        _LOGGER.debug("parse_meter: флаг 0x80 не установлен (flags=%02X): %s", data[0], address)
        return None
    try:
        meter_type = MeterType(data[4])
    except ValueError:
        _LOGGER.debug("parse_meter: неизвестный тип %s: %s", data[4], address)
        return None
    model_id = data[5]
    serial = int.from_bytes(data[6:9], "little")
    if serial == 0:
        _LOGGER.debug("parse_meter: нулевой серийник: %s", address)
        return None
    if model_id not in MODELS[meter_type]:
        _LOGGER.debug("parse_meter: неизвестная модель %s-%s: %s", meter_type, model_id, address)
        return None

    # Кросс-проверка с MAC. Если адрес не MAC (например, UUID на macOS) — пропускаем.
    mac = _normalize_mac(address)
    if mac is not None and (
        mac[0] not in _ADDRESS_PREFIXES
        or mac[1] != model_id
        or mac[2] != data[4]
        or int.from_bytes(mac[3:6], "big") != serial
    ):
        _LOGGER.debug("parse_meter: пакет не совпадает с MAC: %s", address)
        return None

    _LOGGER.debug("MAC: %s", address)
    _LOGGER.debug("ID: %s", f"{serial:07d}")
    _LOGGER.debug("Модель: %s", MODELS[meter_type][model_id].name)
    _LOGGER.debug("parse_meter: %s модель=%s серийник=%s версия=%s",
                  meter_type.name, model_id, serial, data[3])
    return ElehantReading(meter_type, model_id, serial, data[3], None)


def parse_advertisement(address: str, data: bytes) -> ElehantReading | None:
    """Decode Elehant manufacturer data, return None for unsupported packets."""
    if (meter := parse_meter(address, data)) is None:
        return None
    _LOGGER.debug("Данные производителя (HEX): %s, MAC: %s",
                  data[:_PAYLOAD_LENGTH].hex(" ").upper(), address)
    meter_type, info, version = meter.meter_type, meter.model_info, meter.packet_version
    _LOGGER.debug("Версия пакета: %s, тип: %s", version, meter_type.name)
    firmware = None
    if meter_type is MeterType.ELECTRICITY:
        values = _parse_electricity(version, data)
    elif version == 1:
        firmware = data[16]
        values = _parse_v1(meter_type, info, data)
    elif version == 5 and meter_type is MeterType.WATER:
        firmware = data[16]
        values = _parse_v5(meter_type, info, data)
    elif version == 9:
        values = _parse_v9(data)
    else:
        _LOGGER.debug("версия %s не разбирается (история/неизвестная): %s", version, address)
        return None
    if values is None:
        _LOGGER.debug("нет значений для версии %s: %s", version, address)
        return None

    firmware_str = f"{firmware / 10:.1f}" if firmware else None
    result = replace(meter, firmware=firmware_str, values=values)
    _LOGGER.debug("Имя устройства: %s", result.title)
    _LOGGER.debug("Версия прошивки: %s", firmware_str)
    for key, value in values.items():
        _LOGGER.debug("%s: %s", _LOG_LABELS.get(key, key), value)
    _LOGGER.debug("Показания/значения: %s, MAC: %s", values, address)
    return result


def parse_manufacturer_data(
    address: str, manufacturer_data: Mapping[int, bytes]
) -> ElehantReading | None:
    """Decode the Elehant entry of an advertisement's manufacturer data."""
    if (data := manufacturer_data.get(MANUFACTURER_ID)) is None:
        return None
    return parse_advertisement(address, data)


def identify_meter(
    address: str, manufacturer_data: Mapping[int, bytes]
) -> ElehantReading | None:
    """Identify the meter sending an advertisement's manufacturer data."""
    if (data := manufacturer_data.get(MANUFACTURER_ID)) is None:
        return None
    return parse_meter(address, data)


def _parse_v1(meter_type: MeterType, info: ModelInfo, data: bytes) -> dict[str, float]:
    counter = _u32(data, 9)
    if data[0] & _HIGH_RESOLUTION_FLAG:
        counter += (data[2] & 0x0F) / 10
        _LOGGER.debug("Флаг 0x04: повышенная точность, +%.1f", (data[2] & 0x0F) / 10)
    values = {ENERGY if meter_type is MeterType.HEAT else VOLUME: counter / 10000}
    if HAS_BATTERY[meter_type]:
        values[BATTERY] = _battery(data[13], 171)
    if info.has_temperature(data[16]):
        values[TEMPERATURE] = int.from_bytes(data[14:16], "little", signed=True) / 100
        _LOGGER.debug("Температура доступна (прошивка %s)", data[16])
    else:
        _LOGGER.debug("Температура недоступна для %s прошивки %s — пропуск", info.name, data[16])
    return values


def _parse_v5(meter_type: MeterType, info: ModelInfo, data: bytes) -> dict[str, float]:
    own = (data[9] >> 4) << 24 | int.from_bytes(data[10:13], "big")
    paired = (data[9] & 0x0F) << 24 | int.from_bytes(data[13:16], "big")
    own_tariff = info.tariff or 1
    paired_tariff = 2 if own_tariff == 1 else 1
    values = {tariff_key(VOLUME, own_tariff): own / 1000,
              tariff_key(VOLUME, paired_tariff): paired / 1000}
    if HAS_BATTERY[meter_type]:
        values[BATTERY] = _battery(data[1], 127)
    if info.has_temperature(data[16]):
        values[TEMPERATURE] = data[2]
    _LOGGER.debug("Двухтарифный v5: тариф %s=%s, тариф %s=%s",
                  own_tariff, own / 1000, paired_tariff, paired / 1000)
    return values


def _parse_v9(data: bytes) -> dict[str, float]:
    values = {COOLANT_VOLUME: _u32(data, 9) / 10000,
              TEMPERATURE_INLET: _u16(data, 13) / 100,
              TEMPERATURE_OUTLET: _u16(data, 15) / 100}
    _LOGGER.debug("Теплоноситель v9: %s", values)
    return values


def _parse_electricity(version: int, data: bytes) -> dict[str, float] | None:
    """Decode one of the rotating electricity meter packets."""
    first, second = _u32(data, 9), _u32(data, 13)
    match version:
        case 0:
            return {ENERGY_IMPORT: first / 1000, ENERGY_EXPORT: second / 1000}
        case 1 | 2 | 3 | 4:
            return {tariff_key(ENERGY_IMPORT, version): first / 1000,
                    tariff_key(ENERGY_EXPORT, version): second / 1000}
        case 16:
            return {REACTIVE_ENERGY_IMPORT: first / 1000, REACTIVE_ENERGY_EXPORT: second / 1000}
        case 17 | 18 | 19 | 20:
            return {tariff_key(REACTIVE_ENERGY_IMPORT, version - 16): first / 1000,
                    tariff_key(REACTIVE_ENERGY_EXPORT, version - 16): second / 1000}
        case 32:
            return {VOLTAGE: _u16(data, 9) / 10, CURRENT: _u16(data, 11) / 100,
                    NEUTRAL_CURRENT: _u16(data, 13) / 100, DIFFERENTIAL_CURRENT: _u16(data, 15) / 100}
        case 33:
            return {phase_key(VOLTAGE, ph): _u16(data, off) / 10
                    for ph, off in (("a", 9), ("b", 11), ("c", 13))}
        case 34:
            return {phase_key(VOLTAGE, ph): _u16(data, off) / 10
                    for ph, off in (("ab", 9), ("bc", 11), ("ca", 13))}
        case 35:
            return {**{phase_key(CURRENT, ph): _u16(data, off) / 100
                       for ph, off in (("a", 9), ("b", 11), ("c", 13))},
                    NEUTRAL_CURRENT: _u16(data, 15) / 100}
        case 48:
            return {APPARENT_POWER: first / 100, FREQUENCY: _u16(data, 13) / 100,
                    POWER_FACTOR: data[15] / 100}
        case 49:
            return {ACTIVE_POWER: first / 100, REACTIVE_POWER: second / 100}
    _LOGGER.debug("Электричество: версия %s не распознана", version)
    return None