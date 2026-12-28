"""One-click GTA V mod installer, manifest tracker, quarantine switcher, and local importer."""

from __future__ import annotations

import fnmatch
import io
import json
import re
import shutil
import urllib.error
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any, Dict, List, Optional

from .builtin_mods import BUILTIN_CS_MODS
from .gta_detector import DATA_DIR, detect_gta_path, load_config, save_config
from .mod_catalog import CATEGORIES, MOD_BY_ID, MOD_CATALOG, MOD_PACKS, PACK_BY_ID
from .mod_tutorials import get_mod_tutorial
from .rpf_engine import rpf_add_dlc, rpf_remove_dlc
from .settings_manager import add_commandline_flag, apply_preset, remove_commandline_flag

MANIFEST_PATH = DATA_DIR / "installed_manifest.json"
CACHE_DIR = DATA_DIR / "cache"
DISABLED_DIR = DATA_DIR / "disabled_mods"
QUARANTINE_DIR = DATA_DIR / "quarantine_online"
QUARANTINE_MANIFEST = DATA_DIR / "quarantine_manifest.json"

CORE_ONLINE_RISKY_FILES = [
    "ScriptHookV.dll",
    "dinput8.dll",
    "RageOpenV.asi",
    "OpenIV.asi",
    "HeapAdjuster.asi",
    "HeapAdjuster.ini",
    "PackfileLimitAdjuster.asi",
    "PackfileLimitAdjuster.ini",
    "ScriptHookVDotNet-Loader.asi",
    "ScriptHookVDotNet.asi",
    "ScriptHookVDotNet.dll",
    "ScriptHookVDotNet2.dll",
    "ScriptHookVDotNet3.dll",
    "ScriptHookVDotNet.ini",
    "Menyoo.asi",
    "ChaosMod.asi",
    "NativeTrainer.asi",
]


def _manifest_file(override: Optional[Path] = None) -> Path:
    return Path(override) if override else MANIFEST_PATH


def _resolve_paths(
    data_dir: Optional[Path] = None,
) -> tuple[Path, Path, Path, Path, Path]:
    root = Path(data_dir) if data_dir else DATA_DIR
    return (
        root / "installed_manifest.json",
        root / "cache",
        root / "disabled_mods",
        root / "quarantine_online",
        root / "quarantine_manifest.json",
    )


def load_manifest(data_dir: Optional[Path] = None) -> Dict[str, Any]:
    manifest_file, *_ = _resolve_paths(data_dir)
    if not manifest_file.is_file():
        return {}
    try:
        data = json.loads(manifest_file.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_manifest(manifest: Dict[str, Any], data_dir: Optional[Path] = None) -> None:
    manifest_file, *_ = _resolve_paths(data_dir)
    manifest_file.parent.mkdir(parents=True, exist_ok=True)
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def _safe_rel_path(rel: str) -> str:
    norm = rel.replace("\\", "/").lstrip("/")
    p = PurePosixPath(norm)
    if ".." in p.parts or p.is_absolute():
        raise ValueError(f"Небезопасный путь внутри архива: {rel}")
    return str(p)


def _safe_join(base: Path, rel: str) -> Path:
    clean_rel = _safe_rel_path(rel)
    target = (base / clean_rel).resolve()
    base_resolved = base.resolve()
    if target != base_resolved and base_resolved not in target.parents:
        raise ValueError(f"Попытка выхода за пределы папки GTA V: {rel}")
    return target


def _cleanup_empty_parents(path: Path, stop_at: Path) -> None:
    stop_resolved = stop_at.resolve()
    cur = path.parent.resolve()
    while cur != stop_resolved and stop_resolved in cur.parents:
        try:
            if any(cur.iterdir()):
                break
            cur.rmdir()
            cur = cur.parent
        except OSError:
            break


def _fetch_json(url: str, timeout: int = 20) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "CarbonLauncher/1.0 (GTA V Mod Manager)",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_file(url: str, dest: Path, timeout: int = 60) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "CarbonLauncher/1.0 (GTA V Mod Manager)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dest.write_bytes(resp.read())
    return dest


def _resolve_github_asset(mod: Dict[str, Any]) -> tuple[str, str, str]:
    repo = mod["github_repo"]
    pattern = mod["asset_pattern"]
    fallback = mod.get("fallback_url", "")
    tag = mod.get("version", "latest")

    try:
        data = _fetch_json(f"https://api.github.com/repos/{repo}/releases/latest", timeout=18)
        tag = data.get("tag_name") or tag
        for asset in data.get("assets", []):
            name = asset.get("name", "")
            if fnmatch.fnmatch(name.lower(), pattern.lower()):
                return asset["browser_download_url"], name, tag
    except Exception:
        pass

    # Try releases list (useful for nightly/prerelease repos)
    try:
        releases = _fetch_json(f"https://api.github.com/repos/{repo}/releases", timeout=18)
        if isinstance(releases, list):
            for rel in releases[:5]:
                rel_tag = rel.get("tag_name") or tag
                for asset in rel.get("assets", []):
                    name = asset.get("name", "")
                    if fnmatch.fnmatch(name.lower(), pattern.lower()):
                        return asset["browser_download_url"], name, rel_tag
    except Exception:
        pass

    if fallback:
        return fallback, Path(fallback).name, tag
    raise RuntimeError(f"Не удалось получить свежий релиз {repo} с GitHub. Проверьте интернет.")


def _extract_with_rules(zf: zipfile.ZipFile, rules: List[Dict[str, str]], gta_dir: Path) -> List[str]:
    installed_files: List[str] = []
    members = [m for m in zf.infolist() if not m.is_dir()]

    if rules == "auto" or not rules:
        return _auto_extract_zip(zf, gta_dir)

    for rule in rules:
        if "match_exact" in rule:
            want_rel = rule["match_exact"].replace("\\", "/").lstrip("/").lower()
            dest_rel = _safe_rel_path(rule["dest"])
            for info in members:
                norm_name = info.filename.replace("\\", "/").lstrip("/").lower()
                if norm_name == want_rel:
                    dest_path = _safe_join(gta_dir, dest_rel)
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info) as src, dest_path.open("wb") as out:
                        shutil.copyfileobj(src, out)
                    installed_files.append(dest_rel)
                    break

        elif "match_file" in rule:
            want = rule["match_file"].lower()
            dest_rel = _safe_rel_path(rule["dest"])
            for info in members:
                if PurePosixPath(info.filename.replace("\\", "/")).name.lower() == want:
                    dest_path = _safe_join(gta_dir, dest_rel)
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info) as src, dest_path.open("wb") as out:
                        shutil.copyfileobj(src, out)
                    installed_files.append(dest_rel)
                    break

        elif "match_path_contains" in rule:
            needle = rule["match_path_contains"].replace("\\", "/").lower()
            dest_rel = _safe_rel_path(rule["dest"])
            for info in members:
                norm_name = info.filename.replace("\\", "/").lower()
                if needle in norm_name:
                    dest_path = _safe_join(gta_dir, dest_rel)
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info) as src, dest_path.open("wb") as out:
                        shutil.copyfileobj(src, out)
                    installed_files.append(dest_rel)
                    break

        elif "match_dir" in rule:
            folder_name = rule["match_dir"].strip("/").lower()
            dest_root = _safe_rel_path(rule["dest"]).rstrip("/")
            for info in members:
                parts = PurePosixPath(info.filename.replace("\\", "/")).parts
                lower_parts = [p.lower() for p in parts]
                if folder_name in lower_parts:
                    idx = lower_parts.index(folder_name)
                    sub_parts = parts[idx + 1 :]
                    if not sub_parts:
                        continue
                    rel_out = _safe_rel_path(f"{dest_root}/{'/'.join(sub_parts)}")
                    dest_path = _safe_join(gta_dir, rel_out)
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info) as src, dest_path.open("wb") as out:
                        shutil.copyfileobj(src, out)
                    installed_files.append(rel_out)

    # Deduplicate while preserving order
    return list(dict.fromkeys(installed_files))


