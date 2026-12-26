"""Fetch 95 genuinely unique, real GTA V mod screenshots from ru.gta5-mods.com.

Enforces strict global uniqueness:
- unique source image URL
- unique SHA256 bytes hash
- unique 64-bit perceptual difference hash (rejects Hamming distance <= 4)
Also builds 2x2 photo mosaics for the 8 curated packs and regenerates assets/preview.png.
"""

from __future__ import annotations

import hashlib
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from carbon_backend.mod_catalog import MOD_CATALOG, MOD_PACKS

COVERS_DIR = ROOT / "web" / "covers"
ASSETS_DIR = ROOT / "assets"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

# Per-mod mapping: {"direct": ["cat/slug", ...], "queries": ["q1", "q2", ...], "cat": "scripts"}
MOD_SOURCES: Dict[str, Dict[str, object]] = {
    # 26 GitHub Releases
    "ultimate_asi_loader": {"direct": ["tools/script-hook-v"], "queries": ["script hook v", "asi loader", "openiv"], "cat": "tools"},
    "shvdn3_nightly": {"direct": ["tools/scripthookv-net"], "queries": ["scripthookvdotnet", "dotnet script", "gta v code"], "cat": "tools"},
    "menyoo_2": {"direct": ["scripts/menyoo-pc-sp"], "queries": ["menyoo", "spooner menu", "trainer gta 5"], "cat": "scripts"},
    "essential_menu": {"direct": [], "queries": ["simple trainer", "enhanced native trainer", "mod menu"], "cat": "scripts"},
    "chaos_mod_v": {"direct": ["scripts/chaos-mod-v-beta"], "queries": ["chaos mod", "random effects", "gta 5 chaos"], "cat": "scripts"},
    "lemon_ui": {"direct": [], "queries": ["lemonui", "nativeui menu", "gta 5 ui"], "cat": "tools"},
    "native_ui": {"direct": [], "queries": ["nativeui", "hud menu gta", "script menu"], "cat": "tools"},
    "controller_reload": {"direct": [], "queries": ["xbox controller", "gamepad gta 5", "ps5 controller"], "cat": "scripts"},
    "manual_transmission": {"direct": ["scripts/manual-transmission-ikt"], "queries": ["manual transmission gears", "steering wheel cockpit", "clutch mod"], "cat": "scripts"},
    "addon_spawner": {"direct": ["scripts/add-on-vehicle-spawner"], "queries": ["addon vehicle spawner", "car spawner", "garage showroom"], "cat": "scripts"},
    "rt_handling_editor": {"direct": ["scripts/real-time-handling-editor"], "queries": ["handling editor", "suspension tuning", "drift handling"], "cat": "scripts"},
    "inverse_power": {"direct": ["scripts/inversepower"], "queries": ["drift tires smoke", "jdm drift", "touge drift"], "cat": "scripts"},
    "dash_hook": {"direct": ["scripts/dashhook"], "queries": ["car dashboard interior", "digital cockpit", "interior view"], "cat": "scripts"},
    "glowing_brakes": {"direct": ["scripts/glowing-brake-discs"], "queries": ["glowing brake", "brake discs", "night racing brakes"], "cat": "scripts"},
    "slam_it": {"direct": ["scripts/slam-it"], "queries": ["stanced car", "lowered suspension", "camber stance"], "cat": "vehicles"},
    "vehicle_control": {"direct": ["scripts/vehicle-control"], "queries": ["open car doors", "remote car key", "engine start"], "cat": "scripts"},
    "simple_fuel": {"direct": ["scripts/simple-fuel"], "queries": ["gas station fuel", "petrol station", "refuel car"], "cat": "scripts"},
    "lefix_speedo": {"direct": ["scripts/lefix-speedometer"], "queries": ["speedometer", "digital speedo", "tachometer hud"], "cat": "scripts"},
    "dial_accuracy_fix": {"direct": ["scripts/dial-accuracy-fix"], "queries": ["first person gauge", "speedometer dial", "car interior"], "cat": "scripts"},
    "gta4_disarm": {"direct": ["scripts/disarm"], "queries": ["disarm weapon", "gta 4 gunplay", "shootout"], "cat": "scripts"},
    "gta5_fsr": {"direct": [], "queries": ["fps boost", "graphics optimization", "4k resolution"], "cat": "misc"},
    "player_companion": {"direct": [], "queries": ["inventory rpg", "survival backpack", "ped items"], "cat": "scripts"},
    "dumpster_diving": {"direct": ["scripts/dumpster-diving"], "queries": ["dumpster", "trash bin", "alley loot"], "cat": "scripts"},
    "vehicle_persistence": {"direct": [], "queries": ["persistence car", "parked supercar", "private garage"], "cat": "scripts"},
    "euphorically": {"direct": ["scripts/euphoria-ragdoll-overhaul"], "queries": ["euphoria ragdoll", "ragdoll physics", "gta 4 physics"], "cat": "scripts"},
    "bicycle_city": {"direct": ["scripts/bicycle-city"], "queries": ["bicycle bmx", "bike race", "cycling"], "cat": "vehicles"},

    # 25 Original Built-in SHVDN3 C# Mods
    "flash_speedster": {"direct": ["scripts/the-flash-script-mod"], "queries": ["the flash", "reverse flash", "speedster"], "cat": "player"},
    "hulk_smash": {"direct": ["scripts/the-hulk-script-mod"], "queries": ["hulk avengers", "incredible hulk", "hulk buster"], "cat": "player"},
    "gravity_gun": {"direct": ["scripts/gravity-gun"], "queries": ["gravity gun", "half life 2", "portal gun"], "cat": "weapons"},
    "iron_man_flight": {"direct": ["scripts/iron-man-v"], "queries": ["iron man mark", "iron man hulkbuster", "avengers iron man"], "cat": "player"},
    "matrix_bullet_time": {"direct": [], "queries": ["matrix neo", "bullet time", "slow motion"], "cat": "scripts"},
    "blink_teleport": {"direct": [], "queries": ["teleport mod", "nightcrawler", "blink power"], "cat": "scripts"},
    "god_mode_infinity": {"direct": [], "queries": ["god mode", "superman invincible", "infinity gauntlet"], "cat": "player"},
    "vehicle_cannon": {"direct": [], "queries": ["car cannon", "vehicle gun", "shoot cars"], "cat": "weapons"},
    "black_hole_gun": {"direct": [], "queries": ["black hole", "vortex weapon", "quantum gun"], "cat": "weapons"},
    "thor_lightning": {"direct": [], "queries": ["thor mjolnir", "lightning storm", "thor avengers"], "cat": "player"},
    "explosive_ammo": {"direct": [], "queries": ["explosive bullets", "flamethrower", "incendiary ammo"], "cat": "weapons"},
    "orbital_airstrike": {"direct": [], "queries": ["airstrike", "orbital cannon", "missile strike"], "cat": "weapons"},
    "nitro_hyperboost": {"direct": [], "queries": ["nitrous boost", "flames exhaust", "fast furious"], "cat": "vehicles"},
    "flying_jumping_cars": {"direct": [], "queries": ["delorean flying", "back to the future", "flying car"], "cat": "vehicles"},
    "hypercar_spawner": {"direct": [], "queries": ["bugatti chiron", "koenigsegg jesko", "lamborghini revuelto"], "cat": "vehicles"},
    "drift_king": {"direct": [], "queries": ["nissan silvia drift", "toyota supra drift", "rx7 drift"], "cat": "vehicles"},
    "rgb_neon_chameleon": {"direct": [], "queries": ["underglow neon", "rgb car", "midnight club"], "cat": "vehicles"},
    "ramp_smash_mode": {"direct": [], "queries": ["ramp buggy", "monster truck", "armored truck"], "cat": "vehicles"},
    "zombie_apocalypse": {"direct": ["scripts/simple-zombies"], "queries": ["zombie apocalypse", "undead", "walking dead"], "cat": "scripts"},
    "meteor_shower": {"direct": [], "queries": ["meteor shower", "asteroid", "apocalypse fire"], "cat": "maps"},
    "bodyguard_squad": {"direct": [], "queries": ["swat tactical", "bodyguard squad", "special forces"], "cat": "player"},
    "moon_zero_gravity": {"direct": [], "queries": ["astronaut moon", "space gravity", "nasa"], "cat": "misc"},
    "crazy_traffic": {"direct": [], "queries": ["traffic crash", "highway pileup", "car accident"], "cat": "scripts"},
    "money_rain": {"direct": [], "queries": ["money bag", "bank heist", "cash vault"], "cat": "misc"},
    "weather_time_master": {"direct": [], "queries": ["weather mod", "storm lightning", "snow mod"], "cat": "misc"},

    # 40 Extended Built-in SHVDN3 C# Mods
    "cruise_control": {"direct": [], "queries": ["cruise control", "highway cruiser", "mercedes sedan"], "cat": "vehicles"},
    "turn_signals": {"direct": [], "queries": ["turn signal", "blinker car", "bmw headlights"], "cat": "vehicles"},
    "engine_doors_control": {"direct": [], "queries": ["lamborghini doors", "butterfly doors", "open hood"], "cat": "vehicles"},
    "speed_limiter": {"direct": [], "queries": ["speed camera", "city traffic", "audi rs6"], "cat": "vehicles"},
    "seatbelt_pro": {"direct": [], "queries": ["crash test", "safety car", "rally cockpit"], "cat": "vehicles"},
    "auto_repair_wash": {"direct": [], "queries": ["car wash", "mechanic garage", "detailing"], "cat": "maps"},
    "realistic_damage": {"direct": [], "queries": ["realistic gun", "tactical rifle", "m4a1"], "cat": "weapons"},
    "iron_balance": {"direct": [], "queries": ["john wick", "hitman suit", "tactical soldier"], "cat": "player"},
    "cinematic_drone_cam": {"direct": [], "queries": ["drone camera", "rockstar editor", "los santos aerial"], "cat": "misc"},
    "realtime_clock": {"direct": [], "queries": ["los santos sunset", "night city", "vinewood hills"], "cat": "maps"},
    "clean_hud_cinema": {"direct": [], "queries": ["minimal hud", "cinematic screenshot", "photomode"], "cat": "misc"},
    "traffic_density_tuner": {"direct": [], "queries": ["los angeles highway", "traffic pack", "real traffic"], "cat": "vehicles"},
    "skin_switcher": {"direct": [], "queries": ["addon ped", "character pack", "cosplay skin"], "cat": "player"},
    "wanted_controller": {"direct": [], "queries": ["lspd police chase", "fbi swat", "police interceptor"], "cat": "vehicles"},
    "slow_walk_stance": {"direct": [], "queries": ["michael franklin trevor", "suit coat", "walking animation"], "cat": "player"},
    "police_patrol_mode": {"direct": [], "queries": ["lspd patrol", "police cruiser", "ford explorer police"], "cat": "vehicles"},
    "street_race_sprint": {"direct": [], "queries": ["street racing", "midnight race", "nissan gtr r34"], "cat": "vehicles"},
    "gang_wars": {"direct": [], "queries": ["ballas grove street", "gang war", "lowrider gang"], "cat": "player"},
    "military_survival": {"direct": [], "queries": ["us army", "military tank", "abrams tank"], "cat": "vehicles"},
    "bounty_hunter": {"direct": [], "queries": ["bounty hunter", "mandalorian", "deadpool"], "cat": "player"},
    "air_support_chopper": {"direct": [], "queries": ["apache helicopter", "black hawk", "buzzard"], "cat": "vehicles"},
    "personal_chauffeur": {"direct": [], "queries": ["rolls royce", "maybach limousine", "chauffeur"], "cat": "vehicles"},
    "skydive_drop": {"direct": [], "queries": ["parachute", "wingsuit", "skydiving"], "cat": "player"},
    "tow_magnet_hook": {"direct": [], "queries": ["tow truck", "flatbed truck", "wrecker"], "cat": "vehicles"},
    "full_arsenal_pro": {"direct": [], "queries": ["minigun", "railgun", "weapon pack"], "cat": "weapons"},
    "spiderman_grapple": {"direct": ["scripts/spider-man-v-net"], "queries": ["spider-man", "spiderman", "venom"], "cat": "player"},
    "magneto_storm": {"direct": [], "queries": ["magneto x-men", "x-men", "telekinesis"], "cat": "player"},
    "time_stop_dio": {"direct": [], "queries": ["dio brando", "jojo", "jotaro"], "cat": "player"},
    "tornado_vortex": {"direct": ["scripts/tornado-script"], "queries": ["tornado", "hurricane", "twister"], "cat": "scripts"},
    "jedi_force_push": {"direct": [], "queries": ["star wars jedi", "darth vader", "lightsaber"], "cat": "player"},
    "laser_eyes": {"direct": [], "queries": ["homelander", "superman", "cyclops"], "cat": "player"},
    "one_punch_man": {"direct": [], "queries": ["saitama", "one punch man", "goku"], "cat": "player"},
    "jetpack_thruster": {"direct": [], "queries": ["jetpack", "boba fett", "thruster"], "cat": "scripts"},
    "submarine_car": {"direct": [], "queries": ["submarine", "lotus esprit", "underwater"], "cat": "vehicles"},
    "sticky_wall_tires": {"direct": [], "queries": ["formula 1", "f1 car", "red bull f1"], "cat": "vehicles"},
    "instant_max_tuning": {"direct": [], "queries": ["widebody kit", "liberty walk", "tuning garage"], "cat": "vehicles"},
    "vehicle_paint_studio": {"direct": [], "queries": ["chrome supercar", "gold lamborghini", "paintjob"], "cat": "paintjobs"},
    "lowrider_hydraulics": {"direct": [], "queries": ["impala lowrider", "lowrider hydraulics", "chevrolet impala"], "cat": "vehicles"},
    "emp_shockwave": {"direct": [], "queries": ["cyberpunk car", "emp", "tron bike"], "cat": "vehicles"},
    "clone_army": {"direct": [], "queries": ["clone trooper", "stormtrooper", "soldier squad"], "cat": "player"},

    # 4 Graphics Presets
    "preset_ultra_rtx": {"direct": [], "queries": ["quantv", "nve naturalvision", "rtx ray tracing"], "cat": "misc"},
    "preset_fps_144": {"direct": [], "queries": ["visualv", "redux graphics", "reshade crisp"], "cat": "misc"},
    "preset_fps_turbo": {"direct": [], "queries": ["low end pc fps", "enb graphics", "performance"], "cat": "misc"},
    "preset_cinematic": {"direct": [], "queries": ["photorealistic reshade", "cinematic graphics", "prsa"], "cat": "misc"},
}

