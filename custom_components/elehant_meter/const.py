"""Constants and advertisement parsing for the Elehant integration."""

from __future__ import annotations

from dataclasses import InitVar, dataclass, field
from datetime import datetime
from enum import IntEnum
import logging
from typing import TYPE_CHECKING

from homeassistant.util import dt as dt_util

if TYPE_CHECKING:
    from bleak.backends.device import BLEDevice
    from bleak.backends.scanner import AdvertisementData

DOMAIN = "elehant_meter"
_LOGGER = logging.getLogger(__name__)

# Manufacturer id (0xFFFF)
MANUFACTURER_ID = 65535

# Минимальная длина полезной нагрузки производителя для пакета версии 1
MIN_RAW_DATA_LENGTH = 17
SUPPORTED_PACKET_VERSION = 1


class MeterType(IntEnum):
    """Тип прибора учета."""

    GAS = 1
    WATER = 2
    ELECTRIC = 3
    HEAT = 4


# Известные модели по типам счетчиков (кодируются в MAC-адресе).
# Модели 3-1 (СЭБ) и 4-1 (СТБ-10) взяты из ПО производителя и присутствуют
# в METER; на реальных устройствах не проверялись.
MeterModel: dict[int, list[int]] = {
    MeterType.GAS: [
        1, 2, 3, 4, 5, 16, 17, 18, 19, 20,
        32, 33, 34, 35, 36, 48, 49, 50, 51, 52,
        64, 65, 66, 67, 68, 80, 81, 82, 83, 84,
    ],
    MeterType.WATER: [1, 2, 3, 4, 5, 6],
    MeterType.ELECTRIC: [1],
    MeterType.HEAT: [1],
}

METER: dict[str, str] = {
    "1-1": "СГБ-1.8",
    "1-2": "СГБ-3.2",
    "1-3": "СГБ-4.0",
    "1-4": "СГБ-6.0",
    "1-5": "СГБ-1.6",
    "1-16": "СГБД-1.8",
    "1-17": "СГБД-3.2",
    "1-18": "СГБД-4.0",
    "1-19": "СГБД-6.0",
    "1-20": "СГБД-1.6",
    "1-32": "СОНИК-G1,6",
    "1-33": "СОНИК-G2,5",
    "1-34": "СОНИК-G4",
    "1-35": "СОНИК-G6",
    "1-36": "СОНИК-G10",
    "1-48": "СГБД-1.8ТК",
    "1-49": "СГБД-3.2ТК",
    "1-50": "СГБД-4.0ТК",
    "1-51": "СГБД-6.0ТК",
    "1-52": "СГБД-1.6ТК",
    "1-64": "СОНИК-G1,6ТК",
    "1-65": "СОНИК-G2,5ТК",
    "1-66": "СОНИК-G4ТК",
    "1-67": "СОНИК-G6ТК",
    "1-68": "СОНИК-G10ТК",
    "1-80": "СГБ-1.8ТК",
    "1-81": "СГБ-3.2ТК",
    "1-82": "СГБ-4.0ТК",
    "1-83": "СГБ-6.0ТК",
    "1-84": "СГБ-1.6ТК",
    "2-1": "СВД-15",
    "2-2": "СВД-20",
    "2-3": "СВТ-15",
    "2-4": "СВТ-15",
    "2-5": "СВТ-20",
    "2-6": "СВТ-20",
    "3-1": "СЭБ",
    "4-1": "СТБ-10",
}


@dataclass(slots=True)
class MacData:
    """Тип и модель счетчика, декодированные из MAC-адреса."""

    mtype: int | None = None
    model: int | None = None
    sign_valid: bool = False


def parse_mac(in_mac: str | None) -> MacData:
    """Разбор MAC вида B0:<model>:<type>:... (порядок октетов как в протоколе).

    Допускает верхний/нижний регистр, разделители ':' и '-', а также
    запись без разделителей.
    """
    result = MacData()
    if not in_mac:
        _LOGGER.debug("parse_mac: MAC не передан")
        return result

    mac = str(in_mac).strip().lower().replace("-", ":")
    hexpart = mac.replace(":", "")
    _LOGGER.debug("parse_mac: %s", mac)

    if len(hexpart) < 6:
        _LOGGER.debug("parse_mac - MAC слишком короткий: %s", mac)
        return result

    prefix = hexpart[:2]
    if prefix == "b0":
        try:
            result.model = int(hexpart[2:4], 16)
            result.mtype = int(hexpart[4:6], 16)
        except ValueError:
            _LOGGER.debug("parse_mac - не удалось разобрать тип/модель из MAC: %s", mac)
            return result

        try:
            mtype = MeterType(result.mtype)
        except ValueError:
            _LOGGER.debug(
                "parse_mac - неизвестный тип счетчика: %s, MAC: %s", result.mtype, mac
            )
        else:
            if result.model in MeterModel.get(mtype, []):
                result.sign_valid = True
            else:
                _LOGGER.debug(
                    "parse_mac - неизвестные тип/модель в MAC: тип=%s, модель=%s, MAC: %s",
                    result.mtype,
                    result.model,
                    mac,
                )
    elif prefix == "b1":
        _LOGGER.debug(
            "parse_mac Устройство Елехант (B1). Данные не расшифрованны, игнорирование, результат: %s",
            prefix,
        )
    else:
        _LOGGER.debug(
            "parse_mac Устройство не Елехант только (B0 или В1) , результат: %s", prefix
        )

    _LOGGER.debug("parse_mac signValid: %s", result.sign_valid)
    return result


