"""GTA V settings.xml & commandline.txt reader, writer, presets, and backups."""

from __future__ import annotations

import shutil
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .gta_detector import DATA_DIR, detect_gta_path, get_settings_xml_path

BACKUP_DIR = DATA_DIR / "backups" / "settings"

VIDEO_INT_FIELDS = (
    "ScreenWidth",
    "ScreenHeight",
    "RefreshRate",
    "AspectRatio",
    "Windowed",
    "VSync",
)

GRAPHICS_INT_FIELDS = (
    "TextureQuality",
    "ShaderQuality",
    "WaterQuality",
    "ParticleQuality",
    "PostFX",
    "ShadowQuality",
    "MSAA",
    "ReflectionMSAA",
    "GrassQuality",
    "ReflectionQuality",
    "Tessellation",
    "AnisotropicFiltering",
    "SSAO",
    "Shadow_SoftShadows",
    "DX_Version",
)

GRAPHICS_FLOAT_FIELDS = (
    "CityDensity",
    "PedVarietyMultiplier",
    "VehicleVarietyMultiplier",
    "LodScale",
    "VehicleLodBias",
    "PedLodBias",
    "Shadow_Distance",
    "MaxLodScale",
    "Shadow_SplitZStart",
    "Shadow_SplitZEnd",
    "MotionBlurStrength",
)

GRAPHICS_BOOL_FIELDS = (
    "FXAA_Enabled",
    "TXAA_Enabled",
    "UltraShadows_Enabled",
    "Shadow_ParticleShadows",
    "Shadow_LongShadows",
    "Reflection_MipBlur",
    "DoF",
    "HdStreamingInFlight",
    "Lighting_FogVolumes",
)

DEFAULT_VIDEO: Dict[str, Any] = {
    "ScreenWidth": 1920,
    "ScreenHeight": 1080,
    "RefreshRate": 144,
    "AspectRatio": 0,
    "Windowed": 2,
    "VSync": 0,
}

DEFAULT_GRAPHICS: Dict[str, Any] = {
    "TextureQuality": 2,
    "ShaderQuality": 2,
    "WaterQuality": 2,
    "ParticleQuality": 2,
    "PostFX": 2,
    "ShadowQuality": 2,
    "FXAA_Enabled": True,
    "TXAA_Enabled": False,
    "MSAA": 2,
    "ReflectionMSAA": 2,
    "CityDensity": 0.9,
    "PedVarietyMultiplier": 0.9,
    "VehicleVarietyMultiplier": 0.9,
    "LodScale": 1.0,
    "VehicleLodBias": 0.0,
    "PedLodBias": 0.0,
    "GrassQuality": 2,
    "ReflectionQuality": 2,
    "Shadow_Distance": 1.0,
    "MaxLodScale": 0.5,
    "Tessellation": 2,
    "AnisotropicFiltering": 16,
    "SSAO": 2,
    "Shadow_SoftShadows": 3,
    "Shadow_SplitZStart": 0.93,
    "Shadow_SplitZEnd": 0.89,
    "UltraShadows_Enabled": False,
    "Shadow_ParticleShadows": True,
    "Shadow_LongShadows": True,
    "Reflection_MipBlur": False,
    "DX_Version": 2,
    "DoF": True,
    "HdStreamingInFlight": True,
    "MotionBlurStrength": 0.0,
    "Lighting_FogVolumes": True,
}

KNOWN_COMMANDLINE_FLAGS: List[Dict[str, str]] = [
    {
        "flag": "-nobattleye",
        "title": "Отключить BattlEye",
        "desc": "Обязательно для сюжетных модов (ScriptHookV / Menyoo / SHVDN3).",
        "recommended": "true",
    },
    {
        "flag": "-ignoreDifferentVideoCard",
        "title": "Игнорировать смену GPU",
        "desc": "Не сбрасывать графику при обновлении драйверов или смене видеокарты.",
        "recommended": "true",
    },
    {
        "flag": "-StraightIntoFreemode",
        "title": "Быстрый вход",
        "desc": "Пропускает часть вступительных экранов при запуске игры.",
        "recommended": "false",
    },
    {
        "flag": "-high",
        "title": "Высокий приоритет CPU",
        "desc": "Уменьшает статтеры и повышает стабильность 1% low FPS.",
        "recommended": "true",
    },
    {
        "flag": "-noInGameDOF",
        "title": "Отключить размытие DoF",
        "desc": "Делает картинку максимально чёткой в перестрелках и при вождении.",
        "recommended": "false",
    },
    {
        "flag": "-borderless",
        "title": "Окно без рамки",
        "desc": "Мгновенный Alt+Tab без сворачивания экрана.",
        "recommended": "false",
    },
    {
        "flag": "-windowed",
        "title": "Оконный режим",
        "desc": "Принудительно запускает игру в окне.",
        "recommended": "false",
    },
    {
        "flag": "-noquattransform",
        "title": "Быстрые трансформации",
        "desc": "Отключает кватернионную оптимизацию для старых сцен и модов.",
        "recommended": "false",
    },
]