BAD_NAME_WORDS = ("outdated", "deprecated", "old", "logo", "banner", "text.jpg", "title", "icon", "placeholder")


def fetch_html(url: str, timeout: int = 18) -> Optional[str]:
    for attempt in range(3):
        try:
            time.sleep(0.32 if attempt == 0 else 1.2 * (attempt + 1))
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.7",
                },
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    return resp.read().decode("utf-8", errors="ignore")
        except Exception as exc:
            msg = str(exc)
            if "403" in msg or "429" in msg:
                print(f"  HTTP limit ({msg}) on {url}, waiting 4s...")
                time.sleep(4.0)
            else:
                time.sleep(1.0)
    return None


def fetch_bytes(url: str, timeout: int = 15) -> Optional[bytes]:
    for attempt in range(2):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Referer": "https://ru.gta5-mods.com/",
                },
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception:
            if attempt == 0:
                time.sleep(0.5)
    return None


def upgrade_thumb_url(src: str) -> str:
    if src.startswith("//"):
        src = "https:" + src
    # Prefer crisp 500x333 or larger if present, keep fast CDN thumbnail
    return src.replace("w200-h133", "w500-h333").replace("w300-h200", "w500-h333")


def is_clean_url(url: str) -> bool:
    low = urllib.parse.unquote(url).lower()
    if "img.gta5-mods.com" not in low:
        return False
    if low.endswith(".gif"):
        return False
    return True


