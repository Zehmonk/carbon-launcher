"""FastAPI application serving Carbon Launcher REST API and Liquid Glass web UI."""

from __future__ import annotations

import webbrowser
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import unquote

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import __app_name__, __version__
from .gta_detector import (
    detect_gta_path,
    get_bundle_root,
    get_settings_xml_path,
    get_system_status,
    launch_gta,
    open_folder,
    save_config,
)
from .gta5mods_client import (
    browse_gta5mods,
    get_gta5mod_detail,
    install_gta5mod,
)
from .mod_installer import (
    get_catalog_view,
    import_local_mod,
    install_mod,
    install_pack,
    read_shvdn_log,
    repair_all_mods,
    reset_mods_folder,
    set_safe_online_mode,
    toggle_mod,
    uninstall_mod,
)
from .settings_manager import (
    apply_preset,
    get_full_settings,
    restore_backup,
    save_settings,
)

WEB_DIR = get_bundle_root() / "web"
ASSETS_DIR = get_bundle_root() / "assets"

ALLOWED_EXTERNAL_URLS = {
    "http://www.dev-c.com/gtav/scripthookv/",
    "https://github.com/scripthookvdotnet/scripthookvdotnet-nightly/releases",
    "https://github.com/itsjustcurtis/MenyooSP/releases",
    "https://github.com/gta-chaos-mod/ChaosModV/releases",
    "https://github.com/ThirteenAG/Ultimate-ASI-Loader/releases",
}


class ConfigUpdate(BaseModel):
    gta_path: Optional[str] = None
    auto_nobattleye: Optional[bool] = None
    theme_intensity: Optional[str] = None


class LaunchRequest(BaseModel):
    mode: str = "story"


class FolderRequest(BaseModel):
    target: str = "gta"


class ToggleRequest(BaseModel):
    enabled: bool


class SafeOnlineRequest(BaseModel):
    safe_online: bool


class SettingsSaveRequest(BaseModel):
    video: Optional[Dict[str, Any]] = None
    graphics: Optional[Dict[str, Any]] = None
    commandline: Optional[List[str]] = None


class RestoreBackupRequest(BaseModel):
    filename: str


class OpenUrlRequest(BaseModel):
    url: str


class Gta5ModsInstallRequest(BaseModel):
    category: str
    slug: str
    title: str = ""
    image: str = ""


