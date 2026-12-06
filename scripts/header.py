#!/usr/bin/env python3
"""Builds assets/header.svg: name card over an animated starfield.

The starfield follows algomate.ro (light grey and orange stars, faint 60px grid).
GitHub renders README images without JavaScript or pointer events, so instead of
reacting to the cursor the stars twinkle and a shooting star crosses now and then.

One font family, downloaded from google/fonts (SIL Open Font License), subset to
Latin + Romanian letters and embedded as WOFF2 so it looks the same for everyone.

    pip install fonttools brotli
    python scripts/header.py              # writes assets/header.svg
    python scripts/header.py --font barlow --out preview.svg
"""

from __future__ import annotations

import argparse
import base64
import io
import random
import tempfile
import urllib.request
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(tempfile.gettempdir()) / "proxy76-header-fonts"
CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + "ĂăÂâÎîȘșȚț·—–/→•…’"

# family -> (css name, fallback stack, {weight: google/fonts path})
FONTS = {
    "jetbrains": ("JetBrains Mono", "Consolas, monospace",
                  {400: "jetbrainsmono/JetBrainsMono[wght].ttf", 800: "jetbrainsmono/JetBrainsMono[wght].ttf"}),
    "barlow": ("Barlow Condensed", "'Arial Narrow', sans-serif",
               {400: "barlowcondensed/BarlowCondensed-Medium.ttf", 800: "barlowcondensed/BarlowCondensed-Bold.ttf"}),
}

W, H = 1200, 340
BG = "#0B0D12"
EMBER = ("#FF4D1F", "#FF8A3D", "#FFC24B")
STAR_GREY, STAR_ORANGE = "#E6E6E6", "#E8734A"   # the two star colours used on algomate.ro


def load_font(path: str, weight: int) -> TTFont:
    CACHE.mkdir(exist_ok=True)
    local = CACHE / path.replace("/", "_")
    if not local.exists():
        url = "https://github.com/google/fonts/raw/main/ofl/" + path.replace("[", "%5B").replace("]", "%5D")
        local.write_bytes(urllib.request.urlopen(url, timeout=30).read())
    font = TTFont(local)
    if "fvar" in font:
        font = instancer.instantiateVariableFont(font, {"wght": weight})
    return font


def embed(font: TTFont, family: str, weight: int) -> str:
    font = TTFont(io.BytesIO(_save(font)))          # work on a copy, keep metrics font intact
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts)
    sub.populate(text=CHARS)
    sub.subset(font)
    b64 = base64.b64encode(_save(font)).decode()
    return f"@font-face{{font-family:'{family}';font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2');}}"


def _save(font: TTFont) -> bytes:
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


def text_width(font: TTFont, text: str, size: float, tracking: float = 0) -> float:
    cmap, hmtx, upm = font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm
    return sum(hmtx[cmap[ord(c)]][0] for c in text) * size / upm + tracking * len(text)


def starfield(seed: int = 76, count: int = 170) -> str:
    """Stars placed like algomate.ro: radius 1-2.4px, alpha 0.4-0.85, 22% orange."""
    rng = random.Random(seed)
    text_box = (60, 70, 720, 305)                   # keep the text area calmer
    stars = []
    for _ in range(count):
        x, y = rng.uniform(8, W - 8), rng.uniform(8, H - 8)
        r = rng.uniform(1.0, 2.4)
        alpha = rng.uniform(0.4, 0.85)
        if text_box[0] < x < text_box[2] and text_box[1] < y < text_box[3]:
            if rng.random() < 0.55:
                continue
            r, alpha = r * 0.8, alpha * 0.6
        color = STAR_ORANGE if rng.random() < 0.22 else STAR_GREY
        cls = f"tw{rng.randint(1, 5)}"
        delay = rng.uniform(0, 8)
        stars.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" fill-opacity="{alpha:.2f}" '
            f'class="{cls}" style="animation-delay:-{delay:.1f}s"/>'
        )
    return "\n    ".join(stars)


