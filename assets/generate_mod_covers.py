"""Generate bespoke WebP cover art for Hero, all 95 mods, and all 8 packs."""

from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path
from typing import Dict, Tuple

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from carbon_backend.mod_catalog import MOD_CATALOG, MOD_PACKS

MASTERS_DIR = ROOT / "assets" / "art_masters"
COVERS_DIR = ROOT / "web" / "covers"

# Per-mod mapping to the 12 photorealistic GTA V master scenes
MOD_SCENE_MAP: Dict[str, str] = {
    # Core
    "ultimate_asi_loader": "core",
    "shvdn3_nightly": "core",
    "menyoo_2": "hero",
    "essential_menu": "core",
    "lemon_ui": "core",
    "native_ui": "core",
    "controller_reload": "realism",
    # Realism
    "manual_transmission": "realism",
    "dash_hook": "realism",
    "vehicle_control": "core",
    "simple_fuel": "realism",
    "dial_accuracy_fix": "realism",
    "vehicle_persistence": "drift",
    "euphorically": "gameplay",
    "cruise_control": "graphics",
    "turn_signals": "drift",
    "engine_doors_control": "core",
    "speed_limiter": "realism",
    "seatbelt_pro": "realism",
    "auto_repair_wash": "core",
    "realistic_damage": "tactical",
    "iron_balance": "tactical",
    "cinematic_drone_cam": "hero",
    "realtime_clock": "graphics",
    "clean_hud_cinema": "graphics",
    "traffic_density_tuner": "gameplay",
    "skin_switcher": "tactical",
    "wanted_controller": "gameplay",
    "slow_walk_stance": "gameplay",
    # Gameplay & RP
    "gta4_disarm": "gameplay",
    "player_companion": "core",
    "dumpster_diving": "gameplay",
    "police_patrol_mode": "gameplay",
    "street_race_sprint": "vehicles",
    "gang_wars": "gameplay",
    "military_survival": "tactical",
    "bounty_hunter": "tactical",
    "air_support_chopper": "tactical",
    "personal_chauffeur": "realism",
    "skydive_drop": "superpowers",
    "tow_magnet_hook": "vehicles",
    "full_arsenal_pro": "weapons",
    # Superpowers
    "flash_speedster": "superpowers",
    "hulk_smash": "weapons",
    "gravity_gun": "scifi",
    "iron_man_flight": "superpowers",
    "matrix_bullet_time": "gameplay",
    "blink_teleport": "scifi",
    "god_mode_infinity": "superpowers",
    "spiderman_grapple": "superpowers",
    "magneto_storm": "scifi",
    "time_stop_dio": "scifi",
    "jedi_force_push": "superpowers",
    "one_punch_man": "weapons",
    "jetpack_thruster": "superpowers",
    # Weapons
    "vehicle_cannon": "weapons",
    "black_hole_gun": "scifi",
    "thor_lightning": "superpowers",
    "explosive_ammo": "weapons",
    "orbital_airstrike": "weapons",
    "laser_eyes": "weapons",
    "emp_shockwave": "scifi",
    # Vehicles
    "addon_spawner": "core",
    "rt_handling_editor": "vehicles",
    "inverse_power": "drift",
    "glowing_brakes": "drift",
    "slam_it": "drift",
    "lefix_speedo": "realism",
    "nitro_hyperboost": "vehicles",
    "flying_jumping_cars": "scifi",
    "hypercar_spawner": "hero",
    "drift_king": "drift",
    "rgb_neon_chameleon": "drift",
    "ramp_smash_mode": "vehicles",
    "submarine_car": "scifi",
    "sticky_wall_tires": "vehicles",
    "instant_max_tuning": "core",
    "vehicle_paint_studio": "core",
    "lowrider_hydraulics": "drift",
    # World & Chaos
    "chaos_mod_v": "world",
    "bicycle_city": "graphics",
    "zombie_apocalypse": "world",
    "meteor_shower": "world",
    "bodyguard_squad": "tactical",
    "moon_zero_gravity": "scifi",
    "crazy_traffic": "vehicles",
    "money_rain": "hero",
    "weather_time_master": "graphics",
    "tornado_vortex": "world",
    "clone_army": "tactical",
    # Graphics
    "gta5_fsr": "graphics",
    "preset_ultra_rtx": "hero",
    "preset_fps_144": "vehicles",
    "preset_fps_turbo": "drift",
    "preset_cinematic": "graphics",
}