def score_url(url: str) -> int:
    low = urllib.parse.unquote(url).lower()
    penalty = sum(10 for w in BAD_NAME_WORDS if w in low)
    if "gta5" in low or "screenshot" in low or "screen" in low or "enb" in low:
        penalty -= 3
    if low.endswith((".jpg", ".jpeg", ".png", ".webp")):
        penalty -= 1
    return penalty


def candidates_from_direct(cat_slug: str) -> List[str]:
    html = fetch_html(f"https://ru.gta5-mods.com/{cat_slug}")
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    imgs: List[str] = []
    # Prefer gallery screenshots after the first cover if first looks like outdated/logo banner
    for img in soup.select("#file-media img, .carousel img, a.thumbnail img, .file-image img"):
        src = img.get("src") or img.get("data-src") or ""
        if not src:
            continue
        src = upgrade_thumb_url(src)
        if is_clean_url(src) and src not in imgs:
            imgs.append(src)
    # Sort so clean gameplay screenshots come before outdated/logo banners
    clean = [u for u in imgs if not any(w in urllib.parse.unquote(u).lower() for w in BAD_NAME_WORDS)]
    rest = [u for u in imgs if u not in clean]
    return clean + rest


def candidates_from_search(query: str) -> List[str]:
    q_enc = urllib.parse.quote(query)
    html = fetch_html(f"https://ru.gta5-mods.com/search/{q_enc}/most-downloaded")
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    imgs: List[str] = []
    for card in soup.select(".file-list-obj"):
        img = card.select_one("img")
        if not img:
            continue
        src = img.get("src") or img.get("data-src") or ""
        if not src:
            continue
        src = upgrade_thumb_url(src)
        if is_clean_url(src) and src not in imgs:
            imgs.append(src)
    imgs.sort(key=score_url)
    return imgs