@dataclass
class ElehantData:
    """Разобранный рекламный пакет счетчика Элехант."""

    device: BLEDevice | None = None
    # InitVar передается в __post_init__ и не хранится как поле датакласса
    ad_data: InitVar[AdvertisementData | None] = None

    name: str | None = None
    meter_reading: float | None = None
    temperature: float | None = None
    rssi: int | None = None
    battery: int | None = None
    timestamp: datetime | None = None

    id_meter: str | None = None
    mtype: int | None = None
    model: int | None = None
    name_model: str | None = None
    device_translation_key: str | None = None
    firmware: str | None = None
    packet_version: int | None = None

    macdata: MacData = field(default_factory=MacData)

    def __post_init__(self, ad_data: AdvertisementData | None) -> None:
        """Разобрать рекламный пакет устройства."""
        _LOGGER.debug("ElehantData init")

        if self.device is None or ad_data is None:
            _LOGGER.debug("ElehantData init - не пройдена, device или ad_data пустые")
            return

        mac = self.device.address.lower()
        self.macdata = parse_mac(mac)
        if not self.macdata.sign_valid:
            return

        # Данные считаются недостоверными, пока пакет не разобран полностью
        self.macdata.sign_valid = False

        raw_bytes = (ad_data.manufacturer_data or {}).get(MANUFACTURER_ID)
        if raw_bytes is None or len(raw_bytes) < MIN_RAW_DATA_LENGTH:
            _LOGGER.debug("raw_bytes недостаточно данных или отсутствуют, MAC: %s", mac)
            return

        _LOGGER.debug(
            "Данные производителя (HEX): %s, MAC: %s", raw_bytes.hex(" ").upper(), mac
        )

        self.packet_version = raw_bytes[3]
        _LOGGER.debug("Версия пакета: %s", self.packet_version)

        if self.packet_version != SUPPORTED_PACKET_VERSION:
            _LOGGER.debug(
                "ElehantData init - не пройдена проверка по производителю или версии пакета MAC %s",
                mac,
            )
            return

        v_mtype = raw_bytes[4]
        v_model = raw_bytes[5]
        if v_mtype != self.macdata.mtype or v_model != self.macdata.model:
            _LOGGER.debug(
                "ElehantData init - тип/модель из пакета (%s/%s) не совпали с MAC (%s/%s), MAC: %s",
                v_mtype,
                v_model,
                self.macdata.mtype,
                self.macdata.model,
                mac,
            )
            return

        key_name = f"{v_mtype}-{v_model}"
        v_name_model = METER.get(key_name)
        if v_name_model is None:
            _LOGGER.debug("Неизвестная модель счетчика: %s, MAC: %s", key_name, mac)
            return

        v_num = int.from_bytes(raw_bytes[6:9], byteorder="little")
        v_count = int.from_bytes(raw_bytes[9:13], byteorder="little")
        v_battery = min(raw_bytes[13], 100)
        # Температура — знаковое int16 (делится на 100): уличные газовые
        # счетчики зимой передают отрицательные значения
        v_temp = int.from_bytes(raw_bytes[14:16], byteorder="little", signed=True)
        v_fw = raw_bytes[16]

        # Ключ перевода имени устройства (локализация в translations/*.json).
        # Само имя больше не конструируется из русских слов в коде.
        if v_mtype == MeterType.GAS:
            device_translation_key = "gas_meter"
        elif v_mtype == MeterType.WATER:
            if v_model in (4, 6):
                device_translation_key = "water_meter_hot"
            elif v_model in (3, 5):
                device_translation_key = "water_meter_cold"
            else:
                device_translation_key = "water_meter"
        elif v_mtype == MeterType.ELECTRIC:
            device_translation_key = "electric_meter"
        elif v_mtype == MeterType.HEAT:
            device_translation_key = "heat_meter"
        else:
            device_translation_key = "meter"

        self.id_meter = f"{v_num:07d}"
        self.device_translation_key = device_translation_key
        # Нейтральный идентификатор (модель: серийный номер) — для заголовка
        # записи конфигурации и логов; не содержит локализуемых слов.
        self.name = f"{v_name_model}: {self.id_meter}"
        self.name_model = v_name_model
        self.meter_reading = v_count / 10000
        self.temperature = v_temp / 100
        self.battery = v_battery
        self.mtype = v_mtype
        self.model = v_model
        self.firmware = str(v_fw / 10)
        self.rssi = ad_data.rssi
        self.timestamp = dt_util.utcnow()

        self.macdata.sign_valid = True

        _LOGGER.debug("Имя устройства: %s", self.name)
        _LOGGER.debug("MAC: %s", mac)
        _LOGGER.debug("ID: %s", self.id_meter)
        _LOGGER.debug("Модель: %s", self.name_model)
        _LOGGER.debug("Показания: %s", self.meter_reading)
        _LOGGER.debug("Температура: %s", self.temperature)
        _LOGGER.debug("Батарея: %s", self.battery)
        _LOGGER.debug("Сигнал: %s", self.rssi)
        _LOGGER.debug("Отметка времени: %s", self.timestamp)
        _LOGGER.debug("Тип мас: %s", self.mtype)
        _LOGGER.debug("Модель мас: %s", self.model)
        _LOGGER.debug("Версия прошивки: %s", self.firmware)