PACK_SCENE_MAP: Dict[str, str] = {
    "starter_core": "core",
    "superhero_imba": "superpowers",
    "realism_pro": "realism",
    "drift_stance_pack": "drift",
    "total_chaos": "world",
    "crime_action_rp": "tactical",
    "ultimate_cars": "vehicles",
    "cinematic_creator": "graphics",
}

# Subtle, tasteful cinema film LUT tints (calm, never garish)
CINEMA_LUTS: Tuple[Tuple[int, int, int], ...] = (
    (18, 28, 44),   # Midnight Steel
    (44, 30, 22),   # Golden Dusk
    (22, 36, 38),   # Teal Cinema
    (34, 26, 44),   # Twilight Slate
    (42, 24, 28),   # Muted Crimson
    (26, 30, 38),   # Cool Graphite
    (22, 36, 30),   # Smoked Pine
    (38, 33, 27),   # Warm Sepia
)


def _seed_int(key: str) -> int:
    return int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:12], 16)


def _crop_variant(img: Image.Image, target_w: int, target_h: int, seed: int) -> Image.Image:
    w, h = img.size
    zoom = 1.0 + ((seed % 28) / 100.0)  # 1.00x .. 1.27x
    if (seed >> 5) & 1:
        img = ImageOps.mirror(img)

    target_ratio = target_w / target_h
    if w / h > target_ratio:
        base_h = h
        base_w = int(h * target_ratio)
    else:
        base_w = w
        base_h = int(w / target_ratio)

    crop_w = max(220, int(base_w / zoom))
    crop_h = max(130, int(base_h / zoom))

    max_x = max(0, w - crop_w)
    max_y = max(0, h - crop_h)
    pan_x = ((seed >> 8) % 101) / 100.0
    pan_y = ((seed >> 16) % 101) / 100.0
    left = int(max_x * pan_x)
    top = int(max_y * pan_y)

    cropped = img.crop((left, top, left + crop_w, top + crop_h))
    return cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)


def _apply_cinema_grade(img: Image.Image, lut_rgb: Tuple[int, int, int], seed: int) -> Image.Image:
    base = img.convert("RGB")
    sat = 0.86 + ((seed >> 20) % 22) / 100.0  # 0.86 .. 1.07
    bright = 0.90 + ((seed >> 24) % 14) / 100.0
    base = ImageEnhance.Color(base).enhance(sat)
    base = ImageEnhance.Brightness(base).enhance(bright)
    base = ImageEnhance.Contrast(base).enhance(1.04)

    tint = Image.new("RGB", base.size, lut_rgb)
    graded = Image.blend(base, tint, 0.16).convert("RGBA")

    # Smooth bottom-up fade into card surface (#151922) + subtle top vignette
    w, h = graded.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(h):
        t = y / float(h)
        if t > 0.48:
            alpha = int(min(220, ((t - 0.48) / 0.52) ** 1.55 * 220))
            od.line([(0, y), (w, y)], fill=(21, 25, 34, alpha))
        elif t < 0.24:
            alpha = int(((0.24 - t) / 0.24) * 65)
            od.line([(0, y), (w, y)], fill=(12, 15, 21, alpha))

    return Image.alpha_composite(graded, overlay)


