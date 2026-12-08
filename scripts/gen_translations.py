#!/usr/bin/env python3
"""Generate strings.json and translations/*.json for the Elehant integration."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMP = ROOT / "custom_components" / "elehant_meter"

DEVICE_KEYS = ("gas_meter", "water_meter", "water_meter_tariff",
               "electricity_meter", "heat_meter")

LANGS: dict[str, dict] = {
    "en": {
        "title": "Elehant meters",
        "user_title": "Select meter", "user_data": "Select meter:",
        "confirm_title": "Confirm",
        "confirm_desc": "Confirm adding the device to the configuration.",
        "abort": {
            "not_supported": "Device is not supported.",
            "already_in_progress": "Configuration flow is already in progress.",
            "already_configured": "Device is already configured.",
            "no_devices_found": "No devices found for configuration.",
        },
        "exc": "The config entry has no Bluetooth address (unique_id). Remove the entry and add the meter again.",
        "tariff": "(tariff {tariff})",
        "device": {
            "gas_meter": "Gas meter {model}: {serial}",
            "water_meter": "Water meter {model}: {serial}",
            "water_meter_tariff": "Water meter {model}: {serial}, tariff {tariff}",
            "electricity_meter": "Electricity meter {model}: {serial}",
            "heat_meter": "Heat meter {model}: {serial}",
        },
        "e": {
            "volume": "Reading", "timestamp": "Updated", "signal_strength": "Signal",
            "battery": "Battery", "coolant_volume": "Coolant volume",
            "temperature_inlet": "Inlet temperature", "temperature_outlet": "Outlet temperature",
            "neutral_current": "Neutral current", "differential_current": "Differential current",
            "voltage_phase": "Voltage phase {phase}", "current_phase": "Current phase {phase}",
            "voltage_line": "Line voltage {phases}",
            "energy_import": "Energy import", "energy_export": "Energy export",
            "reactive_energy_import": "Reactive energy import",
            "reactive_energy_export": "Reactive energy export",
        },
    },
    "ru": {
        "title": "Счётчики Элехант",
        "user_title": "Выбор счётчика", "user_data": "Выберите счётчик:",
        "confirm_title": "Подтверждение",
        "confirm_desc": "Подтвердите добавление устройства в конфигурацию.",
        "abort": {
            "not_supported": "Устройство не поддерживается.",
            "already_in_progress": "Мастер настройки уже выполняется.",
            "already_configured": "Устройство уже настроено.",
            "no_devices_found": "Устройств для настройки не найдено.",
        },
        "exc": "У записи конфигурации нет Bluetooth-адреса (unique_id). Удалите запись и добавьте счётчик заново.",
        "tariff": "(тариф {tariff})",
        "device": {
            "gas_meter": "Счётчик газа {model}: {serial}",
            "water_meter": "Счётчик воды {model}: {serial}",
            "water_meter_tariff": "Счётчик воды {model}: {serial}, тариф {tariff}",
            "electricity_meter": "Счётчик электроэнергии {model}: {serial}",
            "heat_meter": "Счётчик тепла {model}: {serial}",
        },
        "e": {
            "volume": "Показания", "timestamp": "Обновлено", "signal_strength": "Сигнал",
            "battery": "Батарея", "coolant_volume": "Объём теплоносителя",
            "temperature_inlet": "Температура на входе", "temperature_outlet": "Температура на выходе",
            "neutral_current": "Ток нейтрали", "differential_current": "Дифференциальный ток",
            "voltage_phase": "Напряжение фазы {phase}", "current_phase": "Ток фазы {phase}",
            "voltage_line": "Линейное напряжение {phases}",
            "energy_import": "Энергия A+", "energy_export": "Энергия A−",
            "reactive_energy_import": "Реактивная энергия R+",
            "reactive_energy_export": "Реактивная энергия R−",
        },
    },
    "hy": {
        "title": "Էլեհանտ հաշվիչներ",
        "user_title": "Ընտրեք հաշվիչը", "user_data": "Ընտրեք հաշվիչը՝",
        "confirm_title": "Հաստատում",
        "confirm_desc": "Հաստատեք սարքի ավելացումը կարգավորման մեջ։",
        "abort": {
            "not_supported": "Սարքը չի աջակցվում։",
            "already_in_progress": "Կարգավորման գործընթացն արդեն ընթացքի մեջ է։",
            "already_configured": "Սարքն արդեն կարգավորված է։",
            "no_devices_found": "Կարգավորման համար սարքեր չեն գտնվել։",
        },
        "exc": "Կարգավորման գրառումը չունի Bluetooth հասցե (unique_id)։ Հեռացրեք գրառումը և նորից ավելացրեք հաշվիչը։",
        "tariff": "(սակագին {tariff})",
        "device": {
            "gas_meter": "Գազի հաշվիչ {model}: {serial}",
            "water_meter": "Ջրի հաշվիչ {model}: {serial}",
            "water_meter_tariff": "Ջրի հաշվիչ {model}: {serial}, սակագին {tariff}",
            "electricity_meter": "Էլեկտրաէներգիայի հաշվիչ {model}: {serial}",
            "heat_meter": "Ջերմաէներգիայի հաշվիչ {model}: {serial}",
        },
        "e": {
            "volume": "Ցուցմունք", "timestamp": "Թարմացվել է", "signal_strength": "Ազդանշան",
            "battery": "Մարտկոց", "coolant_volume": "Ջերմակրի ծավալ",
            "temperature_inlet": "Մուտքի ջերմաստիճան", "temperature_outlet": "Ելքի ջերմաստիճան",
            "neutral_current": "Չեզոք հոսանք", "differential_current": "Դիֆերենցիալ հոսանք",
            "voltage_phase": "Փուլ {phase} լարում", "current_phase": "Փուլ {phase} հոսանք",
            "voltage_line": "Գծային լարում {phases}",
            "energy_import": "Էներգիա A+", "energy_export": "Էներգիա A−",
            "reactive_energy_import": "Ռեակտիվ էներգիա R+",
            "reactive_energy_export": "Ռեակտիվ էներգիա R−",
        },
    },
    "be": {
        "title": "Лічыльнікі Элехант",
        "user_title": "Выбар лічыльніка", "user_data": "Выберыце лічыльнік:",
        "confirm_title": "Пацверджанне",
        "confirm_desc": "Пацвердзіце даданне прылады ў канфігурацыю.",
        "abort": {
            "not_supported": "Прылада не падтрымліваецца.",
            "already_in_progress": "Майстар налады ўжо выконваецца.",
            "already_configured": "Прылада ўжо наладжана.",
            "no_devices_found": "Прылад для налады не знойдзена.",
        },
        "exc": "У запісу канфігурацыі няма Bluetooth-адраса (unique_id). Выдаліце запіс і дадайце лічыльнік нанова.",
        "tariff": "(тарыф {tariff})",
        "device": {
            "gas_meter": "Лічыльнік газу {model}: {serial}",
            "water_meter": "Лічыльнік вады {model}: {serial}",
            "water_meter_tariff": "Лічыльнік вады {model}: {serial}, тарыф {tariff}",
            "electricity_meter": "Лічыльнік электраэнергіі {model}: {serial}",
            "heat_meter": "Лічыльнік цеплаэнергіі {model}: {serial}",
        },
        "e": {
            "volume": "Паказанні", "timestamp": "Абноўлена", "signal_strength": "Сігнал",
            "battery": "Батарэя", "coolant_volume": "Аб'ём цепланосьбіта",
            "temperature_inlet": "Тэмпература на ўваходзе", "temperature_outlet": "Тэмпература на выхадзе",
            "neutral_current": "Ток нейтралі", "differential_current": "Дыферэнцыяльны ток",
            "voltage_phase": "Напружанне фазы {phase}", "current_phase": "Ток фазы {phase}",
            "voltage_line": "Лінейнае напружанне {phases}",
            "energy_import": "Энергія A+", "energy_export": "Энергія A−",
            "reactive_energy_import": "Рэактыўная энергія R+",
            "reactive_energy_export": "Рэактыўная энергія R−",
        },
    },
    "kk": {
        "title": "Elehant есептегіштері",
        "user_title": "Есептегішті таңдау", "user_data": "Есептегішті таңдаңыз:",
        "confirm_title": "Растау",
        "confirm_desc": "Құрылғыны конфигурацияға қосуды растаңыз.",
        "abort": {
            "not_supported": "Құрылғыға қолдау көрсетілмейді.",
            "already_in_progress": "Конфигурация шебері әлдеқашан орындалуда.",
            "already_configured": "Құрылғы әлдеқашан конфигурацияланған.",
            "no_devices_found": "Конфигурациялау үшін құрылғылар табылмады.",
        },
        "exc": "Конфигурация жазбасында Bluetooth мекенжайы (unique_id) жоқ. Жазбаны жойып, есептегішті қайта қосыңыз.",
        "tariff": "(тариф {tariff})",
        "device": {
            "gas_meter": "Газ есептегіші {model}: {serial}",
            "water_meter": "Су есептегіші {model}: {serial}",
            "water_meter_tariff": "Су есептегіші {model}: {serial}, тариф {tariff}",
            "electricity_meter": "Электр энергиясы есептегіші {model}: {serial}",
            "heat_meter": "Жылу энергиясы есептегіші {model}: {serial}",
        },
        "e": {
            "volume": "Көрсеткіш", "timestamp": "Жаңартылды", "signal_strength": "Сигнал",
            "battery": "Батарея", "coolant_volume": "Жылу тасымалдағыш көлемі",
            "temperature_inlet": "Кіріс температурасы", "temperature_outlet": "Шығыс температурасы",
            "neutral_current": "Нейтрал тогы", "differential_current": "Дифференциал ток",
            "voltage_phase": "{phase} фазасының кернеуі", "current_phase": "{phase} фазасының тогы",
            "voltage_line": "Желілік кернеу {phases}",
            "energy_import": "Энергия A+", "energy_export": "Энергия A−",
            "reactive_energy_import": "Реактивті энергия R+",
            "reactive_energy_export": "Реактивті энергия R−",
        },
    },
    "ky": {
        "title": "Elehant эсептегичтери",
        "user_title": "Эсептегичти тандоо", "user_data": "Эсептегичти тандаңыз:",
        "confirm_title": "Ырастоо",
        "confirm_desc": "Түзмөктү конфигурацияга кошууну ырастаңыз.",
        "abort": {
            "not_supported": "Түзмөк колдоого алынбайт.",
            "already_in_progress": "Конфигурация устаты мурунтан эле аткарылууда.",
            "already_configured": "Түзмөк мурунтан эле конфигурацияланган.",
            "no_devices_found": "Конфигурациялоо үчүн түзмөктөр табылган жок.",
        },
        "exc": "Конфигурация жазуусунда Bluetooth дареги (unique_id) жок. Жазууну жоюп, эсептегичти кайра кошуңуз.",
        "tariff": "(тариф {tariff})",
        "device": {
            "gas_meter": "Газ эсептегичи {model}: {serial}",
            "water_meter": "Суу эсептегичи {model}: {serial}",
            "water_meter_tariff": "Суу эсептегичи {model}: {serial}, тариф {tariff}",
            "electricity_meter": "Электр энергиясы эсептегичи {model}: {serial}",
            "heat_meter": "Жылуулук энергиясы эсептегичи {model}: {serial}",
        },
        "e": {
            "volume": "Көрсөткүч", "timestamp": "Жаңыланды", "signal_strength": "Сигнал",
            "battery": "Батарея", "coolant_volume": "Жылу ташуучунун көлөмү",
            "temperature_inlet": "Кире бериштеги температура",
            "temperature_outlet": "Чыга бериштеги температура",
            "neutral_current": "Нейтрал тогу", "differential_current": "Дифференциалдык ток",
            "voltage_phase": "{phase} фазасынын чыңалуусу", "current_phase": "{phase} фазасынын тогу",
            "voltage_line": "Линиялык чыңалуу {phases}",
            "energy_import": "Энергия A+", "energy_export": "Энергия A−",
            "reactive_energy_import": "Реактивдүү энергия R+",
            "reactive_energy_export": "Реактивдүү энергия R−",
        },
    },
    "uz": {
        "title": "Elehant hisoblagichlari",
        "user_title": "Hisoblagichni tanlang", "user_data": "Hisoblagichni tanlang:",
        "confirm_title": "Tasdiqlash",
        "confirm_desc": "Qurilmani konfiguratsiyaga qo'shishni tasdiqlang.",
        "abort": {
            "not_supported": "Qurilma qo'llab-quvvatlanmaydi.",
            "already_in_progress": "Sozlash ustasi allaqachon bajarilmoqda.",
            "already_configured": "Qurilma allaqachon sozlangan.",
            "no_devices_found": "Sozlash uchun qurilmalar topilmadi.",
        },
        "exc": "Konfiguratsiya yozuvida Bluetooth manzili (unique_id) yo'q. Yozuvni o'chirib, hisoblagichni qayta qo'shing.",
        "tariff": "(tarif {tariff})",
        "device": {
            "gas_meter": "Gaz hisoblagichi {model}: {serial}",
            "water_meter": "Suv hisoblagichi {model}: {serial}",
            "water_meter_tariff": "Suv hisoblagichi {model}: {serial}, tarif {tariff}",
            "electricity_meter": "Elektr energiyasi hisoblagichi {model}: {serial}",
            "heat_meter": "Issiqlik energiyasi hisoblagichi {model}: {serial}",
        },
        "e": {
            "volume": "Ko'rsatkich", "timestamp": "Yangilangan", "signal_strength": "Signal",
            "battery": "Batareya", "coolant_volume": "Issiqlik tashuvchi hajmi",
            "temperature_inlet": "Kirish harorati", "temperature_outlet": "Chiqish harorati",
            "neutral_current": "Neytral toki", "differential_current": "Differensial tok",
            "voltage_phase": "{phase} faza kuchlanishi", "current_phase": "{phase} faza toki",
            "voltage_line": "Chiziqli kuchlanish {phases}",
            "energy_import": "Energiya A+", "energy_export": "Energiya A−",
            "reactive_energy_import": "Reaktiv energiya R+",
            "reactive_energy_export": "Reaktiv energiya R−",
        },
    },
    "tg": {
        "title": "Ҳисобкунакҳои Elehant",
        "user_title": "Ҳисобкунакро интихоб кунед", "user_data": "Ҳисобкунакро интихоб кунед:",
        "confirm_title": "Тасдиқ",
        "confirm_desc": "Илова кардани дастгоҳ ба танзимотро тасдиқ кунед.",
        "abort": {
            "not_supported": "Дастгоҳ дастгирӣ намешавад.",
            "already_in_progress": "Устоди танзим аллакай иҷро шуда истодааст.",
            "already_configured": "Дастгоҳ аллакай танзим шудааст.",
            "no_devices_found": "Барои танзим дастгоҳҳо ёфт нашуданд.",
        },
        "exc": "Дар сабти танзимот суроғаи Bluetooth (unique_id) нест. Сабтро нест карда, ҳисобкунакро аз нав илова кунед.",
        "tariff": "(тариф {tariff})",
        "device": {
            "gas_meter": "Ҳисобкунаки газ {model}: {serial}",
            "water_meter": "Ҳисобкунаки об {model}: {serial}",
            "water_meter_tariff": "Ҳисобкунаки об {model}: {serial}, тариф {tariff}",
            "electricity_meter": "Ҳисобкунаки нерӯи барқ {model}: {serial}",
            "heat_meter": "Ҳисобкунаки нерӯи гармо {model}: {serial}",
        },
        "e": {
            "volume": "Нишондиҳанда", "timestamp": "Навсозӣ шуд", "signal_strength": "Сигнал",
            "battery": "Батарея", "coolant_volume": "Ҳаҷми гармоинтиқолдиҳанда",
            "temperature_inlet": "Ҳарорати даромад", "temperature_outlet": "Ҳарорати баромад",
            "neutral_current": "Ҷараёни нейтрал", "differential_current": "Ҷараёни дифференсиалӣ",
            "voltage_phase": "Шиддати фазаи {phase}", "current_phase": "Ҷараёни фазаи {phase}",
            "voltage_line": "Шиддати хаттӣ {phases}",
            "energy_import": "Энергия A+", "energy_export": "Энергия A−",
            "reactive_energy_import": "Энергияи реактивӣ R+",
            "reactive_energy_export": "Энергияи реактивӣ R−",
        },
    },
}


def build(lang: dict) -> dict:
    """Assemble a full translation document."""
    suffix = " " + lang["tariff"]
    entities = dict(lang["e"])
    for base in ("volume", "energy_import", "energy_export",
                 "reactive_energy_import", "reactive_energy_export"):
        entities[f"{base}_tariff"] = lang["e"][base] + suffix
    return {
        "title": lang["title"],
        "config": {
            "step": {
                "user": {"title": lang["user_title"], "data": {"address": lang["user_data"]}},
                "bluetooth_confirm": {"title": lang["confirm_title"],
                                      "description": lang["confirm_desc"]},
            },
            "abort": lang["abort"],
        },
        "device": {k: {"name": lang["device"][k]} for k in DEVICE_KEYS},
        "entity": {"sensor": {k: {"name": v} for k, v in entities.items()}},
        "exceptions": {"missing_unique_id": {"message": lang["exc"]}},
    }


def main() -> None:
    """Write strings.json (English base) and every translation file."""
    (COMP / "translations").mkdir(parents=True, exist_ok=True)
    docs = {code: build(lang) for code, lang in LANGS.items()}
    for path, doc in [(COMP / "strings.json", docs["en"])] + [
        (COMP / "translations" / f"{code}.json", doc) for code, doc in docs.items()
    ]:
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("written:", path.relative_to(ROOT))
    keys = {c: set(d["entity"]["sensor"]) for c, d in docs.items()}
    assert all(k == keys["en"] for k in keys.values()), "key sets diverged"
    print("entity keys per language:", len(keys["en"]))


if __name__ == "__main__":
    main()