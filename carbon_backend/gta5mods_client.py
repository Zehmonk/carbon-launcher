"""Live ru.gta5-mods.com catalog client (80,000+ GTA V mods) and 1-click smart installer."""

from __future__ import annotations

import http.cookiejar
import re
import shutil
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from bs4 import BeautifulSoup

from .gta_detector import detect_gta_path, load_config
from .mod_installer import (
    ROOT_DLL_NAMES,
    _resolve_paths,
    _safe_join,
    _safe_rel_path,
    ensure_core_dependencies,
    load_manifest,
    save_manifest,
)
from .mod_tutorials import build_gta5mods_tutorial
from .rpf_engine import rpf_add_dlc, rpf_apply_map_dlc, rpf_install_oiv, rpf_put_file
from .settings_manager import add_commandline_flag

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"

G5M_CATEGORIES: List[Dict[str, str]] = [
    {"id": "vehicles", "name": "Транспорт и авто"},
    {"id": "scripts", "name": "Скрипты"},
    {"id": "weapons", "name": "Оружие"},
    {"id": "player", "name": "Персонажи и скины"},
    {"id": "maps", "name": "Карты и интерьеры"},
    {"id": "paintjobs", "name": "Покраски и винилы"},
    {"id": "misc", "name": "Графика и разное"},
    {"id": "tools", "name": "Инструменты"},
]

G5M_SORTS: List[Dict[str, str]] = [
    {"id": "most-downloaded", "name": "Топ загрузок"},
    {"id": "most-liked", "name": "Популярные"},
    {"id": "highest-rated", "name": "Лучший рейтинг"},
    {"id": "latest", "name": "Новые"},
    {"id": "featured", "name": "Рекомендованные"},
]

VALID_CAT_IDS = {c["id"] for c in G5M_CATEGORIES}
VALID_SORT_IDS = {s["id"] for s in G5M_SORTS}

_CACHE: Dict[str, Tuple[float, Any]] = {}
_CACHE_TTL = 300.0


def _cache_get(key: str) -> Any:
    hit = _CACHE.get(key)
    if hit and (time.time() - hit[0]) < _CACHE_TTL:
        return hit[1]
    return None


def _cache_set(key: str, val: Any) -> Any:
    if len(_CACHE) > 80:
        _CACHE.clear()
    _CACHE[key] = (time.time(), val)
    return val


def _fetch_html(url: str, timeout: int = 14) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.7",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def _clean_path(href: str) -> Tuple[str, str]:
    path = urllib.parse.urlparse(href).path.strip("/")
    parts = [p for p in path.split("/") if p]
    if parts and parts[0] == "ru":
        parts = parts[1:]
    if len(parts) >= 2:
        return parts[0], parts[1]
    return "misc", (parts[-1] if parts else "mod")


def parse_listing_html(html: str, installed_ids: Optional[set[str]] = None) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    installed_ids = installed_ids or set()
    items: List[Dict[str, Any]] = []

    for card in soup.select(".file-list-obj"):
        link = card.select_one("a.preview[href], .name a[href]")
        if not link:
            continue
        href = link.get("href", "")
        cat, slug = _clean_path(href)
        if not slug:
            continue

        name_el = card.select_one(".name a, .name")
        title = name_el.get_text(" ", strip=True) if name_el else (link.get("title") or slug)

        ver_el = card.select_one(".version")
        version = ver_el.get_text(" ", strip=True) if ver_el else "1.0"

        author_el = card.select_one(".bottom a")
        author = author_el.get_text(" ", strip=True) if author_el else "GTA5-Mods"

        img_el = card.select_one("img")
        image = ""
        if img_el:
            image = img_el.get("src") or img_el.get("data-src") or ""
            if image.startswith("//"):
                image = "https:" + image

        tags = [li.get_text(" ", strip=True) for li in card.select(".categories li") if li.get_text(strip=True)]

        rating = ""
        downloads = ""
        likes = ""
        for sp in card.select(".stats span"):
            t = (sp.get("title") or "").lower()
            txt = sp.get_text(" ", strip=True)
            if sp.select_one(".fa-star") or "star" in t or "рейтинг" in t:
                rating = txt
            elif sp.select_one(".fa-download") or "download" in t or "загруз" in t:
                downloads = txt
            elif sp.select_one(".fa-thumbs-up") or "like" in t or "лайк" in t:
                likes = txt

        mod_id = f"g5m_{re.sub(r'[^a-z0-9]+', '_', slug.lower()).strip('_')}"
        outdated = bool(re.search(r"outdated|устарел|deprecated|broken|не работает", title, re.IGNORECASE))
        items.append({
            "id": mod_id,
            "slug": slug,
            "category": cat,
            "title": title,
            "version": version,
            "author": author,
            "image": image,
            "tags": tags[:4],
            "rating": rating,
            "downloads": downloads,
            "likes": likes,
            "page_url": f"https://ru.gta5-mods.com/{cat}/{slug}",
            "installed": mod_id in installed_ids,
            "outdated": outdated,
        })

    return items


