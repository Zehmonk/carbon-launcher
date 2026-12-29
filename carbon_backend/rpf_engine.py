"""Python wrapper for CarbonRpfTool.exe (native GTA V RPF7, OIV, and dlclist.xml engine).

Downloads the 7 required managed DLLs from CodeWalkerProjects' official GitHub Release
on demand into <data_dir>/tools/rpf/ (so no third-party DLLs are redistributed in git/exe).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from .gta_detector import DATA_DIR, get_bundle_root

CODEWALKER_ZIP_URL = (
    "https://github.com/crxhvrd/CodeWalkerProjects/releases/download/CodeWalker/CodeWalker-v1.0.0.zip"
)

REQUIRED_CW_DLLS = [
    "CodeWalker.Core.dll",
    "SharpDX.Mathematics.dll",
    "System.Buffers.dll",
    "System.Memory.dll",
    "System.Numerics.Vectors.dll",
    "System.Runtime.CompilerServices.Unsafe.dll",
    "System.Resources.Extensions.dll",
]


def get_rpf_lib_dir(data_dir: Optional[Path] = None) -> Path:
    root = Path(data_dir) if data_dir else DATA_DIR
    return root / "tools" / "rpf"


def get_rpf_tool_exe() -> Path:
    return get_bundle_root() / "assets" / "CarbonRpfTool.exe"


def ensure_codewalker_libs(data_dir: Optional[Path] = None) -> Path:
    lib_dir = get_rpf_lib_dir(data_dir)
    if all((lib_dir / name).is_file() for name in REQUIRED_CW_DLLS):
        return lib_dir

    # Also check shared default DATA_DIR when running sandboxed tests so we don't re-download 12MB
    if data_dir is not None:
        shared = get_rpf_lib_dir(None)
        if all((shared / name).is_file() for name in REQUIRED_CW_DLLS):
            lib_dir.mkdir(parents=True, exist_ok=True)
            for name in REQUIRED_CW_DLLS:
                shutil.copy2(shared / name, lib_dir / name)
            return lib_dir

    lib_dir.mkdir(parents=True, exist_ok=True)
    tmp_zip = lib_dir / "_cw_download.zip"
    req = urllib.request.Request(
        CODEWALKER_ZIP_URL,
        headers={"User-Agent": "CarbonLauncher/2.2"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp, tmp_zip.open("wb") as out:
        shutil.copyfileobj(resp, out)

    wanted = {n.lower(): n for n in REQUIRED_CW_DLLS}
    try:
        with zipfile.ZipFile(tmp_zip, "r") as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                fname = Path(info.filename.replace("\\", "/")).name
                canonical = wanted.get(fname.lower())
                if canonical:
                    with zf.open(info) as src, (lib_dir / canonical).open("wb") as dst:
                        shutil.copyfileobj(src, dst)
    finally:
        tmp_zip.unlink(missing_ok=True)

    missing = [n for n in REQUIRED_CW_DLLS if not (lib_dir / n).is_file()]
    if missing:
        raise RuntimeError(f"Не удалось извлечь библиотеки RPF7: {', '.join(missing)}")
    return lib_dir


def run_rpf_tool(
    args: List[str],
    data_dir: Optional[Path] = None,
    timeout: int = 300,
) -> Dict[str, Any]:
    exe = get_rpf_tool_exe()
    if not exe.is_file():
        raise FileNotFoundError(f"Утилита RPF не найдена: {exe}")

    lib_dir = ensure_codewalker_libs(data_dir)
    cmd = [str(exe), *args, "--lib", str(lib_dir)]
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    res = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        timeout=timeout,
        creationflags=creation_flags,
    )

    stdout = (res.stdout or "").strip()
    last_line = stdout.splitlines()[-1] if stdout else ""
    payload: Dict[str, Any] = {}
    if last_line:
        try:
            payload = json.loads(last_line)
        except json.JSONDecodeError:
            payload = {}

    if res.returncode != 0 or not payload.get("ok"):
        err = payload.get("error") or (res.stderr or stdout or f"Код выхода {res.returncode}")
        raise RuntimeError(f"Ошибка RPF7-движка: {err}")
    return payload


def rpf_add_dlc(gta_dir: Path | str, dlc_name: str, data_dir: Optional[Path] = None) -> Dict[str, Any]:
    return run_rpf_tool(["add-dlc", str(gta_dir), dlc_name], data_dir=data_dir)


def rpf_remove_dlc(gta_dir: Path | str, dlc_name: str, data_dir: Optional[Path] = None) -> Dict[str, Any]:
    return run_rpf_tool(["remove-dlc", str(gta_dir), dlc_name], data_dir=data_dir)


def rpf_list_dlc(gta_dir: Path | str, data_dir: Optional[Path] = None) -> List[str]:
    res = run_rpf_tool(["list-dlc", str(gta_dir)], data_dir=data_dir)
    return list(res.get("dlc_items", []))


def rpf_put_file(
    gta_dir: Path | str,
    rpf_rel_path: str,
    internal_path: str,
    source_file: Path | str,
    data_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    return run_rpf_tool(
        ["put-file", str(gta_dir), rpf_rel_path, internal_path, str(source_file)],
        data_dir=data_dir,
    )


def rpf_apply_map_dlc(
    gta_dir: Path | str,
    dlc_rpf_path: Path | str,
    data_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    return run_rpf_tool(
        ["apply-map-dlc", str(gta_dir), str(dlc_rpf_path)],
        data_dir=data_dir,
    )


def rpf_install_oiv(
    gta_dir: Path | str,
    oiv_path: Path | str,
    data_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    return run_rpf_tool(["install-oiv", str(gta_dir), str(oiv_path)], data_dir=data_dir)


def rpf_create_test_rpf(out_rpf_path: Path | str, data_dir: Optional[Path] = None) -> Dict[str, Any]:
    return run_rpf_tool(["create-test-rpf", str(out_rpf_path)], data_dir=data_dir)


def rpf_test_keys(gta_dir: Path | str, data_dir: Optional[Path] = None) -> Dict[str, Any]:
    return run_rpf_tool(["test-keys", str(gta_dir)], data_dir=data_dir)