ROOT_DLL_NAMES = {
    "scripthookv.dll",
    "dinput8.dll",
    "scripthookvdotnet.dll",
    "scripthookvdotnet2.dll",
    "scripthookvdotnet3.dll",
    "dsound.dll",
    "xinput1_4.dll",
    "dxgi.dll",
    "d3d11.dll",
    "d3d9.dll",
    "d3dcompiler_47.dll",
}

SKIP_EXTENSIONS = {".pdb", ".md", ".txt", ".pdf", ".sln", ".csproj", ".cpp", ".h", ".c", ".gitignore"}
KNOWN_DATA_DIRS = {
    "menyoostuff", "chaosmod", "manualtransmission", "addonspawner", "handlingeditor",
    "rthandlingeditor", "lefixspeedo", "simplefuel", "slamit", "vehiclecontrol",
    "glowingbrakediscs", "inversepower", "dashhook", "playercompanion", "scripts",
    "dumpsterdiving", "euphorically", "bicyclecity", "gtavehiclepersistence",
}


def _auto_extract_zip(zf: zipfile.ZipFile, gta_dir: Path) -> List[str]:
    installed_files: List[str] = []
    members = [m for m in zf.infolist() if not m.is_dir()]
    for info in members:
        norm = info.filename.replace("\\", "/")
        pp = PurePosixPath(norm)
        fname = pp.name
        fl = fname.lower()
        ext = pp.suffix.lower()
        lower_parts = [p.lower() for p in pp.parts]

        if fl.startswith(".") or fl in ("readme.txt", "license", "license.txt", "changelog.txt"):
            continue
        if ext in (".pdb", ".sln", ".csproj", ".cpp", ".h"):
            continue

        rel: Optional[str] = None
        if fl.endswith(".asi"):
            rel = _safe_rel_path(fname)
        elif fl.endswith(".cs"):
            rel = _safe_rel_path(f"scripts/{fname}")
        elif fl in ROOT_DLL_NAMES:
            rel = _safe_rel_path(fname)
        elif "scripts" in lower_parts:
            idx = lower_parts.index("scripts")
            sub = pp.parts[idx + 1 :]
            if sub:
                rel = _safe_rel_path("scripts/" + "/".join(sub))
        else:
            for d in KNOWN_DATA_DIRS:
                if d in lower_parts and d != "scripts":
                    idx = lower_parts.index(d)
                    sub = pp.parts[idx + 1 :]
                    if sub:
                        rel = _safe_rel_path(f"{pp.parts[idx]}/" + "/".join(sub))
                    break
            if rel is None and fl.endswith(".dll"):
                rel = _safe_rel_path(f"scripts/{fname}")
            elif rel is None and fl.endswith(".ini") and len(pp.parts) <= 2:
                rel = _safe_rel_path(fname)

        if not rel:
            continue
        dest_path = _safe_join(gta_dir, rel)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with zf.open(info) as src, dest_path.open("wb") as out:
            shutil.copyfileobj(src, out)
        installed_files.append(rel)

    return list(dict.fromkeys(installed_files))


