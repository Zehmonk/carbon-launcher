<div align="center">

<img src="assets/carbon.png" width="110" alt="Carbon Launcher Icon" />

# CARBON LAUNCHER

**Лаунчер для GTA V Legacy с живым каталогом `ru.gta5-mods.com` (80 000+ модов и машин)**  
**20 000+ реальных авто** · **95 встроенных и GitHub-модов** · **8 сборок в 1 клик** · Настройка `settings.xml` · Безопасный `Моды | Online`

[![Release v2.0.0](https://img.shields.io/badge/Release-v2.0.0-e5eaf2?style=for-the-badge&logo=github&logoColor=10141c)](https://github.com/Zehmonk/carbon-launcher/releases/tag/v2.0.0)
[![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-151922?style=for-the-badge)](https://github.com/Zehmonk/carbon-launcher/releases/latest)
[![GTA5-Mods](https://img.shields.io/badge/GTA5--Mods.ru-80%2C000%2B%20Live-1e2432?style=for-the-badge)](#каталог-ru-gta5-mods-com)

---

<img src="assets/preview.png" width="920" alt="Carbon Launcher v2.0.0 — Soft Cinematic UI" />

</div>

---

## Скачать

Перейдите в раздел **[Releases → v2.0.0](https://github.com/Zehmonk/carbon-launcher/releases/tag/v2.0.0)**:

| Файл | Описание |
| :--- | :--- |
| **`CarbonLauncher-Setup.exe`** | Установщик для Windows (ярлык на Рабочем столе, меню «Пуск», деинсталлятор) |
| **`CarbonLauncher.exe`** | Портативная standalone-версия — работает сразу без установки и без Python |

---

## Что нового в v2.0.0

### Живой каталог `ru.gta5-mods.com` (80 000+ модов!)
- **20 000+ машин и транспорта** (BMW, Mercedes, Nissan GTR, Lamborghini, Porsche, Ferrari, Audi, Bugatti, Supra, ВАЗ/Lada, мотоциклы, вертолёты, самолёты).
- Все категории: *Транспорт и авто*, *Скрипты*, *Оружие*, *Персонажи и скины*, *Карты и интерьеры*, *Покраски и винилы*, *Графика и разное*, *Инструменты*.
- Реальные скриншоты, рейтинг `★`, загрузки, сортировка, пагинация, быстрый поиск по маркам и **установка в 1 клик**:
  - Поддержка `.zip`, `.rar`, `.7z`, `.oiv`, `.asi`, `.cs`, `.dll` (встроенный `bsdtar`/libarchive Windows).
  - Умная распаковка **Add-On авто (`dlc.rpf`)** прямо в `mods/update/x64/dlcpacks/<name>/dlc.rpf` с готовой строкой для `dlclist.xml`.
  - Просмотр полной галереи скриншотов и описания прямо внутри лаунчера.
- **Крупный, комфортный текст** на всех карточках модов (мягкий тёмный интерфейс `#0c0f15`, zero eye-strain).

### Плюс 95 встроенных и GitHub-модов с уникальными обложками
- **26 проверенных GitHub-релизов** (`ASI Loader`, `SHVDN 3`, `Menyoo 2.0 SP`, `Chaos Mod V`, `Manual Transmission`, `Add-On Vehicle Spawner`, `AMD FSR 1.0`, `Slam It`, `Glowing Brake Discs`, `Simple Fuel`, `LeFix Speedometer`, `Disarm`, `Euphorically` и др.).
- **65 встроенных офлайн SHVDN3 C#-модов** (Реализм, RP, Суперсилы, Имба-оружие, Транспорт, Мир и Хаос).
- **4 пресета графики** + **8 готовых сборок в 1 клик**.
- Полный редактор **`settings.xml`** с авто-бэкапами и **`commandline.txt`** (`-nobattleye`).
- Переключатель **`Моды | Online`** с карантином файлов.

---

## Быстрый старт

1. Скачайте **`CarbonLauncher-Setup.exe`** и установите лаунчер.
2. Нажмите **«Установить всё ядро»** на главной (`ASI Loader`, `SHVDN 3`, `Menyoo 2.0`, `LemonUI`, `-nobattleye`).
3. Скачайте официальный `ScriptHookV` с [dev-c.com](http://www.dev-c.com/gtav/scripthookv/) и перетащите ZIP в **«Менеджер»**.
4. Открывайте вкладку **«GTA5-Mods.ru»** или **«Встроенные»**, ставьте любые машины и моды в 1 клик и нажимайте **«ИГРАТЬ В GTA V»**.

---

## Сборка и тесты

```bash
python -m pip install -r requirements.txt
python -m unittest tests/test_carbon.py -v
python build_release.py
```