def browse_gta5mods(
    category: str = "vehicles",
    sort: str = "most-downloaded",
    query: str = "",
    page: int = 1,
    data_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    page = max(1, int(page or 1))
    cat = category if category in VALID_CAT_IDS else "vehicles"
    srt = sort if sort in VALID_SORT_IDS else "most-downloaded"
    q = (query or "").strip()

    if q:
        q_enc = urllib.parse.quote(q)
        url = (
            f"https://ru.gta5-mods.com/search/{q_enc}/{srt}/{page}"
            if page > 1
            else f"https://ru.gta5-mods.com/search/{q_enc}/{srt}"
        )
    else:
        url = (
            f"https://ru.gta5-mods.com/{cat}/{srt}/{page}"
            if page > 1
            else f"https://ru.gta5-mods.com/{cat}/{srt}"
        )

    cache_key = f"browse:{url}"
    cached = _cache_get(cache_key)
    if cached is None:
        html = _fetch_html(url)
        cached = parse_listing_html(html)
        _cache_set(cache_key, cached)

    manifest = load_manifest(data_dir)
    installed_ids = set(manifest.keys())
    items = [{**it, "installed": it["id"] in installed_ids} for it in cached]

    return {
        "items": items,
        "page": page,
        "category": cat,
        "sort": srt,
        "query": q,
        "has_next": len(items) >= 18,
        "categories": G5M_CATEGORIES,
        "sorts": G5M_SORTS,
    }


def get_gta5mod_detail(category: str, slug: str, data_dir: Optional[Path] = None) -> Dict[str, Any]:
    cat = re.sub(r"[^a-z0-9_-]", "", category.lower()) or "vehicles"
    clean_slug = re.sub(r"[^a-zA-Z0-9._-]", "", slug)
    url = f"https://ru.gta5-mods.com/{cat}/{clean_slug}"

    cache_key = f"detail:{url}"
    cached = _cache_get(cache_key)
    if cached is None:
        html = _fetch_html(url)
        soup = BeautifulSoup(html, "html.parser")

        title = clean_slug
        for h in soup.select("h1"):
            txt = h.get_text(" ", strip=True)
            if txt and "добро пожаловать" not in txt.lower() and "welcome" not in txt.lower():
                title = txt
                break

        desc_el = soup.select_one("#file-description, .file-description, [itemprop='description']")
        description = desc_el.get_text("\n", strip=True)[:2200] if desc_el else ""

        gallery: List[str] = []
        for img in soup.select("#file-media img, .carousel img, a.thumbnail img"):
            src = img.get("src") or img.get("data-src") or ""
            if src.startswith("//"):
                src = "https:" + src
            if src and "img.gta5-mods.com" in src and src not in gallery:
                gallery.append(src)

        tags: List[str] = []
        for a in soup.select(".file-tags a, a[href*='/tags/']"):
            t = a.get_text(" ", strip=True)
            if t and t not in tags and "рекомендуем" not in t.lower():
                tags.append(t)

        author_el = soup.select_one("#file-container a[href*='/users/'], .username a")
        author = author_el.get_text(" ", strip=True) if author_el else "GTA5-Mods"

        dl_btn = soup.select_one("a.btn-download[href]")
        cached = {
            "slug": clean_slug,
            "category": cat,
            "title": title,
            "author": author,
            "description": description,
            "gallery": gallery[:6],
            "tags": tags[:8],
            "page_url": url,
            "has_download": bool(dl_btn and dl_btn.get("href")),
        }
        _cache_set(cache_key, cached)

    mod_id = f"g5m_{re.sub(r'[^a-z0-9]+', '_', clean_slug.lower()).strip('_')}"
    manifest = load_manifest(data_dir)
    entry = manifest.get(mod_id)
    dlc_items = entry.get("dlc_items", []) if entry else []
    tutorial = build_gta5mods_tutorial(
        cat,
        cached.get("title", clean_slug),
        cached.get("description", ""),
        cached.get("tags", []),
        dlc_items,
    )
    return {
        **cached,
        "id": mod_id,
        "installed": entry is not None,
        "enabled": bool(entry.get("enabled", True)) if entry else False,
        "files": entry.get("files", []) if entry else [],
        "dlc_items": dlc_items,
        "tutorial": tutorial,
    }


def _resolve_direct_download(category: str, slug: str) -> Tuple[str, str, http.cookiejar.CookieJar]:
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    opener.addheaders = [
        ("User-Agent", USER_AGENT),
        ("Accept-Language", "ru-RU,ru;q=0.9,en;q=0.7"),
    ]

    mod_url = f"https://ru.gta5-mods.com/{category}/{slug}"
    resp1 = opener.open(mod_url, timeout=18)
    final_mod_url = resp1.geturl()
    html1 = resp1.read().decode("utf-8", errors="ignore")
    soup1 = BeautifulSoup(html1, "html.parser")

    dl_btn = soup1.select_one("a.btn-download[href]")
    if not dl_btn:
        raise RuntimeError("Кнопка загрузки на странице мода не найдена.")
    dl_href = dl_btn.get("href", "")
    dl_page_url = urllib.parse.urljoin(final_mod_url, dl_href) if dl_href.startswith("/") else dl_href

    req2 = urllib.request.Request(dl_page_url, headers={"Referer": final_mod_url})
    resp2 = opener.open(req2, timeout=18)
    html2 = resp2.read().decode("utf-8", errors="ignore")
    soup2 = BeautifulSoup(html2, "html.parser")

    direct_url = ""
    for a in soup2.select("a[href*='files.gta5-mods.com']"):
        direct_url = a.get("href", "")
        if direct_url:
            break

    if not direct_url:
        ext = soup2.select_one("a.btn-download[href]")
        if ext and ext.get("href", "").startswith("http") and "gta5-mods.com" not in ext.get("href", ""):
            direct_url = ext.get("href", "")

    if not direct_url:
        raise RuntimeError("Этот мод размещён на внешнем сайте — откройте страницу на GTA5-Mods.ru и перетащите архив в «Менеджер».")

    filename = urllib.parse.unquote(Path(urllib.parse.urlparse(direct_url).path).name) or f"{slug}.zip"
    return direct_url, filename, cj


def _extract_archive_to_staging(archive_path: Path, stage_dir: Path) -> None:
    lower = archive_path.name.lower()
    if lower.endswith((".zip", ".oiv")):
        with zipfile.ZipFile(archive_path, "r") as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                rel = _safe_rel_path(info.filename)
                out_path = _safe_join(stage_dir, rel)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info) as src, out_path.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
        return

    if lower.endswith((".rar", ".7z", ".tar", ".gz")):
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        res = subprocess.run(
            ["tar", "-xf", str(archive_path), "-C", str(stage_dir)],
            capture_output=True,
            text=True,
            creationflags=creation_flags,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Не удалось распаковать архив {archive_path.name}: {res.stderr.strip()}")
        return

    shutil.copy2(archive_path, stage_dir / archive_path.name)


IGNORED_DIR_MARKERS = (
    "backup",
    "old ver",
    "old_ver",
    "old version",
    "oldver",
    "uninstall",
    "optional",
    "options",
    "fivem",
    "server",
    "__macosx",
    "source",
    "src",
    "hotfix",
)

KNOWN_RPF_TARGETS: Dict[str, Tuple[str, str]] = {
    "minimap.rpf": ("x64e.rpf", r"levels\gta5\minimap.rpf"),
    "gameconfig.xml": (r"update\update.rpf", r"common\data\gameconfig.xml"),
    "visualsettings.dat": (r"update\update.rpf", r"common\data\visualsettings.dat"),
    "handling.meta": (r"update\update.rpf", r"common\data\handling.meta"),
}


def _is_ignored_subpath(rel_parts: Tuple[str, ...]) -> bool:
    for part in rel_parts[:-1]:
        pl = part.lower().strip()
        if any(marker in pl for marker in IGNORED_DIR_MARKERS):
            return True
    return False


def deploy_staged_mod(
    stage_dir: Path,
    slug: str,
    gta_dir: Path,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Tuple[List[str], List[str], List[str], str, List[str], List[str]]:
    installed_files: List[str] = []
    dlc_items: List[str] = []
    rpf_targets: List[str] = []
    warnings: List[str] = []
    needs_mods_loader = False
    needs_shvdn = False
    needs_asi = False

    all_files = [p for p in stage_dir.rglob("*") if p.is_file()]
    if not all_files:
        raise RuntimeError("Архив оказался пустым.")

    primary_files = [f for f in all_files if not _is_ignored_subpath(f.relative_to(stage_dir).parts)]
    candidate_files = primary_files if primary_files else all_files

    # 1. Native .oiv installer (OpenIV package format)
    oiv_files = sorted(
        [f for f in candidate_files if f.suffix.lower() == ".oiv"],
        key=lambda p: (len(p.relative_to(stage_dir).parts), p.name.lower()),
    )
    oiv_applied = 0
    for oiv in oiv_files:
        try:
            res = rpf_install_oiv(gta_dir, oiv, data_dir=data_dir)
            oiv_applied += int(res.get("applied", 0))
            for rp in res.get("touched_rpfs") or []:
                rpf_targets.append(f"oiv:{rp}")
            for dn in res.get("dlc_items") or []:
                dlc_items.append(dn)
            for w in res.get("warnings") or []:
                warnings.append(str(w))
            needs_mods_loader = True
        except Exception as exc:
            warnings.append(f"OIV {oiv.name}: {exc}")

    # 2. Add-On Vehicle / Map dlc.rpf packages + AUTO scaleform map injection or dlclist.xml registration
    dlc_rpfs = [f for f in candidate_files if f.name.lower() == "dlc.rpf"]
    for rpf in dlc_rpfs:
        # Detect satellite/colored map DLCs whose content.xml may be broken on newer GTA V
        # and inject minimap_*.ytd tiles directly into mods/update/update.rpf -> scaleform_generic.rpf
        try:
            map_res = rpf_apply_map_dlc(gta_dir, rpf, data_dir=data_dir)
            if map_res.get("is_map_dlc"):
                ytd_count = len(map_res.get("injected_ytds") or [])
                rpf_targets.append(f"scaleform_map:{ytd_count}_ytd")
                needs_mods_loader = True
                continue
        except Exception:
            pass

        parent_name = rpf.parent.name
        clean_dlc = re.sub(r"[^a-zA-Z0-9_-]", "", parent_name).lower()
        if not clean_dlc or clean_dlc in (
            "addon", "add-on", "add_on", "fivem", "replace", "sp", "singleplayer", "dlcpacks", "x64", "stage",
        ):
            clean_dlc = re.sub(r"[^a-z0-9_]", "", slug.lower())[:24] or "carbon_addon"
        rel = _safe_rel_path(f"mods/update/x64/dlcpacks/{clean_dlc}/dlc.rpf")
        dest = _safe_join(gta_dir, rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(rpf, dest)
        installed_files.append(rel)
        dlc_items.append(clean_dlc)
        needs_mods_loader = True
        try:
            rpf_add_dlc(gta_dir, clean_dlc, data_dir=data_dir)
            rpf_targets.append(f"dlclist:{clean_dlc}")
        except Exception as exc:
            warnings.append(f"dlclist.xml ({clean_dlc}): {exc}")

    # 3. Standalone known RPF / config targets (minimap.rpf, gameconfig.xml, etc.)
    dlc_parents = {rpf.parent.resolve() for rpf in dlc_rpfs}
    seen_targets: set[str] = set()
    for f in candidate_files:
        fl = f.name.lower()
        if fl not in KNOWN_RPF_TARGETS or fl in seen_targets:
            continue
        if f.parent.resolve() in dlc_parents:
            continue
        rpf_rel, internal_path = KNOWN_RPF_TARGETS[fl]
        try:
            rpf_put_file(gta_dir, rpf_rel, internal_path, f, data_dir=data_dir)
            rpf_targets.append(f"{rpf_rel}:{internal_path}")
            seen_targets.add(fl)
            needs_mods_loader = True
        except Exception as exc:
            warnings.append(f"{fl} -> {rpf_rel}: {exc}")

    # 4. Scripts / ASI / DLL / INI plugins
    for f in candidate_files:
        fl = f.name.lower()
        if fl == "dlc.rpf" or fl in KNOWN_RPF_TARGETS or fl.endswith((
            ".oiv", ".pdb", ".txt", ".md", ".jpg", ".png", ".jpeg", ".url", ".pdf", ".html",
        )):
            continue
        rel: Optional[str] = None
        if fl.endswith(".asi"):
            rel = _safe_rel_path(f.name)
            needs_asi = True
        elif fl.endswith(".cs"):
            rel = _safe_rel_path(f"scripts/{f.name}")
            needs_shvdn = True
        elif fl in ROOT_DLL_NAMES:
            rel = _safe_rel_path(f.name)
        elif fl.endswith(".dll"):
            rel = _safe_rel_path(f"scripts/{f.name}")
            needs_shvdn = True
        elif fl.endswith(".ini") and any(
            x.suffix.lower() in (".asi", ".cs", ".dll") for x in f.parent.iterdir() if x.is_file()
        ):
            has_asi = any(x.suffix.lower() == ".asi" for x in f.parent.iterdir() if x.is_file())
            rel = _safe_rel_path(f.name if has_asi else f"scripts/{f.name}")

        if rel:
            dest = _safe_join(gta_dir, rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            installed_files.append(rel)

    # 5. Auto-install missing core dependencies (RageOpenV, HeapAdjuster, PackfileLimitAdjuster, SHVDN3, ASI)
    dep_needs: List[str] = []
    if needs_mods_loader:
        dep_needs.append("mods_folder")
    if needs_shvdn:
        dep_needs.extend(["asi", "shvdn", "scripthookv"])
    elif needs_asi:
        dep_needs.extend(["asi", "scripthookv"])

    auto_installed: List[str] = []
    if dep_needs:
        auto_installed, dep_warnings = ensure_core_dependencies(
            dep_needs,
            gta_path=str(gta_dir),
            data_dir=data_dir,
            config_path=config_path,
        )
        warnings.extend(dep_warnings)

    # 6. Honest fallback only when nothing could be deployed automatically
    if not installed_files and not rpf_targets and not dlc_items:
        safe_slug = re.sub(r"[^a-zA-Z0-9._-]", "_", slug)[:48]
        for f in all_files:
            sub = f.relative_to(stage_dir).as_posix()
            rel = _safe_rel_path(f"_carbon_gta5mods/{safe_slug}/{sub}")
            dest = _safe_join(gta_dir, rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            installed_files.append(rel)
        mode_note = (
            f"Файлы распакованы в _carbon_gta5mods/{safe_slug}/ "
            "(сырые Replace-текстуры .ytf/.ytd требуют OpenIV)."
        )
    else:
        summary_bits: List[str] = []
        if oiv_applied:
            summary_bits.append(f".oiv применён ({oiv_applied} опер.)")
        if dlc_items:
            summary_bits.append(f"Add-On {', '.join(dict.fromkeys(dlc_items))} + dlclist.xml")
        injected = [t for t in rpf_targets if not t.startswith(("oiv:", "dlclist:"))]
        if injected:
            summary_bits.append(f"RPF: {len(injected)}")
        if installed_files:
            summary_bits.append(f"{len(installed_files)} файл.")
        if auto_installed:
            summary_bits.append(f"авто-ядро: {', '.join(auto_installed)}")
        mode_note = "Установлено полностью: " + ", ".join(summary_bits) + "!"

    return (
        list(dict.fromkeys(installed_files)),
        list(dict.fromkeys(dlc_items)),
        list(dict.fromkeys(rpf_targets)),
        mode_note,
        list(dict.fromkeys(auto_installed)),
        list(dict.fromkeys(warnings)),
    )


def install_gta5mod(
    category: str,
    slug: str,
    title: str = "",
    image: str = "",
    gta_path: Optional[str] = None,
    data_dir: Optional[Path] = None,
    config_path: Optional[Path] = None,
) -> Dict[str, Any]:
    resolved_gta = gta_path or detect_gta_path(config_path)
    if not resolved_gta:
        raise FileNotFoundError("Папка GTA V не найдена. Укажите путь в «Менеджере».")
    gta_dir = Path(resolved_gta)
    if not gta_dir.is_dir():
        raise FileNotFoundError(f"Папка не существует: {gta_dir}")

    cat = re.sub(r"[^a-z0-9_-]", "", category.lower()) or "vehicles"
    clean_slug = re.sub(r"[^a-zA-Z0-9._-]", "", slug)
    mod_id = f"g5m_{re.sub(r'[^a-z0-9]+', '_', clean_slug.lower()).strip('_')}"

    direct_url, filename, cj = _resolve_direct_download(cat, clean_slug)
    _, cache_dir, _, _, _ = _resolve_paths(data_dir)
    g5m_cache = cache_dir / "gta5mods"
    g5m_cache.mkdir(parents=True, exist_ok=True)
    safe_fn = re.sub(r"[^a-zA-Z0-9._-]", "_", filename)
    archive_path = g5m_cache / f"{clean_slug}_{safe_fn}"

    if not archive_path.is_file() or archive_path.stat().st_size < 100:
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        opener.addheaders = [
            ("User-Agent", USER_AGENT),
            ("Referer", f"https://www.gta5-mods.com/ru/{cat}/{clean_slug}"),
        ]
        with opener.open(direct_url, timeout=120) as resp, archive_path.open("wb") as out:
            shutil.copyfileobj(resp, out)

    with tempfile.TemporaryDirectory() as tmp:
        stage_dir = Path(tmp)
        _extract_archive_to_staging(archive_path, stage_dir)
        (
            installed_files,
            dlc_items,
            rpf_targets,
            mode_note,
            auto_installed,
            warnings,
        ) = deploy_staged_mod(
            stage_dir,
            clean_slug,
            gta_dir,
            data_dir=data_dir,
            config_path=config_path,
        )

    cfg = load_config(config_path)
    if cfg.get("auto_nobattleye", True):
        try:
            add_commandline_flag("-nobattleye", str(gta_dir))
        except OSError:
            pass

    manifest = load_manifest(data_dir)
    display_name = title.strip() or clean_slug
    if re.search(r"outdated|устарел|deprecated|broken|не работает", f"{display_name} {clean_slug}", re.IGNORECASE):
        warnings.insert(
            0,
            f"Внимание: «{display_name}» помечен как OUTDATED — старые .oiv/метаданные могут вызвать чёрный экран в новой GTA V! Если не запустится, нажми «Сбросить mods/» в Менеджере.",
        )
    manifest[mod_id] = {
        "id": mod_id,
        "name": display_name,
        "version": "GTA5-Mods",
        "source_type": "gta5mods",
        "category": cat,
        "slug": clean_slug,
        "image": image,
        "page_url": f"https://ru.gta5-mods.com/{cat}/{clean_slug}",
        "enabled": True,
        "installed_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "files": installed_files,
        "dlc_items": dlc_items,
        "rpf_targets": rpf_targets,
    }
    save_manifest(manifest, data_dir)

    return {
        "ok": True,
        "mod_id": mod_id,
        "name": display_name,
        "files": installed_files,
        "dlc_items": dlc_items,
        "rpf_targets": rpf_targets,
        "auto_installed": auto_installed,
        "warnings": warnings,
        "message": f"«{display_name}» — {mode_note}",
    }
