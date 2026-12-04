# Elehant meter для Home Assistant

[![GitHub release](https://img.shields.io/github/v/release/Zud71/elehant_meter?style=flat-square)](https://github.com/Zud71/elehant_meter/releases)
[![GitHub stars](https://img.shields.io/github/stars/Zud71/elehant_meter?style=flat-square)](https://github.com/Zud71/elehant_meter/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/Zud71/elehant_meter?style=flat-square)](https://github.com/Zud71/elehant_meter/issues)
[![License](https://img.shields.io/github/license/Zud71/elehant_meter?style=flat-square)](LICENSE)

Компонент интеграции счётчиков ресурсов от **Элехант** с Home Assistant.

📖 Подробнее можно почитать [в блоге](https://orycan.ru/blog/post/elehant_meter).

---

## 📑 Содержание

- [Требования](#-требования)
- [Поддерживаемые устройства](#-поддерживаемые-устройства)
- [Установка](#-установка)
- [Скриншоты](#-скриншоты)
- [История изменений](#-история-изменений)

---

## ✅ Требования

- Наличие **Bluetooth-модуля** на сервере с Home Assistant.
- Модуль протестирован с [esphome esp32-bluetooth-proxy](https://esphome.io/components/bluetooth_proxy.html), но также должен работать с физическим Bluetooth-адаптером.
- Код для работы с известными счётчиками добавлен, но **не проверялся** — у автора нет этих устройств.

---

## 📟 Поддерживаемые устройства

| Модель | Статус |
| --- | :---: |
| СГБД-1.6 | ❔ |
| **СГБД-1.8** | ✅ работает |
| **СГБД-3.2** | ✅ работает |
| **СГБД-4.0** | ✅ работает |
| СГБД-6.0 | ❔ |
| СОНИК-G1.6 | ❔ |
| СОНИК-G2.5 | ❔ |
| **СОНИК-G4** | ✅ работает |
| СОНИК-G6 | ❔ |
| СОНИК-G10 | ❔ |
| СГБД-1.6ТК | ❔ |
| СГБД-1.8ТК | ❔ |
| СГБД-3.2ТК | ❔ |
| СГБД-4.0ТК | ❔ |
| СГБД-6.0ТК | ❔ |
| СОНИК-G16ТК | ❔ |
| СОНИК-G25ТК | ❔ |
| СОНИК-G4ТК | ❔ |
| СОНИК-G6ТК | ❔ |
| СОНИК-G10ТК | ❔ |
| **СВД-15** | ✅ работает |
| СВД-20 | ❔ |
| **СВТ-15** | ✅ работает |
| СВТ-20 | ❔ |
| СЭБ | ❔ |
| СТБ-10 | ❔ |

> ✅ — проверено · ❔ — код добавлен, но не тестировался

---

## 🚀 Установка

### Вручную

1. Скопируйте папку `elehant_meter` в директорию `custom_components` в корне конфигурации Home Assistant.
2. Перезапустите Home Assistant.

### Через Marketplace (HACS) (HA 2026.11+)
[![Открыть в HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Zud71&repository=elehant_meter&category=integration)

1. Откройте **Marketplace → Интеграции**.
2. Нажмите `⋮` (три точки в правом верхнем углу) → **Пользовательские репозитории**.
3. Введите:
   - **Репозиторий:** `Zud71/elehant_meter`
   - **Категория:** `Интеграция`
4. Нажмите **Добавить** и дождитесь появления `elehant_meter` в списке.
5. Откройте `elehant_meter` → **Установить**.

### Через Пприложения

1. Перейдите в **Настройки → Приложения**.
2. Нажмите **Установить приложение**.
3. Откройте `⋮` (три точки в правом верхнем углу) → **Репозитории** → **Добавить**.
4. Введите: `https://github.com/Zud71/elehant_meter` (или `Zud71/elehant_meter`).

---

## 📸 Скриншоты

![Screenshot status](images/img1.png)

---

## 📝 История изменений
### v0.3.0
- Подготовка для публикации в Marketplace (HACS)
- **!Изменен домен, интеграцию надо удалить и поставить заново**

### v0.2.0

- Старый код адаптирован под Home Assistant **2026.12+**.
- Адаптация выполнена с помощью ИИ **Qwen**, внесены значительные изменения.

---

## 💬 Обратная связь

Если вы обнаружили ошибку или хотите предложить улучшение — создайте [Issue](https://github.com/Zud71/elehant_meter/issues).

Если интеграция оказалась полезной — поставьте ⭐ репозиторию!
