"""Carbon Launcher — Monochrome Black & White Windows Setup Wizard."""

from __future__ import annotations

import argparse
import ctypes
import lzma
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

try:
    import winreg
except ImportError:  # pragma: no cover
    winreg = None  # type: ignore

APP_NAME = "Carbon Launcher"
APP_VERSION = "2.1.0"
APP_EXE_NAME = "CarbonLauncher.exe"
PUBLISHER = "Carbon Studio"
UNINSTALL_REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\CarbonLauncher"


def get_bundle_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parent.parent / "build"


def get_default_install_dir() -> Path:
    local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    return Path(local_app) / "Programs" / APP_NAME


def _ps_escape(val: str) -> str:
    return val.replace("'", "''")


def create_shortcut(target_exe: Path, lnk_path: Path, icon_path: Path, work_dir: Path) -> None:
    lnk_path.parent.mkdir(parents=True, exist_ok=True)
    ps_script = (
        "$s = (New-Object -ComObject WScript.Shell).CreateShortcut('" + _ps_escape(str(lnk_path)) + "');"
        "$s.TargetPath = '" + _ps_escape(str(target_exe)) + "';"
        "$s.WorkingDirectory = '" + _ps_escape(str(work_dir)) + "';"
        "$s.IconLocation = '" + _ps_escape(str(icon_path)) + "';"
        "$s.Description = 'Carbon Launcher — GTA V Mod & Graphics Launcher';"
        "$s.Save();"
    )
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        check=True,
        creationflags=creation_flags,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def register_uninstall(install_dir: Path, exe_path: Path, icon_path: Path, uninstaller_path: Path) -> None:
    if winreg is None:
        return
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, UNINSTALL_REG_KEY) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, PUBLISHER)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, str(install_dir))
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, str(icon_path))
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'cmd.exe /c "{uninstaller_path}"')
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)


def write_uninstaller(install_dir: Path, desktop_lnk: Path | None, start_lnk: Path | None) -> Path:
    uninst = install_dir / "Uninstall.cmd"
    lines = [
        "@echo off",
        "title Carbon Launcher - Uninstall",
        "taskkill /IM CarbonLauncher.exe /F >nul 2>&1",
        f'reg delete "HKCU\\{UNINSTALL_REG_KEY}" /f >nul 2>&1',
    ]
    if desktop_lnk:
        lines.append(f'if exist "{desktop_lnk}" del /f /q "{desktop_lnk}" >nul 2>&1')
    if start_lnk:
        lines.append(f'if exist "{start_lnk}" del /f /q "{start_lnk}" >nul 2>&1')
        lines.append(f'rmdir /s /q "{start_lnk.parent}" >nul 2>&1')
    lines.extend([
        'set "DIR=%~dp0"',
        'start "" /min cmd /c "timeout /t 1 /nobreak >nul & rmdir /s /q ""%DIR%"""',
        "exit /b 0",
    ])
    uninst.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    return uninst


def perform_install(
    install_dir: Path,
    make_desktop_shortcut: bool = True,
    make_start_shortcut: bool = True,
    write_registry: bool = True,
    progress_cb=None,
) -> dict[str, str]:
    bundle = get_bundle_dir()
    payload = bundle / "payload.lzma"
    ico_src = bundle / "carbon.ico"
    if not payload.is_file():
        payload = Path(__file__).resolve().parent.parent / "build" / "payload.lzma"
    if not ico_src.is_file():
        ico_src = Path(__file__).resolve().parent.parent / "assets" / "carbon.ico"

    if not payload.is_file():
        raise FileNotFoundError(f"Не найден пакет установки: {payload}")

    def report(pct: float, msg: str) -> None:
        if progress_cb:
            progress_cb(pct, msg)

    report(8, "Создание каталога установки...")
    install_dir.mkdir(parents=True, exist_ok=True)

    exe_dest = install_dir / APP_EXE_NAME
    ico_dest = install_dir / "carbon.ico"

    total_size = payload.stat().st_size
    done_bytes = 0
    report(16, "Распаковка CarbonLauncher.exe...")
    with payload.open("rb") as raw_in, exe_dest.open("wb") as raw_out:
        decomp = lzma.LZMADecompressor()
        while True:
            chunk = raw_in.read(256 * 1024)
            if not chunk:
                break
            done_bytes += len(chunk)
            out = decomp.decompress(chunk)
            if out:
                raw_out.write(out)
            pct = 16 + (done_bytes / max(1, total_size)) * 62
            report(min(78, pct), f"Распаковка... {int(min(100, (done_bytes / max(1, total_size)) * 100))}%")

    report(82, "Установка иконки и деинсталлятора...")
    if ico_src.is_file():
        shutil.copy2(ico_src, ico_dest)

    desktop_lnk: Path | None = None
    start_lnk: Path | None = None

    if make_desktop_shortcut:
        report(87, "Создание ярлыка на Рабочем столе...")
        desktop_dir = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"
        desktop_lnk = desktop_dir / f"{APP_NAME}.lnk"
        create_shortcut(exe_dest, desktop_lnk, ico_dest if ico_dest.is_file() else exe_dest, install_dir)

    if make_start_shortcut:
        report(92, "Добавление в меню «Пуск»...")
        appdata = Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming")))
        start_lnk = appdata / "Microsoft" / "Windows" / "Start Menu" / "Programs" / APP_NAME / f"{APP_NAME}.lnk"
        create_shortcut(exe_dest, start_lnk, ico_dest if ico_dest.is_file() else exe_dest, install_dir)

    uninstaller = write_uninstaller(install_dir, desktop_lnk, start_lnk)

    if write_registry:
        report(97, "Регистрация в системе Windows...")
        register_uninstall(install_dir, exe_dest, ico_dest if ico_dest.is_file() else exe_dest, uninstaller)

    report(100, "Установка успешно завершена!")
    return {"exe": str(exe_dest), "icon": str(ico_dest), "uninstaller": str(uninstaller)}