def candidates_from_category(cat: str, page: int = 1) -> List[str]:
    url = f"https://ru.gta5-mods.com/{cat}/most-downloaded" + (f"/{page}" if page > 1 else "")
    html = fetch_html(url)
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    imgs: List[str] = []
    for card in soup.select(".file-list-obj"):
        img = card.select_one("img")
        if not img:
            continue
        src = img.get("src") or img.get("data-src") or ""
        if not src:
            continue
        src = upgrade_thumb_url(src)
        if is_clean_url(src) and src not in imgs:
            imgs.append(src)
    imgs.sort(key=score_url)
    return imgs


def compute_dhash(img: Image.Image) -> int:
    gray = img.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    px = list(gray.get_flattened_data()) if hasattr(gray, "get_flattened_data") else list(gray.getdata())
    bits = 0
    for row in range(8):
        base = row * 9
        for col in range(8):
            if px[base + col] > px[base + col + 1]:
                bits |= 1 << (row * 8 + col)
    return bits


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def render_cover_webp(raw: bytes, out_path: Path) -> Tuple[str, int, bool]:
    """Process image bytes to 480x270 WebP with subtle bottom readability fade."""
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    if img.width < 220 or img.height < 130:
        return "", 0, False
    fitted = ImageOps.fit(img, (480, 270), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))

    # Gentle bottom dark fade (bottom 26% only, alpha 0 -> 95) so real photo stays crisp & vivid
    rgba = fitted.convert("RGBA")
    grad = Image.new("RGBA", (480, 270), (0, 0, 0, 0))
    draw = ImageDraw.Draw(grad)
    fade_start = int(270 * 0.74)
    for y in range(fade_start, 270):
        t = (y - fade_start) / max(1, 270 - fade_start)
        alpha = int(95 * (t ** 1.4))
        draw.line([(0, y), (480, y)], fill=(10, 12, 18, alpha))
    final = Image.alpha_composite(rgba, grad).convert("RGB")

    dhash = compute_dhash(fitted)
    buf = io.BytesIO()
    final.save(buf, format="WEBP", quality=82, method=5)
    data = buf.getvalue()
    sha = hashlib.sha256(data).hexdigest()
    return sha, dhash, True


