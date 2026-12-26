"""Generate crisp supersampled monochrome Carbon Launcher icons (.ico / .png)."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
WEB_DIR = ROOT / "web"


def render_carbon_icon(size: int = 1024) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = int(size * 0.04)
    radius = int(size * 0.23)

    # Outer jet-black squircle body
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        fill=(6, 6, 8, 255),
        outline=(110, 110, 120, 210),
        width=max(2, int(size * 0.014)),
    )

    # Subtle diagonal silver sheen across upper half (carbon glass reflection)
    sheen = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    sd.ellipse(
        [int(-size * 0.15), int(-size * 0.35), int(size * 1.15), int(size * 0.56)],
        fill=(255, 255, 255, 28),
    )
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, fill=255)
    sheen.putalpha(Image.composite(sheen.split()[3], Image.new("L", (size, size), 0), mask))
    img = Image.alpha_composite(img, sheen)
    draw = ImageDraw.Draw(img)

    # Inner bright hairline specular rim
    inset = pad + int(size * 0.022)
    draw.rounded_rectangle(
        [inset, inset, size - inset, size - inset],
        radius=int(radius * 0.90),
        outline=(255, 255, 255, 58),
        width=max(1, int(size * 0.006)),
    )

    # Geometric pure white hexagon
    cx, cy = size * 0.5, size * 0.5
    hex_r = size * 0.34
    hex_pts = []
    for i in range(6):
        ang = math.radians(60 * i - 90)
        hex_pts.append((cx + hex_r * math.cos(ang), cy + hex_r * math.sin(ang)))
    draw.polygon(hex_pts, fill=(255, 255, 255, 18), outline=(255, 255, 255, 235))
    hex_w = max(2, int(size * 0.028))
    for i in range(6):
        draw.line([hex_pts[i], hex_pts[(i + 1) % 6]], fill=(255, 255, 255, 240), width=hex_w, joint="curve")

    # Crisp stylized pure white "C" arc centered inside the hexagon
    arc_r = size * 0.175
    bbox = [cx - arc_r, cy - arc_r, cx + arc_r, cy + arc_r]
    stroke_w = max(4, int(size * 0.058))
    draw.arc(bbox, start=42, end=318, fill=(255, 255, 255, 255), width=stroke_w)

    # Rounded end caps on the "C" arc
    mid_r = arc_r - stroke_w * 0.5
    for deg in (42, 318):
        rad = math.radians(deg)
        px = cx + mid_r * math.cos(rad)
        py = cy + mid_r * math.sin(rad)
        cap_r = stroke_w * 0.49
        draw.ellipse([px - cap_r, py - cap_r, px + cap_r, py + cap_r], fill=(255, 255, 255, 255))

    return img


def generate_all() -> dict[str, Path]:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DIR.mkdir(parents=True, exist_ok=True)

    master = render_carbon_icon(1024)
    png_512 = ASSETS_DIR / "carbon.png"
    ico_main = ASSETS_DIR / "carbon.ico"
    ico_web = WEB_DIR / "favicon.ico"

    master.resize((512, 512), Image.Resampling.LANCZOS).save(png_512, format="PNG")
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    master.save(ico_main, format="ICO", sizes=sizes)
    master.save(ico_web, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])

    return {"png": png_512, "ico": ico_main, "favicon": ico_web}


if __name__ == "__main__":
    out = generate_all()
    for k, v in out.items():
        print(f"Generated {k}: {v} ({v.stat().st_size} bytes)")