GRAPHICS_PRESETS: Dict[str, Dict[str, Any]] = {
    "ultra_rtx": {
        "id": "ultra_rtx",
        "name": "Carbon Ultra RTX",
        "subtitle": "Максимум чёткости и отражений",
        "badge": "ULTRA",
        "fps_hint": "75–110 FPS · RTX 3060 Ti+",
        "accent": "#22d3ee",
        "graphics": {
            "TextureQuality": 2,
            "ShaderQuality": 2,
            "WaterQuality": 2,
            "ParticleQuality": 2,
            "PostFX": 3,
            "ShadowQuality": 3,
            "FXAA_Enabled": True,
            "TXAA_Enabled": True,
            "MSAA": 4,
            "ReflectionMSAA": 4,
            "CityDensity": 1.0,
            "PedVarietyMultiplier": 1.0,
            "VehicleVarietyMultiplier": 1.0,
            "LodScale": 1.0,
            "VehicleLodBias": 1.0,
            "PedLodBias": 1.0,
            "GrassQuality": 3,
            "ReflectionQuality": 3,
            "Shadow_Distance": 2.0,
            "MaxLodScale": 1.0,
            "Tessellation": 3,
            "AnisotropicFiltering": 16,
            "SSAO": 2,
            "Shadow_SoftShadows": 5,
            "UltraShadows_Enabled": True,
            "Shadow_ParticleShadows": True,
            "Shadow_LongShadows": True,
            "Reflection_MipBlur": False,
            "DX_Version": 2,
            "DoF": True,
            "HdStreamingInFlight": True,
            "MotionBlurStrength": 0.0,
            "Lighting_FogVolumes": True,
        },
        "video": {"VSync": 0},
    },
    "balanced_144": {
        "id": "balanced_144",
        "name": "Баланс 144 FPS",
        "subtitle": "Идеал для 144 Гц монитора",
        "badge": "РЕКОМЕНД.",
        "fps_hint": "120–155 FPS · Ультра текстуры",
        "accent": "#34d399",
        "graphics": {
            "TextureQuality": 2,
            "ShaderQuality": 2,
            "WaterQuality": 1,
            "ParticleQuality": 1,
            "PostFX": 2,
            "ShadowQuality": 2,
            "FXAA_Enabled": True,
            "TXAA_Enabled": False,
            "MSAA": 2,
            "ReflectionMSAA": 2,
            "CityDensity": 0.85,
            "PedVarietyMultiplier": 0.85,
            "VehicleVarietyMultiplier": 0.85,
            "LodScale": 0.9,
            "VehicleLodBias": 0.4,
            "PedLodBias": 0.4,
            "GrassQuality": 1,
            "ReflectionQuality": 2,
            "Shadow_Distance": 1.0,
            "MaxLodScale": 0.4,
            "Tessellation": 2,
            "AnisotropicFiltering": 16,
            "SSAO": 1,
            "Shadow_SoftShadows": 3,
            "UltraShadows_Enabled": False,
            "Shadow_ParticleShadows": False,
            "Shadow_LongShadows": True,
            "Reflection_MipBlur": False,
            "DX_Version": 2,
            "DoF": False,
            "HdStreamingInFlight": True,
            "MotionBlurStrength": 0.0,
            "Lighting_FogVolumes": False,
        },
        "video": {"VSync": 0},
    },
    "fps_turbo": {
        "id": "fps_turbo",
        "name": "Турбо FPS",
        "subtitle": "Максимум плавности для хаоса и модов",
        "badge": "200+ FPS",
        "fps_hint": "180–240 FPS · Минимум задержки",
        "accent": "#f59e0b",
        "graphics": {
            "TextureQuality": 1,
            "ShaderQuality": 1,
            "WaterQuality": 0,
            "ParticleQuality": 0,
            "PostFX": 0,
            "ShadowQuality": 1,
            "FXAA_Enabled": True,
            "TXAA_Enabled": False,
            "MSAA": 0,
            "ReflectionMSAA": 0,
            "CityDensity": 0.5,
            "PedVarietyMultiplier": 0.5,
            "VehicleVarietyMultiplier": 0.5,
            "LodScale": 0.5,
            "VehicleLodBias": 0.0,
            "PedLodBias": 0.0,
            "GrassQuality": 0,
            "ReflectionQuality": 1,
            "Shadow_Distance": 1.0,
            "MaxLodScale": 0.0,
            "Tessellation": 0,
            "AnisotropicFiltering": 8,
            "SSAO": 0,
            "Shadow_SoftShadows": 1,
            "UltraShadows_Enabled": False,
            "Shadow_ParticleShadows": False,
            "Shadow_LongShadows": False,
            "Reflection_MipBlur": True,
            "DX_Version": 2,
            "DoF": False,
            "HdStreamingInFlight": False,
            "MotionBlurStrength": 0.0,
            "Lighting_FogVolumes": False,
        },
        "video": {"VSync": 0},
    },
    "cinematic_photoreal": {
        "id": "cinematic_photoreal",
        "name": "Кино-Фотореализм",
        "subtitle": "Глубокие тени, объёмный туман и DoF",
        "badge": "CINEMA",
        "fps_hint": "60–85 FPS · Для скриншотов и видео",
        "accent": "#a78bfa",
        "graphics": {
            "TextureQuality": 2,
            "ShaderQuality": 2,
            "WaterQuality": 2,
            "ParticleQuality": 2,
            "PostFX": 3,
            "ShadowQuality": 3,
            "FXAA_Enabled": True,
            "TXAA_Enabled": True,
            "MSAA": 4,
            "ReflectionMSAA": 8,
            "CityDensity": 1.0,
            "PedVarietyMultiplier": 1.0,
            "VehicleVarietyMultiplier": 1.0,
            "LodScale": 1.0,
            "VehicleLodBias": 1.0,
            "PedLodBias": 1.0,
            "GrassQuality": 3,
            "ReflectionQuality": 3,
            "Shadow_Distance": 2.0,
            "MaxLodScale": 1.0,
            "Tessellation": 3,
            "AnisotropicFiltering": 16,
            "SSAO": 2,
            "Shadow_SoftShadows": 5,
            "UltraShadows_Enabled": True,
            "Shadow_ParticleShadows": True,
            "Shadow_LongShadows": True,
            "Reflection_MipBlur": False,
            "DX_Version": 2,
            "DoF": True,
            "HdStreamingInFlight": True,
            "MotionBlurStrength": 0.35,
            "Lighting_FogVolumes": True,
        },
        "video": {"VSync": 0},
    },
}