def get_catalog_view(data_dir: Optional[Path] = None, gta_path: Optional[str] = None) -> Dict[str, Any]:
    manifest = load_manifest(data_dir)
    resolved_gta = gta_path or detect_gta_path()
    gta_dir = Path(resolved_gta) if resolved_gta else None

    mods_out: List[Dict[str, Any]] = []
    for mod in MOD_CATALOG:
        m_id = mod["id"]
        entry = manifest.get(m_id)
        installed = entry is not None
        enabled = bool(entry.get("enabled", True)) if entry else False
        # Also detect externally placed core files
        external_present = False
        if not installed and gta_dir and gta_dir.is_dir():
            if m_id == "ultimate_asi_loader" and (gta_dir / "dinput8.dll").is_file():
                external_present = True
            elif m_id == "rage_openv" and ((gta_dir / "RageOpenV.asi").is_file() or (gta_dir / "OpenIV.asi").is_file()):
                external_present = True
            elif m_id == "heap_adjuster" and (gta_dir / "HeapAdjuster.asi").is_file():
                external_present = True
            elif m_id == "packfile_limit_adjuster" and (gta_dir / "PackfileLimitAdjuster.asi").is_file():
                external_present = True
            elif m_id == "shvdn3_nightly" and (
                (gta_dir / "ScriptHookVDotNet-Loader.asi").is_file()
                or (gta_dir / "ScriptHookVDotNet.asi").is_file()
            ):
                external_present = True
            elif m_id == "menyoo_2" and (gta_dir / "Menyoo.asi").is_file():
                external_present = True
            elif m_id == "chaos_mod_v" and (gta_dir / "ChaosMod.asi").is_file():
                external_present = True
        mods_out.append({
            **mod,
            "installed": installed or external_present,
            "managed": installed,
            "enabled": enabled if installed else external_present,
            "installed_version": entry.get("version", mod.get("version", "")) if entry else mod.get("version", ""),
            "installed_at": entry.get("installed_at", "") if entry else "",
            "file_count": len(entry.get("files", [])) if entry else 0,
            "files": entry.get("files", []) if entry else [],
            "tutorial": get_mod_tutorial(mod),
        })

    # Include user-imported custom mods in a separate list
    custom_mods: List[Dict[str, Any]] = []
    for m_id, entry in manifest.items():
        if m_id not in MOD_BY_ID:
            custom_mods.append({
                "id": m_id,
                "name": entry.get("name", m_id),
                "author": "Локальный импорт",
                "category": "core",
                "version": entry.get("version", "custom"),
                "hotkey": "—",
                "icon": "package",
                "accent": "#94a3b8",
                "tags": ["ИМПОРТ"],
                "requires": [],
                "short_desc": f"Импортированный мод ({len(entry.get('files', []))} файл.).",
                "features": [],
                "installed": True,
                "managed": True,
                "enabled": bool(entry.get("enabled", True)),
                "installed_at": entry.get("installed_at", ""),
                "file_count": len(entry.get("files", [])),
                "files": entry.get("files", []),
                "category_g5m": entry.get("category", ""),
                "slug": entry.get("slug", ""),
                "source_type": entry.get("source_type", "local_import"),
                "tutorial": get_mod_tutorial({
                    "id": m_id,
                    "hotkey": "—",
                    "features": [f"Установленные файлы: {len(entry.get('files', []))} шт."],
                }),
            })

    return {
        "categories": CATEGORIES,
        "mods": mods_out,
        "custom_mods": custom_mods,
        "packs": MOD_PACKS,
    }


def ensure_core_dependencies(
    needs: List[str],
    gta_path: Optional[str] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
    _skip_ids: Optional[set[str]] = None,
) -> tuple[List[str], List[str]]:
    """Automatically install missing core dependencies needed for a mod to actually work.

    Returns (auto_installed_names, warnings). Never fails hard on optional/external ScriptHookV.
    """
    resolved_gta = gta_path or detect_gta_path(config_path)
    if not resolved_gta:
        return [], ["Папка GTA V не найдена."]
    gta_dir = Path(resolved_gta)
    skip = set(_skip_ids or ())
    auto_installed: List[str] = []
    warnings: List[str] = []
    need_set = set(needs)

    def _try_install(dep_id: str, check_fn: Any) -> None:
        if dep_id in skip or check_fn():
            return
        try:
            install_mod(
                dep_id,
                gta_path=str(gta_dir),
                data_dir=data_dir,
                config_path=config_path,
                _skip_deps=True,
            )
            mod_name = MOD_BY_ID[dep_id]["name"] if dep_id in MOD_BY_ID else dep_id
            auto_installed.append(mod_name)
        except Exception as exc:
            warnings.append(f"Не удалось авто-установить {dep_id}: {exc}")

    if need_set & {"asi", "mods_folder", "shvdn"}:
        _try_install("ultimate_asi_loader", lambda: (gta_dir / "dinput8.dll").is_file())

    if "mods_folder" in need_set:
        _try_install(
            "rage_openv",
            lambda: (gta_dir / "RageOpenV.asi").is_file() or (gta_dir / "OpenIV.asi").is_file(),
        )
        _try_install("heap_adjuster", lambda: (gta_dir / "HeapAdjuster.asi").is_file())
        _try_install("packfile_limit_adjuster", lambda: (gta_dir / "PackfileLimitAdjuster.asi").is_file())

    if "shvdn" in need_set:
        _try_install(
            "shvdn3_nightly",
            lambda: (
                (gta_dir / "ScriptHookVDotNet-Loader.asi").is_file()
                or (gta_dir / "ScriptHookVDotNet.asi").is_file()
            ) and (gta_dir / "ScriptHookVDotNet3.dll").is_file(),
        )

    if ("scripthookv" in need_set or "shvdn" in need_set) and not (gta_dir / "ScriptHookV.dll").is_file():
        warnings.append(
            "Для запуска модов нужен ScriptHookV.dll — скачай с dev-c.com/gtav/scripthookv/ и перетащи ZIP в «Менеджер»."
        )

    return auto_installed, warnings


