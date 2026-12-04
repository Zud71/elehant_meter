"""Tests for the pure Elehant parser (no Home Assistant needed)."""
import importlib.util
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "parser", Path(__file__).parent.parent / "custom_components/elehant_meter/parser.py"
)
p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p)

S = 6599


def mac(prefix, model, mtype, serial):
    return ":".join(f"{b:02X}" for b in bytes([prefix, model, mtype]) + serial.to_bytes(3, "big"))


def v1(mt, mo, se, counter=1234567, battery=85, temp=2150, fw=15, flags=0x80, hires=0):
    d = bytearray(17)
    d[0] = flags; d[2] = hires; d[3] = 1; d[4] = mt; d[5] = mo
    d[6:9] = se.to_bytes(3, "little"); d[9:13] = counter.to_bytes(4, "little")
    d[13] = battery; d[14:16] = temp.to_bytes(2, "little", signed=True); d[16] = fw
    return bytes(d)


def test_gas_no_temperature():
    r = p.parse_advertisement(mac(0xB0, 34, 1, S), v1(1, 34, S))
    assert r.model == "СОНИК-G4" and r.values["volume"] == 123.4567
    assert "temperature" not in r.values and r.values["battery"] == 85


@pytest.mark.parametrize("raw,expected", [(0, 1), (150, 100), (200, 1), (100, 100)])
def test_battery(raw, expected):
    assert p._battery(raw, 171) == expected


def test_water_temperature_firmware():
    a = mac(0xB0, 1, 2, S)
    assert "temperature" in p.parse_advertisement(a, v1(2, 1, S, fw=15)).values
    assert "temperature" not in p.parse_advertisement(a, v1(2, 1, S, fw=14)).values
    assert p.parse_advertisement(a, v1(2, 1, S, temp=-1050)).values["temperature"] == -10.5


def test_c0_and_high_resolution():
    assert p.parse_advertisement(mac(0xC0, 34, 1, S), v1(1, 34, S)) is not None
    r = p.parse_advertisement(mac(0xB0, 34, 1, S), v1(1, 34, S, flags=0x84, hires=5))
    assert r.values["volume"] == pytest.approx((1234567 + 0.5) / 10000)


def test_rejections():
    assert p.parse_advertisement(mac(0xB0, 34, 1, 0), v1(1, 34, 0)) is None
    assert p.parse_advertisement(mac(0xB0, 34, 1, S), v1(1, 34, S, flags=0)) is None
    assert p.parse_advertisement(mac(0xB0, 99, 1, S), v1(1, 99, S)) is None
    assert p.parse_advertisement(mac(0xB0, 34, 1, S + 1), v1(1, 34, S)) is None


def test_history_v8_identified_not_parsed():
    d = bytearray(v1(1, 34, S)); d[3] = 8
    assert p.parse_meter(mac(0xB0, 34, 1, S), bytes(d)) is not None
    assert p.parse_advertisement(mac(0xB0, 34, 1, S), bytes(d)) is None


def test_two_tariff_v5():
    d = bytearray(17)
    d[0] = 0x80; d[1] = 85; d[2] = 21; d[3] = 5; d[4] = 2; d[5] = 4
    d[6:9] = S.to_bytes(3, "little"); d[9] = 0
    d[10:13] = (1234567).to_bytes(3, "big"); d[13:16] = (7654321).to_bytes(3, "big"); d[16] = 15
    r = p.parse_advertisement(mac(0xB0, 4, 2, S), bytes(d))
    assert r.values["volume_tariff_1"] == 1234.567 and r.values["volume_tariff_2"] == 7654.321
    assert r.title == "СВТ-15 0006599"


def test_heat_v1_and_v9():
    r = p.parse_advertisement(mac(0xB0, 1, 4, S), v1(4, 1, S, counter=100000))
    assert r.values["energy"] == 10.0 and r.model == "СТЭ"
    d = bytearray(17)
    d[0] = 0x80; d[3] = 9; d[4] = 4; d[5] = 1; d[6:9] = S.to_bytes(3, "little")
    d[9:13] = (50000).to_bytes(4, "little"); d[13:15] = (7000).to_bytes(2, "little"); d[15:17] = (5000).to_bytes(2, "little")
    r = p.parse_advertisement(mac(0xB0, 1, 4, S), bytes(d))
    assert r.values["coolant_volume"] == 5.0 and r.values["temperature_inlet"] == 70.0


def test_electricity():
    a = mac(0xB0, 1, 3, S)
    d = bytearray(17); d[0] = 0x80; d[3] = 0; d[4] = 3; d[5] = 1; d[6:9] = S.to_bytes(3, "little")
    d[9:13] = (1234500).to_bytes(4, "little"); d[13:17] = (5000).to_bytes(4, "little")
    r = p.parse_advertisement(a, bytes(d))
    assert r.values["energy_import"] == 1234.5 and "battery" not in r.values
    
def test_serial_leading_zeros():
    r = p.parse_advertisement(mac(0xB0, 34, 1, 6599), v1(1, 34, 6599))
    assert r.serial == 6599 and r.serial_str == "0006599"
    assert r.title == "СОНИК-G4 0006599"
    # больше 7 знаков не обрезаются
    big = 12345678
    r2 = p.parse_advertisement(mac(0xB0, 34, 1, big), v1(1, 34, big))
    assert r2.serial_str == "12345678"