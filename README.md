# Elehant meter для Home Assistant

[![GitHub release](https://img.shields.io/github/v/release/Zud71/elehant_meter?style=flat-square)](https://github.com/Zud71/elehant_meter/releases)
[![GitHub stars](https://img.shields.io/github/stars/Zud71/elehant_meter?style=flat-square)](https://github.com/Zud71/elehant_meter/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/Zud71/elehant_meter?style=flat-square)](https://github.com/Zud71/elehant_meter/issues)
[![License](https://img.shields.io/github/license/Zud71/elehant_meter?style=flat-square)](LICENSE)

**Интеграция счётчиков ресурсов Элехант с Home Assistant.**

📖 Подробнее можно почитать [в блоге](https://orycan.ru/blog/post/elehant_meter).

Компонент позволяет подключить счётчики Элехант к Home Assistant. Поддерживается работа через **ESPHome Bluetooth Proxy**, поэтому наличие физического Bluetooth-адаптера непосредственно на сервере Home Assistant не обязательно.

**Начиная с версии 0.3.1 совместимость со старыми версиями прекращается.** 
- устанавливая эту версию, старую надо удалить из HA
- устройства поменяют идентификаторы, что потребует изменения связанной конфигурации в HA
- переходя на эту версию вы понимаете, что старые данные могут быть потеряны

## 📋 Требования

- Home Assistant.
- Bluetooth-адаптер на сервере Home Assistant **или** плата ESP32 с прошивкой **[esphome esp32-bluetooth-proxy](https://esphome.io/components/bluetooth_proxy.html)**. Для стабильной работы рекомендуется использовать ESP32 на базе ESP-WROOM-32 или аналогичные платы. Платы на ESP32-C3 S3, C6 и т.д. с Bluetooth 5+ работают нестабильно или вовсе не могут не работать.

## 📟 Поддерживаемые устройства

- **СГБД:** 1.6, 1.8 ✅, 3.2 ✅, 4.0 ✅, 6.0
- **СОНИК-G:** 1.6, 2.5, 4 ✅, 6, 10
- **СГБД (ТК):** 1.6ТК, 1.8ТК, 3.2ТК, 4.0ТК, 6.0ТК
- **СОНИК-G (ТК):** 4ТК, 6ТК, 10ТК, 16ТК, 25ТК
- **СВД:** 15 ✅, 20
- **СВТ:** 15 ✅, 20
- **СЭБ**
- **СТБ:** 10

## 🚀 Установка

### Вручную

1. Скопируйте папку `elehant_meter` в директорию `custom_components` в корне вашей конфигурации Home Assistant.
2. Перезагрузите Home Assistant.

### Через Marketplace (HACS) (HA 2026.11+)
[![Открыть в HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Zud71&repository=elehant_meter&category=integration)

1. Откройте **Marketplace → Интеграции**.
2. Нажмите `⋮` (три точки в правом верхнем углу) → **Пользовательские репозитории**.
3. Введите:
   - **Репозиторий:** `Zud71/elehant_meter`
   - **Категория:** `Интеграция`
4. Нажмите **Добавить** и дождитесь появления `elehant_meter` в списке.
5. Откройте `elehant_meter` → **Установить**.

## ⚙️ Настройка

Дополнительные настройки в YAML не требуются.

После установки интеграции:

1. При обнаружении счётчика в Home Assistant появится уведомление о новом устройстве.
2. Добавьте устройство через мастер настройки.
3. Обнаружение может занять несколько минут, так как счётчики передают данные по своему графику.

## ✨ Особенности работы

- Интеграция работает в режиме пассивного приёма данных от счётчиков.
- Двухтарифные счётчики отображаются в Home Assistant как два отдельных устройства.
- Если счётчик периодически становится недоступным, это может быть связано с периодичностью передачи данных. Home Assistant сохраняет последнее полученное значение.

## 🛠️ Устранение неисправностей

- **`no_device_found`** — убедитесь, что ваша модель счётчика поддерживает Bluetooth. Некоторые модели могут не иметь Bluetooth-модуля.
- **Счётчик периодически недоступен** — проверьте расположение Bluetooth-адаптера или ESP32-прокси, а также качество радиосвязи.
- **Нестабильная работа с ESP32-C3** — рекомендуется использовать ESP32 на базе ESP-WROOM-32 или аналогичные платы.

## 📸 Скриншоты

![Screenshot status](images/img1.png)

## 💬 Обратная связь

Если вы обнаружили ошибку или хотите предложить улучшение — создайте [Issue](https://github.com/Zud71/elehant_meter/issues).

Если интеграция оказалась полезной — поставьте ⭐ репозиторию!
---