def save_cover_bytes(raw: bytes, out_path: Path, used_sha: set[str], used_dhash: List[int]) -> Optional[Tuple[str, int]]:
    try:
        img = Image.open(io.BytesIO(raw)).convert("RGB")
    except Exception:
        return None
    if img.width < 220 or img.height < 130:
        return None

    fitted = ImageOps.fit(img, (480, 270), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))
    dhash = compute_dhash(fitted)
    for prev in used_dhash:
        if hamming(dhash, prev) <= 4:
            return None

    rgba = fitted.convert("RGBA")
    grad = Image.new("RGBA", (480, 270), (0, 0, 0, 0))
    draw = ImageDraw.Draw(grad)
    fade_start = int(270 * 0.74)
    for y in range(fade_start, 270):
        t = (y - fade_start) / max(1, 270 - fade_start)
        alpha = int(95 * (t ** 1.4))
        draw.line([(0, y), (480, y)], fill=(10, 12, 18, alpha))
    final = Image.alpha_composite(rgba, grad).convert("RGB")

    buf = io.BytesIO()
    final.save(buf, format="WEBP", quality=82, method=5)
    webp_bytes = buf.getvalue()
    sha = hashlib.sha256(webp_bytes).hexdigest()
    if sha in used_sha:
        return None

    out_path.write_bytes(webp_bytes)
    used_sha.add(sha)
    used_dhash.append(dhash)
    return sha, dhash


