"""GTA V installation detection, system status, config storage, and game launch."""

from __future__ import annotations

import ctypes
import ctypes.wintypes
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import winreg
except ImportError:  # pragma: no cover
    winreg = None  # type: ignore

try:
    import psutil
except ImportError:  # pragma: no cover
    psutil = None  # type: ignore


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"))


def get_bundle_root() -> Path:
    if is_frozen():
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parent.parent


def get_data_dir() -> Path:
    if is_frozen():
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / "CarbonLauncher"
    return Path(__file__).resolve().parent.parent / "data"


APP_ROOT = get_bundle_root()
DATA_DIR = get_data_dir()
CONFIG_PATH = DATA_DIR / "config.json"

DEFAULT_CONFIG: Dict[str, Any] = {
    "gta_path": "",
    "auto_nobattleye": True,
    "safe_online_mode": False,
    "theme_intensity": "carbon",
    "last_preset": "",
}


def ensure_data_dir(data_dir: Optional[Path] = None) -> Path:
    target = Path(data_dir) if data_dir else DATA_DIR
    target.mkdir(parents=True, exist_ok=True)
    return target


def load_config(config_path: Optional[Path] = None) -> Dict[str, Any]:
    path = Path(config_path) if config_path else CONFIG_PATH
    cfg = dict(DEFAULT_CONFIG)
    if path.is_file():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cfg.update(loaded)
        except Exception:
            pass
    return cfg


def save_config(updates: Dict[str, Any], config_path: Optional[Path] = None) -> Dict[str, Any]:
    path = Path(config_path) if config_path else CONFIG_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    cfg = load_config(path)
    cfg.update(updates)
    path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return cfg


def _is_valid_gta_dir(path_str: str | Path | None) -> bool:
    if not path_str:
        return False
    try:
        p = Path(path_str)
        return p.is_dir() and (p / "GTA5.exe").is_file()
    except OSError:
        return False


def _detect_from_registry() -> Optional[str]:
    if winreg is None:
        return None
    direct_keys = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Rockstar Games\Grand Theft Auto V", "InstallFolder"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Rockstar Games\Grand Theft Auto V", "InstallFolder"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Rockstar Games\GTAV", "InstallFolder"),
    ]
    for hive, subkey, value_name in direct_keys:
        try:
            with winreg.OpenKey(hive, subkey) as key:
                val, _ = winreg.QueryValueEx(key, value_name)
                if _is_valid_gta_dir(val):
                    return str(Path(val))
        except OSError:
            continue

    uninstall_roots = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    for hive, root_path in uninstall_roots:
        try:
            with winreg.OpenKey(hive, root_path) as root:
                count = winreg.QueryInfoKey(root)[0]
                for i in range(count):
                    try:
                        name = winreg.EnumKey(root, i)
                        with winreg.OpenKey(root, name) as item:
                            try:
                                display_name, _ = winreg.QueryValueEx(item, "DisplayName")
                            except OSError:
                                continue
                            if not display_name or "grand theft auto v" not in str(display_name).lower():
                                continue
                            if "enhanced" in str(display_name).lower():
                                continue
                            for val_name in ("InstallLocation", "InstallFolder"):
                                try:
                                    loc, _ = winreg.QueryValueEx(item, val_name)
                                    if _is_valid_gta_dir(loc):
                                        return str(Path(loc))
                                except OSError:
                                    continue
                    except OSError:
                        continue
        except OSError:
            continue
    return None


def _detect_from_common_paths() -> Optional[str]:
    suffixes = [
        r"SteamLibrary\steamapps\common\Grand Theft Auto V",
        r"Program Files (x86)\Steam\steamapps\common\Grand Theft Auto V",
        r"Program Files\Steam\steamapps\common\Grand Theft Auto V",
        r"Games\Grand Theft Auto V",
        r"Program Files\Rockstar Games\Grand Theft Auto V",
        r"Program Files\Epic Games\GTAV",
        r"Epic Games\GTAV",
        r"Rockstar Games\Grand Theft Auto V",
    ]
    for drive in ("C", "D", "E", "F"):
        for suffix in suffixes:
            candidate = Path(f"{drive}:\\{suffix}")
            if _is_valid_gta_dir(candidate):
                return str(candidate)
    return None