def _to_bool(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in ("true", "1", "yes", "on")


def _parse_settings_tree(settings_path: Path) -> Dict[str, Any]:
    video = dict(DEFAULT_VIDEO)
    graphics = dict(DEFAULT_GRAPHICS)
    gpu_name = "Не определена"
    version = "27"
    config_source = "SMC_USER"

    if settings_path.is_file():
        tree = ET.parse(settings_path)
        root = tree.getroot()
        ver_el = root.find("version")
        if ver_el is not None:
            version = ver_el.attrib.get("value", "27")
        cs_el = root.find("configSource")
        if cs_el is not None and cs_el.text:
            config_source = cs_el.text.strip()
        gpu_el = root.find("VideoCardDescription")
        if gpu_el is not None and gpu_el.text:
            gpu_name = gpu_el.text.strip()

        vid_el = root.find("video")
        if vid_el is not None:
            for field in VIDEO_INT_FIELDS:
                el = vid_el.find(field)
                if el is not None and "value" in el.attrib:
                    try:
                        video[field] = int(float(el.attrib["value"]))
                    except ValueError:
                        pass

        gfx_el = root.find("graphics")
        if gfx_el is not None:
            for field in GRAPHICS_INT_FIELDS:
                el = gfx_el.find(field)
                if el is not None and "value" in el.attrib:
                    try:
                        graphics[field] = int(float(el.attrib["value"]))
                    except ValueError:
                        pass
            for field in GRAPHICS_FLOAT_FIELDS:
                el = gfx_el.find(field)
                if el is not None and "value" in el.attrib:
                    try:
                        graphics[field] = round(float(el.attrib["value"]), 4)
                    except ValueError:
                        pass
            for field in GRAPHICS_BOOL_FIELDS:
                el = gfx_el.find(field)
                if el is not None and "value" in el.attrib:
                    graphics[field] = _to_bool(el.attrib["value"])

    return {
        "version": version,
        "configSource": config_source,
        "gpu_name": gpu_name,
        "video": video,
        "graphics": graphics,
    }


def read_commandline_flags(gta_path: Optional[str] = None) -> List[str]:
    resolved = gta_path or detect_gta_path()
    if not resolved:
        return []
    cmd_file = Path(resolved) / "commandline.txt"
    if not cmd_file.is_file():
        return []
    try:
        tokens = cmd_file.read_text(encoding="utf-8", errors="ignore").split()
        flags: List[str] = []
        seen = set()
        for t in tokens:
            if t.startswith("-") and t.lower() not in seen:
                seen.add(t.lower())
                flags.append(t)
        return flags
    except OSError:
        return []


def write_commandline_flags(flags: List[str], gta_path: Optional[str] = None) -> List[str]:
    resolved = gta_path or detect_gta_path()
    if not resolved:
        return []
    cmd_file = Path(resolved) / "commandline.txt"
    cleaned: List[str] = []
    seen = set()
    for f in flags:
        token = f.strip()
        if not token:
            continue
        if not token.startswith("-"):
            token = "-" + token
        if token.lower() not in seen:
            seen.add(token.lower())
            cleaned.append(token)
    cmd_file.parent.mkdir(parents=True, exist_ok=True)
    cmd_file.write_text("\n".join(cleaned) + ("\n" if cleaned else ""), encoding="utf-8")
    return cleaned


def add_commandline_flag(flag: str, gta_path: Optional[str] = None) -> List[str]:
    flags = read_commandline_flags(gta_path)
    if all(f.lower() != flag.lower() for f in flags):
        flags.append(flag)
    return write_commandline_flags(flags, gta_path)


def remove_commandline_flag(flag: str, gta_path: Optional[str] = None) -> List[str]:
    flags = [f for f in read_commandline_flags(gta_path) if f.lower() != flag.lower()]
    return write_commandline_flags(flags, gta_path)


def _create_backup(settings_path: Path, backup_dir: Optional[Path] = None) -> Optional[str]:
    if not settings_path.is_file():
        return None
    bdir = Path(backup_dir) if backup_dir else BACKUP_DIR
    bdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:19]
    dest = bdir / f"settings_{stamp}.xml"
    shutil.copy2(settings_path, dest)
    # Keep at most 25 recent backups
    backups = sorted(bdir.glob("settings_*.xml"), key=lambda p: p.stat().st_mtime, reverse=True)
    for old in backups[25:]:
        try:
            old.unlink()
        except OSError:
            pass
    return dest.name