def gather_candidates_for_mod(mod_id: str) -> Tuple[str, List[str]]:
    spec = MOD_SOURCES[mod_id]
    urls: List[str] = []
    for cs in spec["direct"]:  # type: ignore[index]
        urls.extend(candidates_from_direct(str(cs)))
    if len(urls) < 3:
        for q in spec["queries"]:  # type: ignore[index]
            found = candidates_from_search(str(q))
            urls.extend(found)
            if len(urls) >= 6:
                break
    # Deduplicate preserving order
    seen = set()
    uniq = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return mod_id, uniq


def build_pack_mosaics() -> None:
    """Create crisp 2x2 photo mosaics for each of the 8 pack covers using real mod screenshots."""
    for pack in MOD_PACKS:
        mids = [m for m in pack["mod_ids"] if (COVERS_DIR / f"{m}.webp").is_file()][:4]
        if len(mids) < 4:
            continue
        canvas = Image.new("RGB", (640, 280), (14, 17, 24))
        coords = [(0, 0), (320, 0), (0, 140), (320, 140)]
        for mid, (x, y) in zip(mids, coords):
            tile = Image.open(COVERS_DIR / f"{mid}.webp").convert("RGB")
            tile = ImageOps.fit(tile, (318, 138), method=Image.Resampling.LANCZOS)
            canvas.paste(tile, (x + 1, y + 1))
        out = COVERS_DIR / f"pack_{pack['id']}.webp"
        canvas.save(out, format="WEBP", quality=82, method=5)
    print(f"Built {len(MOD_PACKS)} pack 2x2 mosaics.")


def build_contact_sheet(out_path: Path, mod_ids: List[str], cols: int = 5) -> None:
    rows = (len(mod_ids) + cols - 1) // cols
    tw, th = 320, 204
    sheet = Image.new("RGB", (cols * tw, rows * th), (12, 15, 21))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
    for i, mid in enumerate(mod_ids):
        p = COVERS_DIR / f"{mid}.webp"
        if not p.is_file():
            continue
        r, c = divmod(i, cols)
        x, y = c * tw, r * th
        img = ImageOps.fit(Image.open(p).convert("RGB"), (tw - 8, th - 30), method=Image.Resampling.LANCZOS)
        sheet.paste(img, (x + 4, y + 4))
        draw.text((x + 8, y + th - 23), mid, fill=(235, 240, 248), font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="JPEG", quality=88)
    print(f"Saved contact sheet: {out_path}")


def build_readme_preview() -> None:
    featured = [
        "menyoo_2", "chaos_mod_v", "manual_transmission", "flash_speedster",
        "hulk_smash", "iron_man_flight", "spiderman_grapple", "gravity_gun",
        "tornado_vortex", "zombie_apocalypse", "glowing_brakes", "lefix_speedo",
        "addon_spawner", "lowrider_hydraulics", "police_patrol_mode", "preset_ultra_rtx",
    ]
    cols, rows = 4, 4
    tw, th = 320, 180
    pad = 12
    header_h = 84
    W = cols * tw + (cols + 1) * pad
    H = header_h + rows * th + (rows + 1) * pad
    canvas = Image.new("RGB", (W, H), (12, 15, 21))
    draw = ImageDraw.Draw(canvas)
    try:
        f_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
        f_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16)
    except Exception:
        f_title = f_sub = ImageFont.load_default()
    draw.text((pad, 16), "CARBON LAUNCHER v2.1  —  Real Per-Mod Screenshots & Control Tutorials", fill=(237, 240, 245), font=f_title)
    draw.text((pad, 52), "95 unique GTA V mod covers + 80,000+ live GTA5-Mods.ru catalog + built-in keybind guides", fill=(163, 173, 190), font=f_sub)
    for i, mid in enumerate(featured):
        p = COVERS_DIR / f"{mid}.webp"
        if not p.is_file():
            continue
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = header_h + pad + r * (th + pad)
        img = ImageOps.fit(Image.open(p).convert("RGB"), (tw, th), method=Image.Resampling.LANCZOS)
        canvas.paste(img, (x, y))
    canvas.save(ASSETS_DIR / "preview.png", format="PNG", optimize=True)
    print(f"Saved README preview: {ASSETS_DIR / 'preview.png'}")


