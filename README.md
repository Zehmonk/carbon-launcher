<div align="center">

<img src="assets/carbon.png" width="110" alt="Carbon Launcher Icon" />

# CARBON LAUNCHER

**Лаунчер для GTA V Legacy с живым каталогом `ru.gta5-mods.com` (80 000+ модов и машин)**  
**Туториалы по управлению для каждого мода** · **95 уникальных реальных скриншотов** · **20 000+ реальных авто** · **8 сборок в 1 клик** · Настройка `settings.xml` · Безопасный `Моды | Online`

[![Release v2.2.2](https://img.shields.io/badge/Release-v2.2.2-e5eaf2?style=for-the-badge&logo=github&logoColor=10141c)](https://github.com/Zehmonk/carbon-launcher/releases/tag/v2.2.2)
[![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-151922?style=for-the-badge)](https://github.com/Zehmonk/carbon-launcher/releases/latest)
[![GTA5-Mods](https://img.shields.io/badge/GTA5--Mods.ru-80%2C000%2B%20Live-1e2432?style=for-the-badge)](#каталог-ru-gta5-mods-com)

---

<img src="assets/preview.png" width="920" alt="Carbon Launcher v2.2.2 — Universal RPF7 & OIV Installer" />

</div>

---

## Скачать

Перейдите в раздел **[Releases → v2.2.2](https://github.com/Zehmonk/carbon-launcher/releases/tag/v2.2.2)**:

| Файл | Описание |
| :--- | :--- |
| **`CarbonLauncher-Setup.exe`** | Установщик для Windows (ярлык на Рабочем столе, меню «Пуск», деинсталлятор) |
| **`CarbonLauncher.exe`** | Портативная standalone-версия — работает сразу без установки и без Python |

---

## Что нового в v2.2.2
- **Авто-фикс цветных/спутниковых карт (`apply-map-dlc`)**: если у скачанного мода карты сломан `content.xml` (как у *4K Satellite View Map*), Carbon извлекает все тайлы `minimap_*.ytd` (с сохранением `RSC7`-заголовков) и `mapzoomdata.meta` и вшивает их напрямую в `mods\update\update.rpf\x64\data\cdimages\scaleform_generic.rpf`!

## Что нового в v2.2.1
- Исправлена распаковка **ScriptHookVDotNet 3.7 Nightly** (`ScriptHookVDotNet-Loader.asi` + `ScriptHookVDotNet.dll`).
- Добавлена защита от **устаревших (`OUTDATED`) модов** с `ru.gta5-mods.com` (красный бейдж `УСТАРЕЛ`, подтверждение перед установкой, пропуск в «Починить все моды»).
- Добавлена кнопка **«Сбросить mods/ (чёрный экран)»** в «Менеджере» — пересоздаёт чистый `mods\update\update.rpf` и сохраняет здоровые Add-On моды (например, цветную карту).

## Что нового в v2.2.0

### Универсальный установщик модов (RPF7 + `.oiv` + авто `dlclist.xml` + `RageOpenV`)
- **Нативный движок `CarbonRpfTool.exe`** (Open RPF7 + `.oiv` парсер на базе `CodeWalker.Core.dll`, скачиваемой при первом запуске с официального GitHub):
  - Автоматически копирует `update\update.rpf` → `mods\update\update.rpf` и **сам прописывает Add-On `dlc.rpf` в `dlclist.xml`**!
  - Автоматически устанавливает **`.oiv` пакеты** (например, *Euphoria Ragdoll Overhaul*, *World of Variety*).
  - Автоматически вшивает **`minimap.rpf`**, **`gameconfig.xml`**, **`visualsettings.dat`**, **`handling.meta`** прямо в нужные `mods\` RPF-архивы (цветная карта + радар теперь работают из коробки!).
  - Фильтрует папки `BACKUP FILES`, `Old ver.`, `options`, `FiveM`, чтобы не ставить старые или резервные копии.
- **Авто-зависимости и защита от вылетов:** добавлены `RageOpenV.asi` (открытая замена `OpenIV.asi` для загрузки папки `mods/`), `HeapAdjuster.asi` и `PackfileLimitAdjuster.asi` — всего **98 встроенных и GitHub-модов**.
- **Кнопка «Починить все моды (1 клик)»** на главной и в «Менеджере»: доставляет недостающее ядро, регистрирует все `dlcpacks` в `dlclist.xml` и переустанавливает ранее распакованные `.oiv`/карты!

## Что нового в v2.1.0

### Туториал по управлению для каждого мода
- На каждой карточке (и во встроенном каталоге, и в `GTA5-Mods.ru`, и в «Менеджере») появилась кнопка **«Туториал»**.
- Выдвижная панель с визуальной **таблицей клавиш** (`<kbd>` кнопки), **пошаговой инструкцией** (`1–4`) и полезным **советом** по настройке и запуску.
- Все клавиши для 65 встроенных C#-модов сверены напрямую с исходным кодом скриптов!
- Для живых модов `ru.gta5-mods.com` туториал генерируется автоматически: парсит горячие клавиши, имя спавна (`Spawn Name`), Add-On `dlclist.xml` инструкцию и рекомендации по категориям.

### 95 уникальных реальных скриншотов модов (без дублей!)
- Все 95 обложек во встроенном каталоге заменены на **реальные скриншоты соответствующих модов с `ru.gta5-mods.com`** — 95 из 95 уникальных изображений (строгая проверка по URL, SHA256 и перцептивному dHash).
- Все 8 карточек сборок получили живые мозаики `2×2` из скриншотов входящих в них модов.

## Возможности v2.0.0+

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
