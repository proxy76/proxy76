#!/usr/bin/env python3
"""Builds assets/header.svg: a technical-drawing style banner set in Barlow Condensed.

The font (SIL Open Font License, google/fonts) is downloaded, subset to Latin +
Romanian letters and embedded as WOFF2, so the header looks the same for everyone.

    pip install fonttools brotli
    python scripts/header.py
"""
import base64, io, tempfile, urllib.request
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "header.svg"
FONTS = Path(tempfile.gettempdir()) / "proxy76-header-fonts"
FONT_URL = "https://github.com/google/fonts/raw/main/ofl/barlowcondensed/{}"

CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + "ĂăÂâÎîȘșȚțŞşŢţ·—–/→•…’"


def font_file(name: str) -> Path:
    FONTS.mkdir(exist_ok=True)
    path = FONTS / name
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(FONT_URL.format(name), timeout=30).read())
    return path

def embed(ttf: str, family: str, weight: int) -> tuple[str, TTFont]:
    font = TTFont(font_file(ttf))
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts); sub.populate(text=CHARS); sub.subset(font)
    buf = io.BytesIO(); font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    css = f"@font-face{{font-family:'{family}';font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    return css, TTFont(font_file(ttf))


def width(font: TTFont, text: str, size: float, tracking: float = 0) -> float:
    cmap = font.getBestCmap(); hmtx = font["hmtx"]; upm = font["head"].unitsPerEm
    return sum(hmtx[cmap[ord(ch)]][0] for ch in text) * size / upm + tracking * len(text)