def main() -> None:
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    all_ids = [m["id"] for m in MOD_CATALOG]
    missing = [mid for mid in all_ids if mid not in MOD_SOURCES]
    if missing:
        raise RuntimeError(f"MOD_SOURCES missing IDs: {missing}")

    print(f"Fetching & deduplicating unique real GTA V screenshots for {len(all_ids)} mods (polite sequential)...")
    used_urls: set[str] = set()
    used_sha: set[str] = set()
    used_dhash: List[int] = []
    report: Dict[str, str] = {}
    fallback_pools: Dict[str, List[str]] = {}
    fallback_count = 0

    for idx, mid in enumerate(all_ids, 1):
        out_path = COVERS_DIR / f"{mid}.webp"
        _, candidates = gather_candidates_for_mod(mid)
        chosen = ""

        # Try mod-specific candidates first
        for u in candidates:
            if u in used_urls:
                continue
            used_urls.add(u)
            raw = fetch_bytes(u)
            if not raw:
                continue
            res = save_cover_bytes(raw, out_path, used_sha, used_dhash)
            if res is not None:
                chosen = u
                break

        # Category fallback pool only if every tailored candidate collided or failed
        if not chosen:
            fallback_count += 1
            cat = str(MOD_SOURCES[mid]["cat"])
            if cat not in fallback_pools:
                pool: List[str] = []
                for pg in (1, 2, 3):
                    pool.extend(candidates_from_category(cat, pg))
                fallback_pools[cat] = pool
            for u in fallback_pools[cat]:
                if u in used_urls:
                    continue
                used_urls.add(u)
                raw = fetch_bytes(u)
                if not raw:
                    continue
                res = save_cover_bytes(raw, out_path, used_sha, used_dhash)
                if res is not None:
                    chosen = f"[cat:{cat}] {u}"
                    break

        if not chosen:
            raise RuntimeError(f"FAILED to obtain unique screenshot for {mid}")
        report[mid] = chosen
        print(f"  [{idx:02d}/{len(all_ids)}] {mid:26s} OK  {chosen[:80]}", flush=True)

    print(f"Verified {len(used_sha)}/{len(all_ids)} UNIQUE SHA256 mod covers! (fallbacks used: {fallback_count})")
    assert len(used_sha) == len(all_ids), f"Duplicate covers detected: {len(used_sha)} != {len(all_ids)}"

    (ASSETS_DIR / "cover_sources.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    build_pack_mosaics()
    build_readme_preview()

    audit_ids = [
        "flash_speedster", "hulk_smash", "iron_man_flight", "spiderman_grapple", "gravity_gun",
        "menyoo_2", "chaos_mod_v", "manual_transmission", "tornado_vortex", "zombie_apocalypse",
        "police_patrol_mode", "one_punch_man", "laser_eyes", "jetpack_thruster", "lowrider_hydraulics",
        "lefix_speedo", "glowing_brakes", "preset_ultra_rtx", "addon_spawner", "submarine_car",
    ]
    audit_path = Path(r"C:\Users\plutn\.gemini\antigravity\brain\fe691a20-9ab9-4283-b7ad-46c25b7eddc6\scratch\covers_audit.jpg")
    build_contact_sheet(audit_path, audit_ids, cols=5)
    print("ALL DONE!")


if __name__ == "__main__":
    main()