def list_backups(backup_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
    bdir = Path(backup_dir) if backup_dir else BACKUP_DIR
    if not bdir.is_dir():
        return []
    result: List[Dict[str, Any]] = []
    for f in sorted(bdir.glob("settings_*.xml"), key=lambda p: p.stat().st_mtime, reverse=True):
        st = f.stat()
        result.append({
            "filename": f.name,
            "size": st.st_size,
            "created_at": datetime.fromtimestamp(st.st_mtime).strftime("%d.%m.%Y %H:%M:%S"),
        })
    return result


def restore_backup(
    filename: str,
    settings_path: Optional[Path] = None,
    backup_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    bdir = Path(backup_dir) if backup_dir else BACKUP_DIR
    safe_name = Path(filename).name
    src = bdir / safe_name
    if not src.is_file():
        raise FileNotFoundError(f"Бэкап {safe_name} не найден.")
    s_path = get_settings_xml_path(settings_path)
    s_path.parent.mkdir(parents=True, exist_ok=True)
    _create_backup(s_path, bdir)
    shutil.copy2(src, s_path)
    return {"ok": True, "restored": safe_name, "settings": _parse_settings_tree(s_path)}


def get_full_settings(
    gta_path: Optional[str] = None,
    settings_path: Optional[Path] = None,
    backup_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    s_path = get_settings_xml_path(settings_path)
    parsed = _parse_settings_tree(s_path)
    flags = read_commandline_flags(gta_path)
    return {
        "settings_path": str(s_path),
        "settings_exists": s_path.is_file(),
        "gpu_name": parsed["gpu_name"],
        "version": parsed["version"],
        "video": parsed["video"],
        "graphics": parsed["graphics"],
        "commandline": flags,
        "known_flags": KNOWN_COMMANDLINE_FLAGS,
        "presets": list(GRAPHICS_PRESETS.values()),
        "backups": list_backups(backup_dir),
    }


def save_settings(
    video_updates: Optional[Dict[str, Any]] = None,
    graphics_updates: Optional[Dict[str, Any]] = None,
    commandline_flags: Optional[List[str]] = None,
    gta_path: Optional[str] = None,
    settings_path: Optional[Path] = None,
    backup_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    s_path = get_settings_xml_path(settings_path)
    s_path.parent.mkdir(parents=True, exist_ok=True)
    backup_name = _create_backup(s_path, backup_dir)

    current = _parse_settings_tree(s_path)
    video = current["video"]
    graphics = current["graphics"]

    if isinstance(video_updates, dict):
        for field in VIDEO_INT_FIELDS:
            if field in video_updates:
                video[field] = int(float(video_updates[field]))

    if isinstance(graphics_updates, dict):
        for field in GRAPHICS_INT_FIELDS:
            if field in graphics_updates:
                graphics[field] = int(float(graphics_updates[field]))
        for field in GRAPHICS_FLOAT_FIELDS:
            if field in graphics_updates:
                graphics[field] = float(graphics_updates[field])
        for field in GRAPHICS_BOOL_FIELDS:
            if field in graphics_updates:
                graphics[field] = _to_bool(graphics_updates[field])

    root = ET.Element("Settings")
    ver_el = ET.SubElement(root, "version")
    ver_el.set("value", str(current["version"]))

    cs_el = ET.SubElement(root, "configSource")
    cs_el.text = str(current["configSource"])

    gfx_el = ET.SubElement(root, "graphics")
    for field in GRAPHICS_INT_FIELDS:
        el = ET.SubElement(gfx_el, field)
        el.set("value", str(int(graphics[field])))
    for field in GRAPHICS_FLOAT_FIELDS:
        el = ET.SubElement(gfx_el, field)
        el.set("value", f"{float(graphics[field]):.6f}")
    for field in GRAPHICS_BOOL_FIELDS:
        el = ET.SubElement(gfx_el, field)
        el.set("value", "true" if graphics[field] else "false")

    vid_el = ET.SubElement(root, "video")
    for field in VIDEO_INT_FIELDS:
        el = ET.SubElement(vid_el, field)
        el.set("value", str(int(video[field])))

    gpu_el = ET.SubElement(root, "VideoCardDescription")
    gpu_el.text = str(current["gpu_name"])

    ET.indent(root, space="    ")
    xml_bytes = b'<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="utf-8") + b"\n"
    s_path.write_bytes(xml_bytes)

    saved_flags = read_commandline_flags(gta_path)
    if commandline_flags is not None:
        saved_flags = write_commandline_flags(commandline_flags, gta_path)

    return {
        "ok": True,
        "backup": backup_name,
        "settings_path": str(s_path),
        "video": video,
        "graphics": graphics,
        "commandline": saved_flags,
        "backups": list_backups(backup_dir),
    }


def apply_preset(
    preset_id: str,
    gta_path: Optional[str] = None,
    settings_path: Optional[Path] = None,
    backup_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    preset = GRAPHICS_PRESETS.get(preset_id)
    if not preset:
        raise KeyError(f"Пресет '{preset_id}' не найден.")
    result = save_settings(
        video_updates=preset.get("video"),
        graphics_updates=preset.get("graphics"),
        commandline_flags=None,
        gta_path=gta_path,
        settings_path=settings_path,
        backup_dir=backup_dir,
    )
    result["preset_id"] = preset_id
    result["preset_name"] = preset["name"]
    return result