def run_gui() -> None:
    import tkinter as tk
    from tkinter import filedialog, messagebox

    # High-DPI sharpness on Windows
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    root = tk.Tk()
    root.title(f"{APP_NAME} — Установка v{APP_VERSION}")
    root.geometry("640x472")
    root.resizable(False, False)
    root.configure(bg="#060608")

    # Apply monochrome Carbon icon if available
    bundle = get_bundle_dir()
    for ico_cand in (bundle / "carbon.ico", Path(__file__).resolve().parent.parent / "assets" / "carbon.ico"):
        if ico_cand.is_file():
            try:
                root.iconbitmap(str(ico_cand))
                break
            except Exception:
                pass

    # Center on screen
    root.update_idletasks()
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry(f"640x472+{(sw - 640) // 2}+{(sh - 472) // 2}")

    # Colors (Pure Monochrome Obsidian & Platinum)
    BG = "#060608"
    CARD = "#111115"
    BORDER = "#27272e"
    FG = "#fafafa"
    DIM = "#a1a1aa"
    WHITE = "#ffffff"
    BLACK = "#050507"

    # Header
    hdr = tk.Frame(root, bg=BG, padx=32, pady=24)
    hdr.pack(fill="x")

    emblem = tk.Canvas(hdr, width=48, height=48, bg=CARD, highlightthickness=1, highlightbackground="#3f3f46")
    emblem.pack(side="left", padx=(0, 16))
    emblem.create_oval(13, 13, 35, 35, outline=WHITE, width=3.2)
    emblem.create_rectangle(25, 19, 39, 29, fill=CARD, outline=CARD)

    title_box = tk.Frame(hdr, bg=BG)
    title_box.pack(side="left")
    tk.Label(title_box, text="CARBON LAUNCHER", font=("Segoe UI Variable Display", 17, "bold"), bg=BG, fg=FG).pack(anchor="w")
    tk.Label(title_box, text=f"УСТАНОВЩИК ДЛЯ GTA V  ·  v{APP_VERSION}", font=("Consolas", 9), bg=BG, fg=DIM).pack(anchor="w")

    tk.Frame(root, bg=BORDER, height=1).pack(fill="x", padx=32)

    # Content card
    card = tk.Frame(root, bg=CARD, padx=22, pady=20, highlightthickness=1, highlightbackground=BORDER)
    card.pack(fill="x", padx=32, pady=22)

    tk.Label(card, text="Папка установки", font=("Segoe UI", 10, "bold"), bg=CARD, fg=FG).pack(anchor="w")

    path_var = tk.StringVar(value=str(get_default_install_dir()))
    path_row = tk.Frame(card, bg=CARD)
    path_row.pack(fill="x", pady=(8, 16))

    entry = tk.Entry(
        path_row,
        textvariable=path_var,
        bg="#09090c",
        fg=FG,
        insertbackground=WHITE,
        relief="flat",
        font=("Segoe UI", 10),
        highlightthickness=1,
        highlightbackground="#32323a",
        highlightcolor=WHITE,
    )
    entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 10))

    def browse() -> None:
        chosen = filedialog.askdirectory(initialdir=path_var.get() or str(Path.home()))
        if chosen:
            path_var.set(str(Path(chosen) / APP_NAME if not chosen.lower().endswith("carbon launcher") else chosen))

    tk.Button(
        path_row,
        text="Обзор...",
        command=browse,
        bg="#1e1e24",
        fg=FG,
        activebackground="#2f2f38",
        activeforeground=WHITE,
        relief="flat",
        font=("Segoe UI", 9, "bold"),
        padx=14,
        pady=7,
        cursor="hand2",
    ).pack(side="right")

    desktop_var = tk.BooleanVar(value=True)
    start_var = tk.BooleanVar(value=True)
    launch_var = tk.BooleanVar(value=True)

    for text, var in (
        ("Создать ярлык на Рабочем столе", desktop_var),
        ("Добавить в меню «Пуск»", start_var),
        ("Запустить Carbon Launcher после установки", launch_var),
    ):
        tk.Checkbutton(
            card,
            text=text,
            variable=var,
            bg=CARD,
            fg=FG,
            selectcolor="#09090c",
            activebackground=CARD,
            activeforeground=WHITE,
            font=("Segoe UI", 10),
            cursor="hand2",
        ).pack(anchor="w", pady=3)

    # Progress bar canvas
    status_var = tk.StringVar(value="Готово к установке. Место на диске: ~65 МБ")
    tk.Label(root, textvariable=status_var, font=("Segoe UI", 9), bg=BG, fg=DIM).pack(anchor="w", padx=32, pady=(0, 6))

    p_canvas = tk.Canvas(root, height=8, bg="#18181d", highlightthickness=1, highlightbackground=BORDER)
    p_canvas.pack(fill="x", padx=32)
    p_fill = p_canvas.create_rectangle(0, 0, 0, 8, fill=WHITE, outline="")

    def set_progress(pct: float, msg: str) -> None:
        w = max(1, p_canvas.winfo_width())
        p_canvas.coords(p_fill, 0, 0, int(w * max(0, min(100, pct)) / 100), 8)
        status_var.set(msg)

    # Footer actions
    foot = tk.Frame(root, bg=BG, padx=32, pady=22)
    foot.pack(fill="x", side="bottom")

    btn_cancel = tk.Button(
        foot,
        text="Закрыть",
        command=root.destroy,
        bg="#141419",
        fg=DIM,
        activebackground="#22222a",
        activeforeground=WHITE,
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        padx=18,
        pady=10,
        cursor="hand2",
    )
    btn_cancel.pack(side="left")

    installed_exe: list[str] = []

    def on_install_click() -> None:
        if installed_exe:
            subprocess.Popen([installed_exe[0]], cwd=str(Path(installed_exe[0]).parent))
            root.destroy()
            return

        target = Path(path_var.get().strip())
        if not str(target):
            messagebox.showerror("Ошибка", "Укажите корректную папку установки.")
            return

        btn_install.config(state="disabled", text="Установка...")
        btn_cancel.config(state="disabled")

        def worker() -> None:
            try:
                res = perform_install(
                    target,
                    make_desktop_shortcut=desktop_var.get(),
                    make_start_shortcut=start_var.get(),
                    write_registry=True,
                    progress_cb=lambda pct, msg: root.after(0, set_progress, pct, msg),
                )
                installed_exe.append(res["exe"])

                def finish() -> None:
                    set_progress(100, f"Установлено в {target}")
                    btn_cancel.config(state="normal", text="Готово")
                    if launch_var.get():
                        subprocess.Popen([res["exe"]], cwd=str(target))
                        root.destroy()
                    else:
                        btn_install.config(state="normal", text="Запустить")

                root.after(0, finish)
            except Exception as exc:
                def fail() -> None:
                    btn_install.config(state="normal", text="Установить")
                    btn_cancel.config(state="normal")
                    status_var.set(f"Ошибка: {exc}")
                    messagebox.showerror("Ошибка установки", str(exc))

                root.after(0, fail)

        threading.Thread(target=worker, daemon=True).start()

    btn_install = tk.Button(
        foot,
        text="Установить",
        command=on_install_click,
        bg=WHITE,
        fg=BLACK,
        activebackground="#e4e4e7",
        activeforeground=BLACK,
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        padx=30,
        pady=10,
        cursor="hand2",
    )
    btn_install.pack(side="right")

    root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description=f"{APP_NAME} Setup Wizard")
    parser.add_argument("--silent", action="store_true", help="Run silently without GUI")
    parser.add_argument("--dir", type=str, default="", help="Custom install directory")
    parser.add_argument("--no-shortcuts", action="store_true", help="Skip creating Desktop/Start Menu shortcuts")
    parser.add_argument("--no-registry", action="store_true", help="Skip writing uninstall registry entry")
    parser.add_argument("--no-launch", action="store_true", help="Do not launch after silent install")
    args = parser.parse_args()

    if args.silent:
        target = Path(args.dir) if args.dir else get_default_install_dir()
        res = perform_install(
            target,
            make_desktop_shortcut=not args.no_shortcuts,
            make_start_shortcut=not args.no_shortcuts,
            write_registry=not args.no_registry,
        )
        if not args.no_launch:
            subprocess.Popen([res["exe"]], cwd=str(target))
        return

    run_gui()


if __name__ == "__main__":
    main()
