#!/usr/bin/env python3
"""Builds assets/badge-*.svg: the tags under the header, set in JetBrains Mono.

shields.io always renders in Verdana, so these are drawn here instead, in the
same two-part "for-the-badge" style, with the font subset and embedded as WOFF2
(same approach as header.py).

    pip install fonttools brotli
    python scripts/badges.py
"""

from __future__ import annotations

from pathlib import Path

from header import load_font, text_width
from fontTools import subset
from fontTools.ttLib import TTFont
import base64
import io

ROOT = Path(__file__).resolve().parent.parent
FONT_PATH = "jetbrainsmono/JetBrainsMono[wght].ttf"
FAMILY = "JetBrains Mono"
LABEL_BG = "#0B0D12"
DARK_TEXT = "#0B0D12"
LIGHT_TEXT = "#FFFFFF"

H = 28
SIZE = 11
TRACK = 1.1          # letter-spacing in px, like shields' for-the-badge
PAD = 12

# file name, label, message, message background, message text colour
BADGES = [
    ("algomate", "AlgoMate", "Creator & Tutor", "#FF4D1F", LIGHT_TEXT),
    ("vortexml", "VortexML", "1st prize · SSS 2026", "#FF6A2B", LIGHT_TEXT),
    ("hackitall", "HackITAll 2026", "SAP round winner", "#FFA640", DARK_TEXT),
    ("cloudflight", "Cloudflight 2026", "6th worldwide", "#FFC24B", DARK_TEXT),
]


def embed_subset(font: TTFont, weight: int, chars: str) -> str:
    """Like header.embed, but only the glyphs the badges use, to keep each file small."""
    buf = io.BytesIO()
    font.save(buf)
    copy = TTFont(io.BytesIO(buf.getvalue()))
    opts = subset.Options()
    opts.flavor = "woff2"
    sub = subset.Subsetter(opts)
    sub.populate(text=chars)
    sub.subset(copy)
    out = io.BytesIO()
    copy.save(out)
    b64 = base64.b64encode(out.getvalue()).decode()
    return f"@font-face{{font-family:'{FAMILY}';font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2');}}"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def badge(regular: TTFont, bold: TTFont, label: str, message: str, bg: str, fg: str) -> str:
    label, message = label.upper(), message.upper()
    # trailing letter-spacing after the last glyph is not visible, so drop it from the width
    lw = text_width(regular, label, SIZE, TRACK) - TRACK + 2 * PAD
    mw = text_width(bold, message, SIZE, TRACK) - TRACK + 2 * PAD
    lw, mw = round(lw), round(mw)
    w = lw + mw
    fonts = embed_subset(regular, 500, label) + embed_subset(bold, 800, message)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}" role="img" aria-label="{esc(label)}: {esc(message)}">
  <title>{esc(label)}: {esc(message)}</title>
  <style>{fonts}
    text {{ font-family: '{FAMILY}', Consolas, monospace; font-size: {SIZE}px; letter-spacing: {TRACK}px; dominant-baseline: central; text-anchor: middle; }}
  </style>
  <rect width="{lw}" height="{H}" fill="{LABEL_BG}"/>
  <rect x="{lw}" width="{mw}" height="{H}" fill="{bg}"/>
  <text x="{lw / 2 + TRACK / 2}" y="{H / 2}" font-weight="500" fill="#E6E8EE">{esc(label)}</text>
  <text x="{lw + mw / 2 + TRACK / 2}" y="{H / 2}" font-weight="800" fill="{fg}">{esc(message)}</text>
</svg>
"""


def main() -> None:
    regular, bold = load_font(FONT_PATH, 500), load_font(FONT_PATH, 800)
    for name, label, message, bg, fg in BADGES:
        out = ROOT / "assets" / f"badge-{name}.svg"
        out.write_text(badge(regular, bold, label, message, bg, fg), encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