def detect_gta_path(config_path: Optional[Path] = None) -> Optional[str]:
    cfg = load_config(config_path)
    saved = cfg.get("gta_path", "")
    if _is_valid_gta_dir(saved):
        return str(Path(saved))
    from_reg = _detect_from_registry()
    if from_reg:
        return from_reg
    return _detect_from_common_paths()


def get_documents_dir() -> Path:
    if os.name == "nt":
        try:
            CSIDL_PERSONAL = 5
            SHGFP_TYPE_CURRENT = 0
            buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
            res = ctypes.windll.shell32.SHGetFolderPathW(None, CSIDL_PERSONAL, None, SHGFP_TYPE_CURRENT, buf)
            if res == 0 and buf.value:
                return Path(buf.value)
        except Exception:
            pass
    return Path.home() / "Documents"


def get_settings_xml_path(override: Optional[Path] = None) -> Path:
    if override is not None:
        return Path(override)
    return get_documents_dir() / "Rockstar Games" / "GTA V" / "settings.xml"


def _read_gta_version(gta_dir: Path) -> str:
    version_file = gta_dir / "version.txt"
    if version_file.is_file():
        try:
            text = version_file.read_text(encoding="utf-8", errors="ignore").strip()
            if text:
                return text
        except OSError:
            pass
    return "Неизвестно"


def _is_gta_running() -> bool:
    if psutil is None:
        return False
    targets = {"gta5.exe", "gta5_be.exe", "playgtav.exe"}
    try:
        for proc in psutil.process_iter(["name"]):
            name = (proc.info.get("name") or "").lower()
            if name in targets:
                return True
    except Exception:
        pass
    return False


def _parse_display_summary(settings_path: Path) -> Dict[str, Any]:
    summary: Dict[str, Any] = {
        "gpu_name": "Не определена",
        "resolution": "—",
        "refresh_rate": 60,
        "settings_exists": settings_path.is_file(),
    }
    if not settings_path.is_file():
        return summary
    try:
        tree = ET.parse(settings_path)
        root = tree.getroot()
        gpu_el = root.find("VideoCardDescription")
        if gpu_el is not None and gpu_el.text:
            summary["gpu_name"] = gpu_el.text.strip()
        video = root.find("video")
        if video is not None:
            w = video.find("ScreenWidth")
            h = video.find("ScreenHeight")
            r = video.find("RefreshRate")
            if w is not None and h is not None:
                summary["resolution"] = f"{w.attrib.get('value', '1920')}×{h.attrib.get('value', '1080')}"
            if r is not None:
                try:
                    summary["refresh_rate"] = int(r.attrib.get("value", "60"))
                except ValueError:
                    summary["refresh_rate"] = 60
    except Exception:
        pass
    return summary


def _has_commandline_flag(gta_dir: Path, flag: str) -> bool:
    cmd_file = gta_dir / "commandline.txt"
    if not cmd_file.is_file():
        return False
    try:
        content = cmd_file.read_text(encoding="utf-8", errors="ignore").lower()
        return flag.lower() in content.split()
    except OSError:
        return False


def get_core_status(gta_dir: Optional[Path]) -> Dict[str, bool]:
    if not gta_dir or not gta_dir.is_dir():
        return {
            "scripthookv": False,
            "asi_loader": False,
            "mods_loader": False,
            "crash_fixes": False,
            "shvdn": False,
            "scripts_dir": False,
            "nobattleye": False,
            "menyoo": False,
        }
    return {
        "scripthookv": (gta_dir / "ScriptHookV.dll").is_file(),
        "asi_loader": (gta_dir / "dinput8.dll").is_file(),
        "mods_loader": (gta_dir / "RageOpenV.asi").is_file() or (gta_dir / "OpenIV.asi").is_file(),
        "crash_fixes": (gta_dir / "HeapAdjuster.asi").is_file() and (gta_dir / "PackfileLimitAdjuster.asi").is_file(),
        "shvdn": (
            (gta_dir / "ScriptHookVDotNet-Loader.asi").is_file()
            or (gta_dir / "ScriptHookVDotNet.asi").is_file()
        ) and (gta_dir / "ScriptHookVDotNet3.dll").is_file(),
        "scripts_dir": (gta_dir / "scripts").is_dir(),
        "nobattleye": _has_commandline_flag(gta_dir, "-nobattleye"),
        "menyoo": (gta_dir / "Menyoo.asi").is_file(),
    }