def blueprint() -> str:
    css_m, f_m = embed("BarlowCondensed-Medium.ttf", "Barlow Condensed", 500)
    css_b, f_b = embed("BarlowCondensed-SemiBold.ttf", "Barlow Condensed", 600)

    W, H, M = 1200, 340, 24              # canvas, frame margin
    INK, DIM, EMBER, PAPER = "#E6E8EE", "#8B93A1", "#FF6A2B", "#F2EEE6"
    x0 = 72
    name, name_size, name_track = "RĂZVAN RĂDULESCU", 92, 1.5
    name_w = width(f_b, name, name_size, name_track) - name_track

    p = []
    # drafting grid, clipped to the frame
    p.append(f'<g clip-path="url(#frame)">')
    for x in range(M, W - M + 1, 20):
        major = (x - M) % 100 == 0
        p.append(f'<line x1="{x}" y1="{M}" x2="{x}" y2="{H-M}" stroke="{INK}" stroke-opacity="{0.07 if major else 0.03}"/>')
    for y in range(M, H - M + 1, 20):
        major = (y - M) % 100 == 0
        p.append(f'<line x1="{M}" y1="{y}" x2="{W-M}" y2="{y}" stroke="{INK}" stroke-opacity="{0.07 if major else 0.03}"/>')
    p.append("</g>")
    p.append(f'<rect x="{M}" y="{M}" width="{W-2*M}" height="{H-2*M}" fill="none" stroke="{INK}" stroke-opacity="0.22"/>')

    # ruler ticks along the top and left edges of the frame
    for i, x in enumerate(range(M, W - M + 1, 20)):
        long = (x - M) % 100 == 0
        p.append(f'<line x1="{x}" y1="{M}" x2="{x}" y2="{M + (9 if long else 4)}" stroke="{INK}" stroke-opacity="0.35"/>')
        if long and 0 < x - M < W - 2 * M:
            p.append(f'<text x="{x + 4}" y="{M + 14}" class="t" font-size="10" fill="{DIM}" fill-opacity="0.7">{(x - M) // 100}</text>')
    for y in range(M, H - M + 1, 20):
        long = (y - M) % 100 == 0
        p.append(f'<line x1="{M}" y1="{y}" x2="{M + (9 if long else 4)}" y2="{y}" stroke="{INK}" stroke-opacity="0.35"/>')
    # registration marks in the outer margin
    for cx, cy in [(M, M), (W - M, M), (M, H - M), (W - M, H - M)]:
        sx = -1 if cx == M else 1; sy = -1 if cy == M else 1
        p.append(f'<path d="M{cx + sx*6} {cy} h{sx*10} M{cx} {cy + sy*6} v{sy*10}" stroke="{INK}" stroke-opacity="0.4"/>')

    # identity
    p.append(f'<text x="{x0}" y="86" class="t" font-weight="500" font-size="14" letter-spacing="3.2" fill="{EMBER}">SHEET 01 — PROFILE</text>')
    p.append(f'<text x="{x0 - 3}" y="170" class="t" font-weight="600" font-size="{name_size}" letter-spacing="{name_track}" fill="{PAPER}">{name}</text>')
    # dimension line spanning the name
    dy = 194
    p.append(f'<g stroke="{EMBER}" stroke-width="1.5">'
             f'<line x1="{x0}" y1="{dy}" x2="{x0 + name_w}" y2="{dy}"/>'
             f'<line x1="{x0}" y1="{dy - 7}" x2="{x0}" y2="{dy + 7}"/>'
             f'<line x1="{x0 + name_w}" y1="{dy - 7}" x2="{x0 + name_w}" y2="{dy + 7}"/>'
             f'<line x1="{x0 - 4}" y1="{dy + 4}" x2="{x0 + 4}" y2="{dy - 4}"/>'
             f'<line x1="{x0 + name_w - 4}" y1="{dy + 4}" x2="{x0 + name_w + 4}" y2="{dy - 4}"/></g>')
    p.append(f'<text x="{x0}" y="242" class="t" font-weight="500" font-size="28" fill="#C9CDD6">Computer Engineering · POLITEHNICA Bucharest</text>')
    tag = "SOFTWARE ARCHITECTURE / SELF-HOSTING / MACHINE LEARNING / TEACHING"
    p.append(f'<text x="{x0}" y="280" class="t" font-weight="500" font-size="15" letter-spacing="2.6" fill="{DIM}">{tag}</text>')
    tag_end = x0 + width(f_m, tag, 15, 2.6)

    # rack elevation with callouts
    rx, ry, rw, uh = 840, 54, 132, 44
    units = ["algomate.ro", "laborator", "python", "pve-01 · proxmox"]
    rh = len(units) * uh + 16
    p.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="#0B0D12" stroke="{INK}" stroke-opacity="0.6" stroke-width="1.25"/>')
    p.append(f'<line x1="{rx + 10}" y1="{ry}" x2="{rx + 10}" y2="{ry + rh}" stroke="{INK}" stroke-opacity="0.25"/>')
    p.append(f'<line x1="{rx + rw - 10}" y1="{ry}" x2="{rx + rw - 10}" y2="{ry + rh}" stroke="{INK}" stroke-opacity="0.25"/>')
    for i, label in enumerate(units):
        uy = ry + 8 + i * uh
        p.append(f'<rect x="{rx + 16}" y="{uy + 4}" width="{rw - 32}" height="{uh - 8}" fill="none" stroke="{INK}" stroke-opacity="0.45"/>')
        for b in range(3):
            p.append(f'<rect x="{rx + 22 + b * 12}" y="{uy + 10}" width="8" height="{uh - 20}" fill="none" stroke="{INK}" stroke-opacity="0.35"/>')
        for v in range(3):
            p.append(f'<line x1="{rx + 62}" y1="{uy + 14 + v * 6}" x2="{rx + 86}" y2="{uy + 14 + v * 6}" stroke="{INK}" stroke-opacity="0.3"/>')
        led_cls = ' class="led"' if i == len(units) - 1 else ""
        p.append(f'<circle cx="{rx + rw - 24}" cy="{uy + uh / 2}" r="3" fill="{EMBER}"{led_cls}/>')
        # leader line + label
        ly = uy + uh / 2
        p.append(f'<path d="M{rx + rw - 18} {ly} H{rx + rw + 34} L{rx + rw + 44} {ly - 10} H{rx + rw + 52}" fill="none" stroke="{INK}" stroke-opacity="0.45"/>')
        p.append(f'<circle cx="{rx + rw - 18}" cy="{ly}" r="1.8" fill="{INK}" fill-opacity="0.7"/>')
        p.append(f'<text x="{rx + rw + 58}" y="{ly - 5.5}" class="t" font-size="18" font-weight="500"><tspan fill="{EMBER}">0{i + 1}</tspan><tspan fill="#C9CDD6" dx="8">{label}</tspan></text>')
    # vertical dimension for the rack
    dx = rx - 22
    p.append(f'<g stroke="{INK}" stroke-opacity="0.45"><line x1="{dx}" y1="{ry}" x2="{dx}" y2="{ry + rh}"/>'
             f'<line x1="{dx - 6}" y1="{ry}" x2="{dx + 6}" y2="{ry}"/><line x1="{dx - 6}" y1="{ry + rh}" x2="{dx + 6}" y2="{ry + rh}"/></g>')
    p.append(f'<text class="t" font-size="12" font-weight="500" fill="{DIM}" transform="translate({dx - 6} {ry + rh / 2}) rotate(-90)" text-anchor="middle">4U · HOME</text>')

    # title block
    cells = [("DRAWN", "R. RĂDULESCU"), ("HANDLE", "proxy76"), ("REV", "2026.12"), ("SHEET", "01 / 01")]
    tb_y, tb_h = H - M - 44, 44
    tb_x = max(tag_end + 40, 770)
    cw = (W - M - tb_x) / len(cells)
    p.append(f'<rect x="{tb_x}" y="{tb_y}" width="{W - M - tb_x}" height="{tb_h}" fill="#0B0D12" stroke="{INK}" stroke-opacity="0.35"/>')
    for i, (k, v) in enumerate(cells):
        cx = tb_x + i * cw
        if i:
            p.append(f'<line x1="{cx}" y1="{tb_y}" x2="{cx}" y2="{tb_y + tb_h}" stroke="{INK}" stroke-opacity="0.35"/>')
        p.append(f'<text x="{cx + 10}" y="{tb_y + 15}" class="t" font-size="10" font-weight="500" letter-spacing="1.5" fill="{DIM}">{k}</text>')
        p.append(f'<text x="{cx + 10}" y="{tb_y + 34}" class="t" font-size="16" font-weight="600" fill="{PAPER if i else EMBER}">{v}</text>')

    body = "\n  ".join(p)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Răzvan Rădulescu — Computer Engineering at POLITEHNICA Bucharest">
  <title>Răzvan Rădulescu</title>
  <defs>
    <style>{css_m}{css_b}
      .t {{ font-family: 'Barlow Condensed', 'Arial Narrow', sans-serif; }}
      .led {{ animation: led 2.4s ease-in-out infinite; }}
      @keyframes led {{ 50% {{ fill-opacity: 0.2; }} }}
    </style>
    <clipPath id="frame"><rect x="{M}" y="{M}" width="{W-2*M}" height="{H-2*M}"/></clipPath>
  </defs>
  <rect width="{W}" height="{H}" rx="20" fill="#0B0D12"/>
  {body}
</svg>
"""




if __name__ == "__main__":
    OUT.write_text(blueprint(), encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
