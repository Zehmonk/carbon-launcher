<div align="center">

<img src="assets/carbon.png" width="110" alt="Carbon Launcher Icon" />

# CARBON LAUNCHER

**Монохромный Liquid Glass лаунчер для GTA V Legacy**  
33+ имбовых мода в один клик · Настройка графики `settings.xml` · Безопасный режим `Моды | Online`

[![Release v1.0.0](https://img.shields.io/badge/Release-v1.0.0-ffffff?style=for-the-badge&logo=github&logoColor=000000)](https://github.com/Zehmonk/carbon-launcher/releases/tag/v1.0.0)
[![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-09090b?style=for-the-badge)](https://github.com/Zehmonk/carbon-launcher/releases/latest)
[![Mods](https://img.shields.io/badge/Mods-33%2B%20One--Click-27272a?style=for-the-badge)](#каталог-модов)

---

<img src="assets/preview.png" width="920" alt="Carbon Launcher — Monochrome Liquid Glass UI" />

</div>

---

## Скачать

Перейдите в раздел **[Releases → v1.0.0](https://github.com/Zehmonk/carbon-launcher/releases/tag/v1.0.0)**:

| Файл | Описание |
| :--- | :--- |
| **`CarbonLauncher-Setup.exe`** | Установщик для Windows (ярлык на Рабочем столе, меню «Пуск», деинсталлятор) |
| **`CarbonLauncher.exe`** | Портативная standalone-версия — работает сразу без установки |

> Python и Node.js **не требуются**.

---

## Возможности

- **Чёрно-белый Liquid Glass интерфейс** — переключатель полярности **Obsidian Black Glass ◐ Porcelain White Glass** прямо в верхней панели, живая анимация жидкого серебра, стеклянные блики за курсором и тактильные keycap-бейджи клавиш.
- **33+ мода в один клик**:
  - **6 проверенных релизов с GitHub:** `Ultimate ASI Loader`, `ScriptHookVDotNet 3 (nightly)`, `Menyoo 2.0 SP`, `Chaos Mod V`, `LemonUI`, `NativeUI`.
  - **25 встроенных SHVDN3 C#-модов** (ставятся офлайн в `scripts/` мгновенно):
    - *Суперсилы:* Флэш (`Ctrl+F`), Халк (`Ctrl+H`), Гравипушка HL2 (`Ctrl+G`), Полёт Железного Человека (`Ctrl+I`), Матрица Bullet Time (`CapsLock`), Телепорт/Блинк (`Ctrl+T`/`Ctrl+X`), Режим Бога Infinity (`F9`).
    - *Имба-оружие:* Пушка Машинами (`Ctrl+V`), Чёрная Дыра (`Ctrl+B`), Молот Тора (`Ctrl+L`), Разрывные/Огненные патроны (`Ctrl+E`), Орбитальный Авиаудар (`Ctrl+O`).
    - *Транспорт:* Гипер-Нитро (`Ctrl+N`), Летающие и Прыгающие Авто (`Ctrl+J`), Спавнер Гиперкаров (`F6`), Drift King Pro (`Ctrl+D`), RGB Неон и Хамелеон (`Ctrl+R`), Таран-Рампа (`Ctrl+M`).
    - *Мир и Хаос:* Зомби-Апокалипсис (`Ctrl+Z`), Метеоритный Дождь (`Ctrl+K`), Элитный Отряд SWAT (`F7`), Луна и Невесомость (`Ctrl+U`), Безумный Трафик (`Ctrl+Y`), Денежный Дождь +$10M (`Ctrl+P`), Мастер Погоды и Времени (`F10`).
  - **2 пресета графики** в каталоге (`Carbon Ultra RTX`, `Баланс 144 FPS`).
- **4 готовые сборки в 1 клик**: *Базовый Стартер Модов*, *Супергеройский Имба-Пак*, *Тотальный Хаос и Угар*, *Уличный Король и Дрифт*.
- **Редактор `settings.xml` и `commandline.txt`**:
  - Автоопределение папки GTA V (Steam / Epic / Rockstar) и видеокарты.
  - 4 пресета графики (`Carbon Ultra RTX`, `Баланс 144 FPS`, `Турбо FPS`, `Кино-Фотореализм`).
  - Автоматический бэкап `settings.xml` перед каждым сохранением и откат в 1 клик.
- **Безопасный переключатель `Моды | Online`**: одним кликом переносит все моды и `ScriptHookV.dll`/`dinput8.dll` в карантин и убирает `-nobattleye`, а при возврате восстанавливает всё обратно.
- **Drag & Drop импорт модов**: перетащите `.zip` (включая официальный `ScriptHookV_*.zip` с `dev-c.com`), `.asi`, `.cs` или `.dll` — лаунчер сам разложит файлы по нужным папкам.

---

## Быстрый старт с модами

1. Скачайте **`CarbonLauncher-Setup.exe`** и установите лаунчер.
2. Нажмите **«Установить всё ядро»** на главной (автоматически поставит `ASI Loader`, `SHVDN 3`, `Menyoo 2.0`, `LemonUI` и добавит `-nobattleye`).
3. Скачайте официальный `ScriptHookV` с [dev-c.com](http://www.dev-c.com/gtav/scripthookv/) (кнопка есть прямо в лаунчере) и перетащите ZIP-архив в окно **«Менеджер»**.
4. Выбирайте любые моды или сборки и нажимайте **«ИГРАТЬ В GTA V»**.

---

## Сборка из исходников

```bash
python -m pip install -r requirements.txt
python build_release.py
```

Готовые файлы появятся в `dist/`:
- `dist/CarbonLauncher.exe`
- `dist/CarbonLauncher-Setup.exe`

Запуск тестов:
```bash
python -m unittest tests/test_carbon.py -v
```

---

## Структура проекта

```text
carbon-launcher/
├── carbon_backend/         # FastAPI сервер, детектор GTA V, settings.xml, 25 C#-модов, инсталлятор
├── web/                    # Monochrome Liquid Glass интерфейс (Obsidian / Porcelain)
├── installer/              # Чёрно-белый GUI-установщик Windows (LZMA + ярлыки + Uninstall)
├── assets/                 # Иконки (carbon.ico, carbon.png) и превью интерфейса
├── tests/                  # Изолированные unit-тесты (не трогают реальную GTA V)
├── launch.py               # Точка входа desktop-приложения
└── build_release.py        # Скрипт автоматической сборки .exe и Setup.exe
```