def create_app() -> FastAPI:
    app = FastAPI(title=__app_name__, version=__version__)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/status")
    def api_status() -> Dict[str, Any]:
        return get_system_status()

    @app.post("/api/config")
    def api_config(payload: ConfigUpdate) -> Dict[str, Any]:
        updates: Dict[str, Any] = {}
        if payload.gta_path is not None:
            candidate = payload.gta_path.strip()
            if candidate and not (Path(candidate) / "GTA5.exe").is_file():
                raise HTTPException(status_code=400, detail="В указанной папке не найден GTA5.exe")
            updates["gta_path"] = candidate
        if payload.auto_nobattleye is not None:
            updates["auto_nobattleye"] = payload.auto_nobattleye
        if payload.theme_intensity is not None:
            updates["theme_intensity"] = payload.theme_intensity
        save_config(updates)
        return {"ok": True, "status": get_system_status()}

    @app.post("/api/launch")
    def api_launch(payload: LaunchRequest) -> Dict[str, Any]:
        try:
            return launch_gta(None, mode=payload.mode)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/open-folder")
    def api_open_folder(payload: FolderRequest) -> Dict[str, Any]:
        gta_path = detect_gta_path()
        if payload.target == "settings":
            return open_folder(str(get_settings_xml_path().parent))
        if not gta_path:
            raise HTTPException(status_code=400, detail="Папка GTA V не найдена.")
        if payload.target == "scripts":
            return open_folder(str(Path(gta_path) / "scripts"))
        return open_folder(gta_path)

    @app.post("/api/open-url")
    def api_open_url(payload: OpenUrlRequest) -> Dict[str, Any]:
        u = payload.url.strip()
        allowed_prefixes = (
            "https://ru.gta5-mods.com/",
            "https://www.gta5-mods.com/",
        )
        if u not in ALLOWED_EXTERNAL_URLS and not u.startswith(allowed_prefixes):
            raise HTTPException(status_code=400, detail="Ссылка не входит в белый список.")
        webbrowser.open(u)
        return {"ok": True, "url": u}

    @app.get("/api/gta5mods/browse")
    def api_g5m_browse(
        category: str = "vehicles",
        sort: str = "most-downloaded",
        query: str = "",
        page: int = 1,
    ) -> Dict[str, Any]:
        try:
            return browse_gta5mods(category=category, sort=sort, query=query, page=page)
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"Не удалось загрузить каталог GTA5-Mods.ru: {exc}")

    @app.get("/api/gta5mods/detail")
    def api_g5m_detail(category: str = "vehicles", slug: str = "") -> Dict[str, Any]:
        if not slug:
            raise HTTPException(status_code=400, detail="Не указан slug мода.")
        try:
            return get_gta5mod_detail(category=category, slug=slug)
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"Ошибка загрузки описания мода: {exc}")

    @app.post("/api/gta5mods/install")
    def api_g5m_install(payload: Gta5ModsInstallRequest) -> Dict[str, Any]:
        try:
            res = install_gta5mod(
                category=payload.category,
                slug=payload.slug,
                title=payload.title,
                image=payload.image,
            )
            res["status"] = get_system_status()
            return res
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.get("/api/mods")
    def api_mods() -> Dict[str, Any]:
        return get_catalog_view()

    @app.post("/api/mods/{mod_id}/install")
    def api_install_mod(mod_id: str) -> Dict[str, Any]:
        try:
            res = install_mod(mod_id)
            res["status"] = get_system_status()
            return res
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/mods/{mod_id}/uninstall")
    def api_uninstall_mod(mod_id: str) -> Dict[str, Any]:
        try:
            res = uninstall_mod(mod_id)
            res["status"] = get_system_status()
            return res
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/mods/{mod_id}/toggle")
    def api_toggle_mod(mod_id: str, payload: ToggleRequest) -> Dict[str, Any]:
        try:
            res = toggle_mod(mod_id, payload.enabled)
            res["status"] = get_system_status()
            return res
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/packs/{pack_id}/install")
    def api_install_pack(pack_id: str) -> Dict[str, Any]:
        try:
            res = install_pack(pack_id)
            res["status"] = get_system_status()
            return res
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/mods/repair-all")
    def api_repair_all_mods() -> Dict[str, Any]:
        try:
            res = repair_all_mods()
            res["status"] = get_system_status()
            return res
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/mods/reset-mods")
    def api_reset_mods() -> Dict[str, Any]:
        try:
            res = reset_mods_folder()
            res["status"] = get_system_status()
            return res
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/mods/import")
    async def api_import_mod(request: Request) -> Dict[str, Any]:
        raw_filename = request.headers.get("X-Filename", "")
        filename = unquote(raw_filename).strip()
        if not filename:
            raise HTTPException(status_code=400, detail="Отсутствует имя файла (X-Filename).")
        body = await request.body()
        if not body:
            raise HTTPException(status_code=400, detail="Файл пуст.")
        if len(body) > 500 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Файл слишком большой (макс. 500 МБ).")
        try:
            res = import_local_mod(filename, body)
            res["status"] = get_system_status()
            return res
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/mode/safe-online")
    def api_safe_online(payload: SafeOnlineRequest) -> Dict[str, Any]:
        try:
            res = set_safe_online_mode(payload.safe_online)
            res["status"] = get_system_status()
            return res
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.get("/api/settings")
    def api_get_settings() -> Dict[str, Any]:
        return get_full_settings()

    @app.post("/api/settings/save")
    def api_save_settings(payload: SettingsSaveRequest) -> Dict[str, Any]:
        try:
            return save_settings(
                video_updates=payload.video,
                graphics_updates=payload.graphics,
                commandline_flags=payload.commandline,
            )
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/settings/preset/{preset_id}")
    def api_apply_preset(preset_id: str) -> Dict[str, Any]:
        try:
            res = apply_preset(preset_id)
            save_config({"last_preset": preset_id})
            return res
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/settings/restore")
    def api_restore_backup(payload: RestoreBackupRequest) -> Dict[str, Any]:
        try:
            return restore_backup(payload.filename)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.get("/api/logs/shvdn")
    def api_shvdn_log() -> Dict[str, Any]:
        return read_shvdn_log()

    @app.get("/favicon.ico", include_in_schema=False)
    def favicon() -> FileResponse:
        for candidate in (WEB_DIR / "favicon.ico", ASSETS_DIR / "carbon.ico"):
            if candidate.is_file():
                return FileResponse(str(candidate), media_type="image/x-icon")
        raise HTTPException(status_code=404, detail="favicon not found")

    if WEB_DIR.is_dir():
        app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")

    return app


app = create_app()