def install_mod(
    mod_id: str,
    gta_path: Optional[str] = None,
    settings_path: Optional[Path] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
    _skip_deps: bool = False,
) -> Dict[str, Any]:
    mod = MOD_BY_ID.get(mod_id)
    if not mod:
        raise KeyError(f"Мод '{mod_id}' не найден в каталоге.")

    resolved_gta = gta_path or detect_gta_path(config_path)
    if mod["source_type"] == "graphics_preset":
        preset_id = mod["preset_id"]
        bdir = (Path(data_dir) / "backups" / "settings") if data_dir else None
        res = apply_preset(preset_id, gta_path=resolved_gta, settings_path=settings_path, backup_dir=bdir)
        manifest = load_manifest(data_dir)
        manifest[mod_id] = {
            "id": mod_id,
            "name": mod["name"],
            "version": mod["version"],
            "source_type": "graphics_preset",
            "enabled": True,
            "installed_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "files": [],
        }
        save_manifest(manifest, data_dir)
        save_config({"last_preset": preset_id}, config_path)
        return {"ok": True, "mod_id": mod_id, "name": mod["name"], "message": f"Пресет «{mod['name']}» применён!", "preset": res}

    if not resolved_gta:
        raise FileNotFoundError("Папка GTA V не найдена. Укажите её в настройках лаунчера.")
    gta_dir = Path(resolved_gta)
    if not gta_dir.is_dir():
        raise FileNotFoundError(f"Папка не существует: {gta_dir}")

    _, cache_dir, _, _, _ = _resolve_paths(data_dir)
    installed_files: List[str] = []
    version = mod.get("version", "1.0")
    auto_installed: List[str] = []
    warnings: List[str] = []

    core_skip_ids = {"ultimate_asi_loader", "rage_openv", "heap_adjuster", "packfile_limit_adjuster", "shvdn3_nightly"}
    if not _skip_deps and mod_id not in core_skip_ids:
        reqs = set(mod.get("requires") or [])
        needs: List[str] = []
        if mod["source_type"] == "builtin_cs":
            needs = ["asi", "shvdn", "scripthookv"]
        elif mod["source_type"] == "github_release":
            if "shvdn3_nightly" in reqs:
                needs = ["asi", "shvdn", "scripthookv"]
            elif "scripthookv" in reqs:
                needs = ["asi", "scripthookv"]
            elif "ultimate_asi_loader" in reqs:
                needs = ["asi"]
        if needs:
            auto_installed, warnings = ensure_core_dependencies(
                needs, gta_path=str(gta_dir), data_dir=data_dir, config_path=config_path, _skip_ids={mod_id}
            )

    if mod["source_type"] == "builtin_cs":
        payload = BUILTIN_CS_MODS[mod_id]
        scripts_dir = gta_dir / "scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)
        rel_path = f"scripts/{payload['filename']}"
        target = _safe_join(gta_dir, rel_path)
        target.write_text(payload["source"], encoding="utf-8")
        installed_files = [rel_path]

    elif mod["source_type"] == "gta5mods_core":
        from .gta5mods_client import USER_AGENT, _resolve_direct_download
        g_cat = mod["g5m_category"]
        g_slug = mod["g5m_slug"]
        direct_url, asset_name, cj = _resolve_direct_download(g_cat, g_slug)
        safe_asset = re.sub(r"[^a-zA-Z0-9._-]", "_", asset_name)
        dl_path = cache_dir / f"{mod_id}_{safe_asset}"
        dl_path.parent.mkdir(parents=True, exist_ok=True)
        if not dl_path.is_file() or dl_path.stat().st_size < 100:
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
            opener.addheaders = [
                ("User-Agent", USER_AGENT),
                ("Referer", f"https://www.gta5-mods.com/ru/{g_cat}/{g_slug}"),
            ]
            with opener.open(direct_url, timeout=60) as resp, dl_path.open("wb") as out:
                shutil.copyfileobj(resp, out)
        with zipfile.ZipFile(dl_path, "r") as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                fname = PurePosixPath(info.filename.replace("\\", "/")).name
                fl = fname.lower()
                if fl.endswith((".asi", ".ini")) or fl in ROOT_DLL_NAMES:
                    rel = _safe_rel_path(fname)
                    dest = _safe_join(gta_dir, rel)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info) as src, dest.open("wb") as out:
                        shutil.copyfileobj(src, out)
                    installed_files.append(rel)
        installed_files = list(dict.fromkeys(installed_files))
        if not installed_files:
            raise RuntimeError(f"В архиве {asset_name} не найдены .asi/.ini файлы.")

    elif mod["source_type"] == "github_release":
        url, asset_name, tag = _resolve_github_asset(mod)
        version = tag
        safe_asset = re.sub(r"[^a-zA-Z0-9._-]", "_", asset_name)
        dl_path = cache_dir / f"{mod_id}_{re.sub(r'[^a-zA-Z0-9._-]', '_', tag)}_{safe_asset}"
        if not dl_path.is_file() or dl_path.stat().st_size < 100:
            _download_file(url, dl_path)
        lower_asset = asset_name.lower()
        if lower_asset.endswith(".zip"):
            with zipfile.ZipFile(dl_path, "r") as zf:
                installed_files = _extract_with_rules(zf, mod.get("extract_rules", "auto"), gta_dir)
        elif lower_asset.endswith(".asi"):
            rel = _safe_rel_path(Path(asset_name).name)
            dest = _safe_join(gta_dir, rel)
            shutil.copy2(dl_path, dest)
            installed_files = [rel]
        elif lower_asset.endswith(".cs"):
            rel = _safe_rel_path(f"scripts/{Path(asset_name).name}")
            dest = _safe_join(gta_dir, rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dl_path, dest)
            installed_files = [rel]
        elif lower_asset.endswith(".dll"):
            folder = "" if lower_asset in ROOT_DLL_NAMES else "scripts/"
            rel = _safe_rel_path(f"{folder}{Path(asset_name).name}")
            dest = _safe_join(gta_dir, rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dl_path, dest)
            installed_files = [rel]
        else:
            raise RuntimeError(f"Неподдерживаемый формат файла релиза: {asset_name}")
        if not installed_files:
            raise RuntimeError(f"Архив {asset_name} скачан, но нужные файлы не найдены внутри.")

    cfg = load_config(config_path)
    if cfg.get("auto_nobattleye", True) and mod["source_type"] in ("builtin_cs", "github_release", "gta5mods_core"):
        try:
            add_commandline_flag("-nobattleye", str(gta_dir))
        except OSError:
            pass

    manifest = load_manifest(data_dir)
    manifest[mod_id] = {
        "id": mod_id,
        "name": mod["name"],
        "version": version,
        "source_type": mod["source_type"],
        "enabled": True,
        "installed_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "files": installed_files,
    }
    save_manifest(manifest, data_dir)

    extra_msg = f" (авто-ядро: {', '.join(auto_installed)})" if auto_installed else ""
    return {
        "ok": True,
        "mod_id": mod_id,
        "name": mod["name"],
        "version": version,
        "files": installed_files,
        "auto_installed": auto_installed,
        "warnings": warnings,
        "message": f"«{mod['name']}» установлен ({len(installed_files)} файл.){extra_msg}",
    }