def _count_manifest_mods(manifest_path: Optional[Path] = None) -> tuple[int, int]:
    path = Path(manifest_path) if manifest_path else (DATA_DIR / "installed_manifest.json")
    if not path.is_file():
        return 0, 0
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return 0, 0
        total = len(data)
        active = sum(1 for item in data.values() if isinstance(item, dict) and item.get("enabled", True))
        return total, active
    except Exception:
        return 0, 0


def get_system_status(
    gta_path: Optional[str] = None,
    settings_path: Optional[Path] = None,
    config_path: Optional[Path] = None,
    manifest_path: Optional[Path] = None,
) -> Dict[str, Any]:
    cfg = load_config(config_path)
    resolved_gta = gta_path if gta_path is not None else detect_gta_path(config_path)
    gta_dir = Path(resolved_gta) if resolved_gta else None
    gta_found = bool(gta_dir and _is_valid_gta_dir(gta_dir))

    s_path = get_settings_xml_path(settings_path)
    display = _parse_display_summary(s_path)
    core = get_core_status(gta_dir if gta_found else None)
    installed_count, active_count = _count_manifest_mods(manifest_path)

    is_steam = bool(gta_found and gta_dir and (gta_dir / "steam_api64.dll").is_file())
    has_miami = bool(gta_found and gta_dir and (gta_dir / "miami-graphics").is_dir())

    return {
        "gta_found": gta_found,
        "gta_path": str(gta_dir) if gta_dir else "",
        "gta_version": _read_gta_version(gta_dir) if gta_found and gta_dir else "—",
        "is_steam": is_steam,
        "is_running": _is_gta_running(),
        "gpu_name": display["gpu_name"],
        "resolution": display["resolution"],
        "refresh_rate": display["refresh_rate"],
        "settings_path": str(s_path),
        "settings_exists": display["settings_exists"],
        "core_status": core,
        "safe_online_mode": bool(cfg.get("safe_online_mode", False)),
        "auto_nobattleye": bool(cfg.get("auto_nobattleye", True)),
        "last_preset": cfg.get("last_preset", ""),
        "installed_count": installed_count,
        "active_count": active_count,
        "has_miami_graphics": has_miami,
    }


def launch_gta(gta_path: Optional[str], mode: str = "story") -> Dict[str, Any]:
    resolved = gta_path or detect_gta_path()
    if not resolved or not _is_valid_gta_dir(resolved):
        raise FileNotFoundError("Папка GTA V не найдена. Укажите путь в настройках лаунчера.")

    gta_dir = Path(resolved)
    if (gta_dir / "steam_api64.dll").is_file() and mode == "story":
        os.startfile("steam://rungameid/271590")  # type: ignore[attr-defined]
        return {"ok": True, "method": "steam", "message": "Запуск GTA V через Steam..."}

    if (gta_dir / "steam_api64.dll").is_file() and mode == "online":
        os.startfile("steam://rungameid/271590")  # type: ignore[attr-defined]
        return {"ok": True, "method": "steam_online", "message": "Запуск GTA V Online через Steam..."}

    for exe_name in ("PlayGTAV.exe", "GTA5.exe"):
        exe = gta_dir / exe_name
        if exe.is_file():
            subprocess.Popen([str(exe)], cwd=str(gta_dir))
            return {"ok": True, "method": exe_name, "message": f"Запуск {exe_name}..."}

    raise FileNotFoundError("Не найден исполняемый файл GTA V.")


def open_folder(path_str: str) -> Dict[str, Any]:
    target = Path(path_str)
    if not target.exists():
        if target.suffix:
            target = target.parent
        target.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        os.startfile(str(target))  # type: ignore[attr-defined]
    return {"ok": True, "path": str(target)}