def build(family_key: str) -> str:
    family, fallback, weights = FONTS[family_key]
    regular, bold = load_font(weights[400], 400), load_font(weights[800], 800)
    css_fonts = embed(regular, family, 400) + embed(bold, family, 800)

    x0 = 72
    prompt, cmd = "proxy76@pve-01:~$ ", "whoami"
    prompt_size = 18
    cursor_x = x0 + text_width(regular, prompt + cmd, prompt_size) + 6

    name = "Răzvan Rădulescu"
    name_size = 64 if family_key == "jetbrains" else 84
    name_track = -2 if family_key == "jetbrains" else 0.5
    name_w = text_width(bold, name, name_size, name_track)

    tagline = "software architecture · self-hosting · ML · teaching"
    sub = "Computer Engineering · POLITEHNICA Bucharest"
    sub_size = 23 if family_key == "jetbrains" else 30
    tag_size = 16 if family_key == "jetbrains" else 21

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Răzvan Rădulescu: Computer Engineering at POLITEHNICA Bucharest">
  <title>Răzvan Rădulescu</title>
  <defs>
    <style>{css_fonts}
      .f {{ font-family: '{family}', {fallback}; }}
      .tw1 {{ animation: tw 3.2s ease-in-out infinite; }}
      .tw2 {{ animation: tw 4.6s ease-in-out infinite; }}
      .tw3 {{ animation: tw 5.9s ease-in-out infinite; }}
      .tw4 {{ animation: tw 7.3s ease-in-out infinite; }}
      .tw5 {{ animation: tw 9.1s ease-in-out infinite; }}
      @keyframes tw {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      .shoot {{ animation: shoot 11s linear infinite; opacity: 0; }}
      .shoot2 {{ animation-delay: -5.5s; animation-duration: 13s; }}
      @keyframes shoot {{
        0%, 86% {{ opacity: 0; transform: translate(0, 0); }}
        87% {{ opacity: 1; }}
        95% {{ opacity: 0; transform: translate(-260px, 120px); }}
        100% {{ opacity: 0; transform: translate(-260px, 120px); }}
      }}
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
      @keyframes blink {{ 50% {{ opacity: 0; }} }}
    </style>
    <radialGradient id="bg" cx="0.5" cy="0.5" r="0.75">
      <stop offset="0" stop-color="#16181F"/><stop offset="1" stop-color="{BG}"/>
    </radialGradient>
    <radialGradient id="haze" cx="0.86" cy="0.1" r="0.55">
      <stop offset="0" stop-color="{EMBER[1]}" stop-opacity="0.10"/><stop offset="1" stop-color="{EMBER[1]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ember" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{EMBER[0]}"/><stop offset="0.5" stop-color="{EMBER[1]}"/><stop offset="1" stop-color="{EMBER[2]}"/>
    </linearGradient>
    <linearGradient id="trail" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.9"/><stop offset="0.25" stop-color="{STAR_ORANGE}" stop-opacity="0.6"/><stop offset="1" stop-color="{STAR_ORANGE}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="60" height="60" patternUnits="userSpaceOnUse">
      <path d="M60 0H0V60" fill="none" stroke="#FFFFFF" stroke-opacity="0.025"/>
    </pattern>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  </defs>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#haze)"/>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>

    {starfield()}

    <g class="shoot"><line x1="1080" y1="40" x2="1160" y2="3" stroke="url(#trail)" stroke-width="1.6" stroke-linecap="round" transform="rotate(0)"/></g>
    <g class="shoot shoot2"><line x1="900" y1="20" x2="960" y2="-8" stroke="url(#trail)" stroke-width="1.3" stroke-linecap="round"/></g>

    <text class="f" x="{x0}" y="104" font-size="{prompt_size}" fill="#8B93A1">{prompt}<tspan fill="#E6E8EE">{cmd}</tspan></text>
    <rect class="cursor" x="{cursor_x:.1f}" y="89" width="10" height="19" fill="{EMBER[1]}"/>

    <text class="f" x="{x0 - 3}" y="186" font-size="{name_size}" font-weight="800" letter-spacing="{name_track}" fill="#F5F3EE">{name}</text>
    <rect x="{x0}" y="206" width="{min(132, name_w):.0f}" height="5" rx="2.5" fill="url(#ember)"/>

    <text class="f" x="{x0}" y="252" font-size="{sub_size}" fill="#C9CDD6">{sub}</text>
    <text class="f" x="{x0}" y="291" font-size="{tag_size}" fill="url(#ember)">{tagline}</text>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="19.5" fill="none" stroke="#FFFFFF" stroke-opacity="0.08"/>
</svg>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", choices=FONTS, default="jetbrains")
    ap.add_argument("--out", type=Path, default=ROOT / "assets" / "header.svg")
    args = ap.parse_args()
    args.out.write_text(build(args.font), encoding="utf-8", newline="\n")
    print(f"wrote {args.out} ({args.out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
