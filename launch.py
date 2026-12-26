"""Desktop entrypoint for Carbon Launcher (PyInstaller-safe FastAPI + standalone app window)."""

from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

import uvicorn

from carbon_backend.app import app as fastapi_app
from carbon_backend.gta_detector import DATA_DIR


def _is_carbon_running(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/api/status", timeout=1.2) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                return isinstance(data, dict) and "gta_found" in data
    except Exception:
        return False
    return False


def _port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def wait_for_server(url: str, timeout: float = 15.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.15)
    return False


def find_chromium_app_browser() -> str | None:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


def main() -> None:
    multiprocessing.freeze_support()

    parser = argparse.ArgumentParser(description="Carbon Launcher for GTA V")
    parser.add_argument("--port", type=int, default=18755, help="Local HTTP port")
    parser.add_argument("--headless", action="store_true", help="Run server only without opening window")
    args = parser.parse_args()

    port = args.port
    url = f"http://127.0.0.1:{port}"

    if args.headless:
        uvicorn.run(fastapi_app, host="127.0.0.1", port=port, log_config=None)
        return

    already_running = _is_carbon_running(url)
    if not already_running:
        if _port_in_use(port):
            port = _pick_free_port()
            url = f"http://127.0.0.1:{port}"
        server_thread = threading.Thread(
            target=lambda: uvicorn.run(fastapi_app, host="127.0.0.1", port=port, log_config=None),
            daemon=True,
        )
        server_thread.start()
        if not wait_for_server(f"{url}/api/status", timeout=15.0):
            sys.exit(1)

    # 1. Prefer native pywebview (WebView2) if installed
    try:
        import webview  # type: ignore

        webview.create_window(
            "Carbon Launcher — GTA V",
            url=url,
            width=1420,
            height=900,
            min_size=(1060, 680),
            background_color="#030305",
        )
        webview.start()
        return
    except ImportError:
        pass

    # 2. Standalone frameless Chrome/Edge --app window
    browser_exe = find_chromium_app_browser()
    if browser_exe:
        profile_dir = DATA_DIR / "browser_app_profile"
        profile_dir.mkdir(parents=True, exist_ok=True)
        proc = subprocess.Popen([
            browser_exe,
            f"--app={url}",
            "--window-size=1420,900",
            f"--user-data-dir={profile_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
        ])
        try:
            proc.wait()
        except KeyboardInterrupt:
            proc.terminate()
        return

    # 3. Default browser fallback
    webbrowser.open(url)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
