"""Automated release builder for Carbon Launcher (.exe + Setup.exe)."""

from __future__ import annotations

import lzma
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / ".venv_build"
VENV_PYTHON = VENV_DIR / "Scripts" / "python.exe"
VENV_PYINSTALLER = VENV_DIR / "Scripts" / "pyinstaller.exe"
DIST_DIR = ROOT / "dist"
BUILD_DIR = ROOT / "build"

BUILD_DEPS = [
    "fastapi>=0.115.0",
    "uvicorn>=0.32.0",
    "pydantic>=2.0.0",
    "psutil>=6.0.0",
    "beautifulsoup4>=4.12.0",
    "pyinstaller>=6.10.0",
]


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print(f"[build] > {' '.join(cmd)}")
    subprocess.run(cmd, cwd=str(cwd or ROOT), check=True)


def ensure_build_venv() -> None:
    if not VENV_PYTHON.is_file():
        print("[build] Creating isolated build virtualenv (.venv_build)...")
        run([sys.executable, "-m", "venv", str(VENV_DIR)])
    if not VENV_PYINSTALLER.is_file():
        print("[build] Installing minimal runtime + PyInstaller dependencies...")
        run([str(VENV_PYTHON), "-m", "pip", "install", "--upgrade", "pip"])
        run([str(VENV_PYTHON), "-m", "pip", "install", *BUILD_DEPS])
    else:
        run([str(VENV_PYTHON), "-m", "pip", "install", "-q", "beautifulsoup4>=4.12.0"])


def build_icons() -> None:
    print("[build] Generating monochrome Carbon Launcher icons...")
    run([sys.executable, str(ROOT / "assets" / "generate_icon.py")])


def build_rpf_tool() -> Path:
    exe = ROOT / "assets" / "CarbonRpfTool.exe"
    if exe.is_file():
        return exe
    csc = Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe")
    ns = Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\netstandard.dll")
    sys.path.insert(0, str(ROOT))
    from carbon_backend.rpf_engine import ensure_codewalker_libs
    lib_dir = ensure_codewalker_libs()
    print("[build] Compiling CarbonRpfTool.exe...")
    run([
        str(csc), "/nologo", "/target:exe", "/optimize+", "/platform:x64",
        f"/out:{exe}",
        f"/r:{ns}",
        f"/r:{lib_dir / 'CodeWalker.Core.dll'}",
        "/r:System.IO.Compression.dll",
        "/r:System.IO.Compression.FileSystem.dll",
        "/r:System.Xml.dll",
        "/r:System.Web.Extensions.dll",
        str(ROOT / "tools" / "CarbonRpfTool.cs"),
    ])
    return exe


def build_portable_exe() -> Path:
    print("[build] Compiling CarbonLauncher.exe...")
    run([
        str(VENV_PYINSTALLER),
        "--noconfirm",
        "--clean",
        "--onefile",
        "--noconsole",
        "--name", "CarbonLauncher",
        "--icon", str(ROOT / "assets" / "carbon.ico"),
        "--add-data", f"{ROOT / 'web'};web",
        "--add-data", f"{ROOT / 'assets' / 'carbon.ico'};assets",
        "--add-data", f"{ROOT / 'assets' / 'CarbonRpfTool.exe'};assets",
        "--hidden-import", "uvicorn.logging",
        "--hidden-import", "uvicorn.loops.auto",
        "--hidden-import", "uvicorn.protocols.http.auto",
        "--hidden-import", "uvicorn.protocols.websockets.auto",
        "--hidden-import", "uvicorn.lifespan.on",
        "--hidden-import", "bs4",
        "--distpath", str(DIST_DIR),
        "--workpath", str(BUILD_DIR / "app_work"),
        "--specpath", str(BUILD_DIR),
        str(ROOT / "launch.py"),
    ])
    exe = DIST_DIR / "CarbonLauncher.exe"
    if not exe.is_file():
        raise FileNotFoundError(f"Expected {exe} was not created.")
    return exe


def compress_payload(exe_path: Path) -> Path:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    payload = BUILD_DIR / "payload.lzma"
    print(f"[build] Compressing {exe_path.name} -> {payload.name} (LZMA preset=6)...")
    data = exe_path.read_bytes()
    compressed = lzma.compress(data, preset=6)
    payload.write_bytes(compressed)
    print(f"[build] Raw: {len(data) / 1048576:.2f} MB | LZMA: {len(compressed) / 1048576:.2f} MB")
    return payload


def build_setup_exe(payload: Path) -> Path:
    print("[build] Compiling CarbonLauncher-Setup.exe...")
    run([
        str(VENV_PYINSTALLER),
        "--noconfirm",
        "--clean",
        "--onefile",
        "--noconsole",
        "--name", "CarbonLauncher-Setup",
        "--icon", str(ROOT / "assets" / "carbon.ico"),
        "--add-data", f"{payload};.",
        "--add-data", f"{ROOT / 'assets' / 'carbon.ico'};.",
        "--distpath", str(DIST_DIR),
        "--workpath", str(BUILD_DIR / "setup_work"),
        "--specpath", str(BUILD_DIR),
        str(ROOT / "installer" / "setup_wizard.py"),
    ])
    setup = DIST_DIR / "CarbonLauncher-Setup.exe"
    if not setup.is_file():
        raise FileNotFoundError(f"Expected {setup} was not created.")
    return setup


def main() -> None:
    build_icons()
    build_rpf_tool()
    ensure_build_venv()
    exe = build_portable_exe()
    payload = compress_payload(exe)
    setup = build_setup_exe(payload)
    print("\n=== BUILD COMPLETE ===")
    print(f"Portable EXE : {exe} ({exe.stat().st_size / 1048576:.2f} MB)")
    print(f"Setup Wizard : {setup} ({setup.stat().st_size / 1048576:.2f} MB)")


if __name__ == "__main__":
    main()