def _draw_subtle_motif(img: Image.Image, icon_key: str, seed: int) -> Image.Image:
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    cx = int(w * (0.82 + ((seed >> 3) % 8) / 100.0))
    cy = int(h * 0.56)
    r = int(h * 0.17)

    halo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([cx - r * 1.4, cy - r * 1.4, cx + r * 1.4, cy + r * 1.4], fill=(225, 232, 248, 16))
    halo = halo.filter(ImageFilter.GaussianBlur(radius=18))
    img = Image.alpha_composite(img, halo)

    stroke = (236, 241, 248, 42)
    if icon_key in ("zap", "flame", "rocket"):
        pts = [(cx + 3, cy - r), (cx - r * 0.55, cy + 3), (cx + 2, cy + 3), (cx - 5, cy + r), (cx + r * 0.55, cy - 3), (cx - 2, cy - 3)]
        d.line(pts + [pts[0]], fill=stroke, width=2)
    elif icon_key in ("orbit", "moon", "sun", "clock", "target", "crosshair"):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=stroke, width=2)
        d.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55], outline=stroke, width=1)
    elif icon_key in ("shield", "crown", "skull", "users"):
        pts = [(cx, cy - r), (cx + r * 0.85, cy - r * 0.48), (cx + r * 0.68, cy + r * 0.4), (cx, cy + r), (cx - r * 0.68, cy + r * 0.4), (cx - r * 0.85, cy - r * 0.48)]
        d.polygon(pts, outline=stroke)
    else:
        pts = [(cx + r * math.cos(math.radians(60 * i - 30)), cy + r * math.sin(math.radians(60 * i - 30))) for i in range(6)]
        d.polygon(pts, outline=stroke)

    return Image.alpha_composite(img, layer)


def load_masters() -> Dict[str, Image.Image]:
    masters: Dict[str, Image.Image] = {}
    for ext in ("*.jpg", "*.jpeg", "*.png"):
        for p in MASTERS_DIR.glob(ext):
            masters[p.stem] = Image.open(p).convert("RGB")
    if not masters:
        raise RuntimeError(f"No master artworks found in {MASTERS_DIR}")
    return masters


def generate_all() -> dict[str, int]:
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    masters = load_masters()
    fallback = masters.get("hero") or next(iter(masters.values()))

    # 1. Hero banner
    hero_src = masters.get("hero", fallback)
    hero_img = _crop_variant(hero_src, 1280, 520, seed=42)
    hero_img = ImageEnhance.Contrast(hero_img).enhance(1.03)
    hero_img = ImageEnhance.Brightness(hero_img).enhance(0.92)
    hero_img.save(COVERS_DIR / "hero.webp", format="WEBP", quality=86, method=5)

    # 2. All 95 unique mod covers
    for idx, mod in enumerate(MOD_CATALOG):
        mid = mod["id"]
        scene_key = MOD_SCENE_MAP.get(mid, mod.get("category", "hero"))
        src = masters.get(scene_key, fallback)
        seed = _seed_int(f"{mid}:{idx}")
        lut = CINEMA_LUTS[(seed >> 12) % len(CINEMA_LUTS)]
        card = _crop_variant(src, 480, 270, seed)
        card = _apply_cinema_grade(card, lut, seed)
        card = _draw_subtle_motif(card, mod.get("icon", "sparkles"), seed)
        card.convert("RGB").save(COVERS_DIR / f"{mid}.webp", format="WEBP", quality=76, method=5)

    # 3. All 8 curated pack covers
    for idx, pack in enumerate(MOD_PACKS):
        pid = pack["id"]
        scene_key = PACK_SCENE_MAP.get(pid, "hero")
        src = masters.get(scene_key, fallback)
        seed = _seed_int(f"pack:{pid}:{idx}")
        lut = CINEMA_LUTS[(idx * 3 + 1) % len(CINEMA_LUTS)]
        card = _crop_variant(src, 640, 260, seed)
        card = _apply_cinema_grade(card, lut, seed)
        card.convert("RGB").save(COVERS_DIR / f"pack_{pid}.webp", format="WEBP", quality=80, method=5)

    total_files = list(COVERS_DIR.glob("*.webp"))
    total_bytes = sum(p.stat().st_size for p in total_files)
    print(f"Generated {len(total_files)} WebP covers in {COVERS_DIR} ({total_bytes / 1048576:.2f} MB)")
    return {"files": len(total_files), "bytes": total_bytes}


if __name__ == "__main__":
    generate_all()