def uninstall_mod(
    mod_id: str,
    gta_path: Optional[str] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Dict[str, Any]:
    manifest = load_manifest(data_dir)
    entry = manifest.get(mod_id)
    if not entry:
        raise KeyError(f"Мод '{mod_id}' не установлен через Carbon Launcher.")

    resolved_gta = gta_path or detect_gta_path(config_path)
    gta_dir = Path(resolved_gta) if resolved_gta else None
    _, _, disabled_dir, _, _ = _resolve_paths(data_dir)

    other_refs = set()
    for other_id, other_entry in manifest.items():
        if other_id != mod_id and isinstance(other_entry, dict):
            for f in other_entry.get("files", []):
                other_refs.add(f.replace("\\", "/").lower())

    removed: List[str] = []
    warnings: List[str] = []
    if gta_dir and gta_dir.is_dir():
        for dlc in entry.get("dlc_items") or []:
            try:
                rpf_remove_dlc(gta_dir, dlc, data_dir=data_dir)
            except Exception as exc:
                warnings.append(f"Не удалось убрать {dlc} из dlclist.xml: {exc}")
        for rel in entry.get("files", []):
            norm = rel.replace("\\", "/").lower()
            if norm in other_refs:
                continue
            target = _safe_join(gta_dir, rel)
            if target.is_file():
                target.unlink()
                _cleanup_empty_parents(target, gta_dir)
                removed.append(rel)

    mod_disabled_dir = disabled_dir / re.sub(r"[^a-zA-Z0-9._-]", "_", mod_id)
    if mod_disabled_dir.is_dir():
        shutil.rmtree(mod_disabled_dir, ignore_errors=True)

    name = entry.get("name", mod_id)
    manifest.pop(mod_id, None)
    save_manifest(manifest, data_dir)

    return {
        "ok": True,
        "mod_id": mod_id,
        "removed": removed,
        "warnings": warnings,
        "message": f"«{name}» удалён.",
    }


def toggle_mod(
    mod_id: str,
    enabled: bool,
    gta_path: Optional[str] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Dict[str, Any]:
    manifest = load_manifest(data_dir)
    entry = manifest.get(mod_id)
    if not entry:
        raise KeyError(f"Мод '{mod_id}' не установлен.")
    if entry.get("source_type") == "graphics_preset":
        entry["enabled"] = bool(enabled)
        save_manifest(manifest, data_dir)
        return {"ok": True, "mod_id": mod_id, "enabled": bool(enabled), "message": "Статус пресета обновлён."}

    resolved_gta = gta_path or detect_gta_path(config_path)
    if not resolved_gta:
        raise FileNotFoundError("Папка GTA V не найдена.")
    gta_dir = Path(resolved_gta)
    _, _, disabled_dir, _, _ = _resolve_paths(data_dir)
    vault = disabled_dir / re.sub(r"[^a-zA-Z0-9._-]", "_", mod_id)

    current_enabled = bool(entry.get("enabled", True))
    if current_enabled == bool(enabled):
        return {"ok": True, "mod_id": mod_id, "enabled": bool(enabled), "message": "Без изменений."}

    if not enabled:
        vault.mkdir(parents=True, exist_ok=True)
        for dlc in entry.get("dlc_items") or []:
            try:
                rpf_remove_dlc(gta_dir, dlc, data_dir=data_dir)
            except Exception:
                pass
        for rel in entry.get("files", []):
            src = _safe_join(gta_dir, rel)
            if src.is_file():
                dst = _safe_join(vault, rel)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                _cleanup_empty_parents(src, gta_dir)
    else:
        for rel in entry.get("files", []):
            src = _safe_join(vault, rel)
            if src.is_file():
                dst = _safe_join(gta_dir, rel)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
        if vault.is_dir():
            shutil.rmtree(vault, ignore_errors=True)
        for dlc in entry.get("dlc_items") or []:
            try:
                rpf_add_dlc(gta_dir, dlc, data_dir=data_dir)
            except Exception:
                pass

    entry["enabled"] = bool(enabled)
    save_manifest(manifest, data_dir)
    state_label = "включён" if enabled else "отключён"
    return {
        "ok": True,
        "mod_id": mod_id,
        "enabled": bool(enabled),
        "message": f"«{entry.get('name', mod_id)}» {state_label}.",
    }


def set_safe_online_mode(
    safe_online: bool,
    gta_path: Optional[str] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Dict[str, Any]:
    resolved_gta = gta_path or detect_gta_path(config_path)
    if not resolved_gta:
        raise FileNotFoundError("Папка GTA V не найдена.")
    gta_dir = Path(resolved_gta)
    _, _, _, q_dir, q_manifest = _resolve_paths(data_dir)
    manifest = load_manifest(data_dir)

    if safe_online:
        q_dir.mkdir(parents=True, exist_ok=True)
        candidates: List[str] = []
        for entry in manifest.values():
            if isinstance(entry, dict) and entry.get("enabled", True):
                candidates.extend(entry.get("files", []))
        candidates.extend(CORE_ONLINE_RISKY_FILES)
        candidates = list(dict.fromkeys(candidates))

        moved: List[str] = []
        for rel in candidates:
            src = _safe_join(gta_dir, rel)
            if src.is_file():
                dst = _safe_join(q_dir, rel)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                _cleanup_empty_parents(src, gta_dir)
                moved.append(rel)

        existing_q = []
        if q_manifest.is_file():
            try:
                existing_q = json.loads(q_manifest.read_text(encoding="utf-8"))
            except Exception:
                existing_q = []
        combined = list(dict.fromkeys(list(existing_q) + moved))
        q_manifest.parent.mkdir(parents=True, exist_ok=True)
        q_manifest.write_text(json.dumps(combined, ensure_ascii=False, indent=2), encoding="utf-8")
        remove_commandline_flag("-nobattleye", str(gta_dir))
        save_config({"safe_online_mode": True}, config_path)
        return {
            "ok": True,
            "safe_online_mode": True,
            "moved_count": len(moved),
            "message": f"Чистый режим для Online включён! Спрятано файлов: {len(moved)}.",
        }

    # Restore from quarantine
    restored: List[str] = []
    if q_manifest.is_file():
        try:
            q_files = json.loads(q_manifest.read_text(encoding="utf-8"))
        except Exception:
            q_files = []
        for rel in q_files:
            src = _safe_join(q_dir, rel)
            if src.is_file():
                dst = _safe_join(gta_dir, rel)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                restored.append(rel)
        q_manifest.unlink(missing_ok=True)
    if q_dir.is_dir():
        shutil.rmtree(q_dir, ignore_errors=True)

    cfg = load_config(config_path)
    if cfg.get("auto_nobattleye", True):
        add_commandline_flag("-nobattleye", str(gta_dir))
    save_config({"safe_online_mode": False}, config_path)
    return {
        "ok": True,
        "safe_online_mode": False,
        "restored_count": len(restored),
        "message": f"Режим модов восстановлен! Возвращено файлов: {len(restored)}.",
    }


def install_pack(
    pack_id: str,
    gta_path: Optional[str] = None,
    settings_path: Optional[Path] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Dict[str, Any]:
    pack = PACK_BY_ID.get(pack_id)
    if not pack:
        raise KeyError(f"Сборка '{pack_id}' не найдена.")

    installed: List[str] = []
    skipped: List[str] = []
    errors: List[Dict[str, str]] = []
    manifest = load_manifest(data_dir)

    for m_id in pack["mod_ids"]:
        if m_id in manifest:
            skipped.append(m_id)
            continue
        try:
            install_mod(
                m_id,
                gta_path=gta_path,
                settings_path=settings_path,
                data_dir=data_dir,
                config_path=config_path,
            )
            installed.append(m_id)
        except Exception as exc:
            errors.append({"mod_id": m_id, "error": str(exc)})

    return {
        "ok": len(errors) == 0,
        "pack_id": pack_id,
        "pack_name": pack["name"],
        "installed": installed,
        "skipped": skipped,
        "errors": errors,
        "message": f"Сборка «{pack['name']}»: установлено {len(installed)}, уже было {len(skipped)}"
        + (f", ошибок {len(errors)}" if errors else ""),
    }


def import_local_mod(
    filename: str,
    content_bytes: bytes,
    gta_path: Optional[str] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Dict[str, Any]:
    resolved_gta = gta_path or detect_gta_path(config_path)
    if not resolved_gta:
        raise FileNotFoundError("Папка GTA V не найдена.")
    gta_dir = Path(resolved_gta)

    clean_name = Path(filename).name
    lower_name = clean_name.lower()
    stem = Path(clean_name).stem
    slug = re.sub(r"[^a-z0-9]+", "_", stem.lower()).strip("_") or "mod"
    mod_id = f"custom_{slug}"

    installed_files: List[str] = []
    dlc_items: List[str] = []
    rpf_targets: List[str] = []
    auto_installed: List[str] = []
    warnings: List[str] = []
    extra_msg = ""

    root_dll_names = ROOT_DLL_NAMES

    is_shv_zip = False
    if lower_name.endswith(".zip"):
        try:
            with zipfile.ZipFile(io.BytesIO(content_bytes), "r") as zf:
                names_lower = [PurePosixPath(m.filename.replace("\\", "/")).name.lower() for m in zf.infolist() if not m.is_dir()]
                is_shv_zip = "scripthookv.dll" in names_lower
        except zipfile.BadZipFile:
            is_shv_zip = False

    if lower_name.endswith(".cs"):
        rel = _safe_rel_path(f"scripts/{clean_name}")
        target = _safe_join(gta_dir, rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content_bytes)
        installed_files.append(rel)
        auto_installed, warnings = ensure_core_dependencies(["asi", "shvdn", "scripthookv"], str(gta_dir), data_dir, config_path)

    elif lower_name.endswith(".asi"):
        rel = _safe_rel_path(clean_name)
        target = _safe_join(gta_dir, rel)
        target.write_bytes(content_bytes)
        installed_files.append(rel)
        auto_installed, warnings = ensure_core_dependencies(["asi", "scripthookv"], str(gta_dir), data_dir, config_path)

    elif lower_name.endswith(".dll"):
        if lower_name in root_dll_names:
            rel = _safe_rel_path(clean_name)
        else:
            rel = _safe_rel_path(f"scripts/{clean_name}")
        target = _safe_join(gta_dir, rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content_bytes)
        installed_files.append(rel)

    elif is_shv_zip:
        with zipfile.ZipFile(io.BytesIO(content_bytes), "r") as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                fname = PurePosixPath(info.filename.replace("\\", "/")).name
                fl = fname.lower()
                if fl in ("scripthookv.dll", "dinput8.dll"):
                    rel = _safe_rel_path(fname)
                    dest_path = _safe_join(gta_dir, rel)
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info) as src, dest_path.open("wb") as out:
                        shutil.copyfileobj(src, out)
                    installed_files.append(rel)
        installed_files = list(dict.fromkeys(installed_files))

    elif lower_name.endswith((".zip", ".rar", ".7z", ".oiv", ".rpf")):
        import tempfile
        from .gta5mods_client import _extract_archive_to_staging, deploy_staged_mod
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            archive_file = tmp_path / clean_name
            archive_file.write_bytes(content_bytes)
            stage_dir = tmp_path / "stage"
            stage_dir.mkdir(parents=True, exist_ok=True)
            if lower_name.endswith((".oiv", ".rpf")):
                shutil.copy2(archive_file, stage_dir / clean_name)
            else:
                _extract_archive_to_staging(archive_file, stage_dir)
            (
                installed_files,
                dlc_items,
                rpf_targets,
                extra_msg,
                auto_installed,
                warnings,
            ) = deploy_staged_mod(
                stage_dir,
                slug,
                gta_dir,
                data_dir=data_dir,
                config_path=config_path,
            )
    else:
        raise ValueError("Поддерживаются файлы .zip, .rar, .7z, .oiv, .rpf, .asi, .cs и .dll.")

    if not installed_files and not rpf_targets and not dlc_items:
        raise ValueError("В файле не найдено подходящих компонентов мода.")

    cfg = load_config(config_path)
    if cfg.get("auto_nobattleye", True):
        try:
            add_commandline_flag("-nobattleye", str(gta_dir))
        except OSError:
            pass

    manifest = load_manifest(data_dir)
    manifest[mod_id] = {
        "id": mod_id,
        "name": stem,
        "version": "импорт",
        "source_type": "local_import",
        "enabled": True,
        "installed_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "files": installed_files,
        "dlc_items": dlc_items,
        "rpf_targets": rpf_targets,
    }
    save_manifest(manifest, data_dir)

    msg = f"Импортирован «{stem}»!" + (f" {extra_msg}" if extra_msg else f" ({len(installed_files)} файл.)")
    return {
        "ok": True,
        "mod_id": mod_id,
        "name": stem,
        "files": installed_files,
        "dlc_items": dlc_items,
        "rpf_targets": rpf_targets,
        "auto_installed": auto_installed,
        "warnings": warnings,
        "message": msg,
    }


def repair_all_mods(
    gta_path: Optional[str] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """One-click repair: install missing core, register all dlcpacks in dlclist.xml,
    and re-apply cached GTA5-Mods archives (.oiv, minimap.rpf, dlc.rpf) natively."""
    import tempfile
    from .gta5mods_client import _extract_archive_to_staging, deploy_staged_mod

    resolved_gta = gta_path or detect_gta_path(config_path)
    if not resolved_gta:
        raise FileNotFoundError("Папка GTA V не найдена.")
    gta_dir = Path(resolved_gta)
    if not gta_dir.is_dir():
        raise FileNotFoundError(f"Папка не существует: {gta_dir}")

    # 1. Ensure all core dependencies & -nobattleye
    auto_installed, warnings = ensure_core_dependencies(
        ["asi", "mods_folder", "shvdn", "scripthookv"],
        gta_path=str(gta_dir),
        data_dir=data_dir,
        config_path=config_path,
    )
    try:
        add_commandline_flag("-nobattleye", str(gta_dir))
    except OSError:
        pass

    # 2. Register every user dlcpacks/<name>/dlc.rpf in dlclist.xml
    registered_dlcs: List[str] = []
    dlcpacks_dir = gta_dir / "mods" / "update" / "x64" / "dlcpacks"
    if dlcpacks_dir.is_dir():
        for child in sorted(dlcpacks_dir.iterdir()):
            if child.is_dir() and (child / "dlc.rpf").is_file():
                try:
                    res = rpf_add_dlc(gta_dir, child.name, data_dir=data_dir)
                    if res.get("changed"):
                        registered_dlcs.append(child.name)
                except Exception as exc:
                    warnings.append(f"dlclist.xml ({child.name}): {exc}")

    # 3. Re-deploy cached GTA5-Mods archives that previously fell back or lacked RPF targets
    _, cache_dir, _, _, _ = _resolve_paths(data_dir)
    g5m_cache = cache_dir / "gta5mods"
    manifest = load_manifest(data_dir)
    repaired_mods: List[str] = []

    if g5m_cache.is_dir():
        for mod_id, entry in list(manifest.items()):
            if not isinstance(entry, dict) or entry.get("source_type") != "gta5mods":
                continue
            slug = entry.get("slug") or ""
            if not slug:
                continue
            name_low = (entry.get("name") or "").lower()
            if any(mark in name_low or mark in slug.lower() for mark in ("outdated", "устарел", "broken")):
                warnings.append(
                    f"Пропущен устаревший мод «{entry.get('name', mod_id)}» (OUTDATED — может вызвать чёрный экран в новой GTA V)."
                )
                continue
            files = entry.get("files") or []
            needs_repair = (
                any(f.startswith("_carbon_gta5mods/") for f in files)
                or (bool(entry.get("dlc_items")) and not entry.get("rpf_targets"))
            )
            if not needs_repair:
                continue
            matches = [p for p in g5m_cache.iterdir() if p.is_file() and p.name.startswith(f"{slug}_")]
            if not matches:
                continue
            archive_path = matches[0]
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    stage_dir = Path(tmp)
                    _extract_archive_to_staging(archive_path, stage_dir)
                    new_files, new_dlcs, new_rpf, _, dep_inst, dep_warn = deploy_staged_mod(
                        stage_dir,
                        slug,
                        gta_dir,
                        data_dir=data_dir,
                        config_path=config_path,
                    )
                auto_installed.extend(dep_inst)
                warnings.extend(dep_warn)
                # Remove old fallback folder if mod installed natively now
                if new_rpf or new_dlcs:
                    fb_dir = gta_dir / "_carbon_gta5mods" / re.sub(r"[^a-zA-Z0-9._-]", "_", slug)[:48]
                    if fb_dir.is_dir() and not any(f.startswith("_carbon_gta5mods/") for f in new_files):
                        shutil.rmtree(fb_dir, ignore_errors=True)
                entry["files"] = list(dict.fromkeys(new_files))
                entry["dlc_items"] = list(dict.fromkeys(list(entry.get("dlc_items") or []) + new_dlcs))
                entry["rpf_targets"] = list(dict.fromkeys(list(entry.get("rpf_targets") or []) + new_rpf))
                repaired_mods.append(entry.get("name", mod_id))
            except Exception as exc:
                warnings.append(f"Ремонт «{entry.get('name', mod_id)}»: {exc}")

    save_manifest(manifest, data_dir)
    # Deduplicate lists
    auto_installed = list(dict.fromkeys(auto_installed))
    warnings = list(dict.fromkeys(warnings))

    parts = []
    if auto_installed:
        parts.append(f"ядро: {', '.join(auto_installed)}")
    if registered_dlcs:
        parts.append(f"dlclist.xml: {', '.join(registered_dlcs)}")
    if repaired_mods:
        parts.append(f"переустановлено модов: {len(repaired_mods)}")
    summary = " · ".join(parts) if parts else "все моды и ядро уже настроены!"

    return {
        "ok": True,
        "auto_installed": auto_installed,
        "registered_dlcs": registered_dlcs,
        "repaired_mods": repaired_mods,
        "warnings": warnings,
        "message": f"Ремонт завершён — {summary}",
    }


def reset_mods_folder(
    gta_path: Optional[str] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Rebuild a clean mods/update/update.rpf from vanilla while keeping healthy user dlcpacks."""
    resolved_gta = gta_path or detect_gta_path(config_path)
    if not resolved_gta:
        raise FileNotFoundError("Папка GTA V не найдена.")
    gta_dir = Path(resolved_gta)
    mods_dir = gta_dir / "mods"
    if not mods_dir.is_dir():
        return {"ok": True, "removed": [], "re_registered": [], "message": "Папка mods/ уже чиста."}

    removed: List[str] = []
    warnings: List[str] = []

    for rel in ("update/update.rpf", "common.rpf", "x64a.rpf"):
        p = mods_dir / rel
        if p.is_file():
            p.unlink()
            removed.append(f"mods/{rel}")
    for rel_dir in ("x64", "update/x64/dlcpacks/mpheist4", "update/x64/dlcpacks/wov", "update/x64/dlcpacks/wov_expansion"):
        d = mods_dir / rel_dir
        if d.is_dir():
            shutil.rmtree(d, ignore_errors=True)
            removed.append(f"mods/{rel_dir}")

    # Clean outdated manifest entries
    manifest = load_manifest(data_dir)
    for mid in list(manifest.keys()):
        entry = manifest.get(mid)
        if not isinstance(entry, dict):
            continue
        nl = (entry.get("name") or "").lower()
        sl = (entry.get("slug") or "").lower()
        if any(mark in nl or mark in sl for mark in ("outdated", "устарел", "world-of-variety")):
            manifest.pop(mid, None)
    save_manifest(manifest, data_dir)

    # Re-register remaining healthy user dlcpacks
    re_registered: List[str] = []
    dlcpacks_dir = mods_dir / "update" / "x64" / "dlcpacks"
    if dlcpacks_dir.is_dir():
        for child in sorted(dlcpacks_dir.iterdir()):
            if child.is_dir() and (child / "dlc.rpf").is_file():
                try:
                    rpf_add_dlc(gta_dir, child.name, data_dir=data_dir)
                    re_registered.append(child.name)
                except Exception as exc:
                    warnings.append(f"dlclist.xml ({child.name}): {exc}")

    return {
        "ok": True,
        "removed": removed,
        "re_registered": re_registered,
        "warnings": warnings,
        "message": (
            f"Папка mods/ очищена! Восстановлен свежий update.rpf"
            + (f", оставлены моды: {', '.join(re_registered)}" if re_registered else "")
            + "."
        ),
    }


def read_shvdn_log(gta_path: Optional[str] = None, max_lines: int = 120) -> Dict[str, Any]:
    resolved = gta_path or detect_gta_path()
    if not resolved:
        return {"exists": False, "path": "", "lines": []}
    log_path = Path(resolved) / "ScriptHookVDotNet.log"
    if not log_path.is_file():
        return {"exists": False, "path": str(log_path), "lines": []}
    try:
        text = log_path.read_text(encoding="utf-8", errors="ignore")
        lines = text.splitlines()[-max_lines:]
        return {"exists": True, "path": str(log_path), "lines": lines}
    except OSError:
        return {"exists": False, "path": str(log_path), "lines": []}
