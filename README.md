<div align="center">

<img src="assets/carbon.png" width="110" alt="Carbon Launcher Icon" />

# CARBON LAUNCHER

**Soft Cinematic Dark Glass лаунчер для GTA V Legacy**  
**95 модов с уникальными обложками** · **8 сборок в 1 клик** · Настройка `settings.xml` · Безопасный режим `Моды | Online`

[![Release v1.2.0](https://img.shields.io/badge/Release-v1.2.0-e5eaf2?style=for-the-badge&logo=github&logoColor=10141c)](https://github.com/Zehmonk/carbon-launcher/releases/tag/v1.2.0)
[![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-151922?style=for-the-badge)](https://github.com/Zehmonk/carbon-launcher/releases/latest)
[![Mods](https://img.shields.io/badge/Mods-95%20With%20Covers-1e2432?style=for-the-badge)](#каталог-95-модов)

---

<img src="assets/preview.png" width="920" alt="Carbon Launcher v1.2.0 — Soft Cinematic UI with 95 Mod Covers" />

</div>

---

## Скачать

Перейдите в раздел **[Releases → v1.2.0](https://github.com/Zehmonk/carbon-launcher/releases/tag/v1.2.0)**:

| Файл | Описание |
| :--- | :--- |
| **`CarbonLauncher-Setup.exe`** | Установщик для Windows (ярлык на Рабочем столе, меню «Пуск», деинсталлятор) |
| **`CarbonLauncher.exe`** | Портативная standalone-версия — работает сразу без установки |

> Python и Node.js **не требуются**.

---

## Каталог: 95 модов в 1 клик

### 26 проверенных GitHub-релизов
- **Ядро и меню:** `Ultimate ASI Loader`, `ScriptHookVDotNet 3 (nightly)`, `Menyoo 2.0 SP`, `Essential Mod Menu`, `LemonUI`, `NativeUI`, `Controller Reload`.
- **Реализм и авто (`ikt32` и др.):** `Manual Transmission` (МКПП и рули), `Add-On Vehicle Spawner`, `Real-Time Handling Editor`, `InversePower`, `DashHook`, `Glowing Brake Discs`, `Slam It`, `Remote Vehicle Control`, `Simple Fuel System`, `LeFix Speedometer`, `Dial Accuracy Fix`, `Disarm (как в GTA IV)`, `Vehicle Persistence`, `Euphorically (Ragdoll)`.
- **Графика и экшн:** `AMD FidelityFX FSR 1.0 (+FPS)`, `Chaos Mod V (300+ эффектов)`, `Player Companion`, `Dumpster Diving`, `Bicycle City`.

### 65 встроенных офлайн SHVDN3 C#-модов
- **Реализм (15):** Круиз-контроль, Поворотники/Аварийка, Двигатель и Двери, Ограничитель скорости, Ремень безопасности, Ремонт и Мойка, Тактический урон 2.8x, No Ragdoll, Свободная Дрон-Камера (`F12`), Реальное время ПК, Скрыть HUD, Плотность трафика, Смена персонажа, Контроллер розыска, Кино-походка.
- **Геймплей и RP (10):** Полицейский патруль, Уличный спринт (+$50K), Война банд, Выживание (волны армии), Охотник за головами (+$100K), Вертолёт Buzzard, Автопилот к метке, Прыжок с 1200 м, Магнитный буксир, Полный имба-арсенал.
- **Суперсилы (12):** Флэш, Халк, Гравипушка HL2, Полёт Железного Человека, Паутина Человека-Паука, Магнето (вихрь из авто), Остановка времени (DIO), Сила Джедая, Удар Сайтамы, Реактивный ранец, Матрица Bullet Time, Телепорт/Блинк, Режим Бога.
- **Имба-оружие (7):** Пушка Машинами, Чёрная Дыра, Лазерные глаза, Молот Тора, Разрывные/Огненные патроны, Орбитальный авиаудар, ЭМИ-импульс.
- **Транспорт (11):** Гипер-Нитро, Летающие авто, Подводная машина, Липкие шины, Фулл-тюнинг в 1 клик, Студия покраски, Гидравлика лоурайдера, Спавнер гиперкаров, Drift King, RGB Неон, Таран-рампа.
- **Мир и Хаос (8):** Торнадо, Зомби-апокалипсис, Метеоритный дождь, Армия клонов (×6), Отряд SWAT, Невесомость, Безумный трафик, Денежный дождь (+$10M), Мастер погоды.

### 4 пресета графики + 8 сборок в 1 клик
- *Базовый Стартер Модов* · *Супергеройский Имба-Пак* · *Максимальный Реализм Pro* · *Дрифт, Стенс и Гонки* · *Тотальный Хаос и Угар* · *Криминал, Экшн и RP* · *Империя Суперкаров* · *Студия Кино и Скриншотов*.

---

## Быстрый старт

1. Скачайте **`CarbonLauncher-Setup.exe`** и установите лаунчер.
2. Нажмите **«Установить всё ядро»** на главной (`ASI Loader`, `SHVDN 3`, `Menyoo 2.0`, `LemonUI`, `-nobattleye`).
3. Скачайте официальный `ScriptHookV` с [dev-c.com](http://www.dev-c.com/gtav/scripthookv/) и перетащите ZIP в окно **«Менеджер»**.
4. Устанавливайте любые из 95 модов или 8 сборок в 1 клик и жмите **«ИГРАТЬ В GTA V»**.

---

## Сборка и тесты

```bash
python -m pip install -r requirements.txt
python -m unittest tests/test_carbon.py -v
python build_release.py
```
