#!/usr/bin/env python3
"""Rebuilds the generated parts of the profile README.

  * assets/neofetch.svg  - terminal-style card: homelab status, stack, GitHub numbers
  * README.md sections between <!-- algomate:start/end --> and <!-- recent:start/end -->

Standard library only. Set GH_TOKEN (or GITHUB_TOKEN) to get contribution counts;
without a token it falls back to the public REST API and the last cached values.
"""

from __future__ import annotations

import calendar
import datetime as dt
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
CARD = ROOT / "assets" / "neofetch.svg"
CACHE = ROOT / "scripts" / "cache.json"

USER = "proxy76"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
FEED = "https://algomate.ro/feed.xml"

STATUS_DIR = ROOT / "status"

# Every service is checked with a GET request (python.algomate.ro rejects HEAD,
# which is what shields.io's own website badge uses). rack=True draws it on the card.
SERVICES = [
    {"slug": "algomate", "label": "algomate.ro", "url": "https://algomate.ro", "rack": True},
    {"slug": "laborator", "label": "laborator", "url": "https://laborator.algomate.ro", "rack": True},
    {"slug": "python", "label": "python", "url": "https://python.algomate.ro", "rack": True},
    {"slug": "vortexml", "label": "vortexml.ro", "url": "https://vortexml.ro", "rack": False},
]

UA = {"User-Agent": "profile-readme-builder"}


# --------------------------------------------------------------------------- fetching

def fetch(url: str, headers: dict | None = None, data: bytes | None = None, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def is_up(url: str) -> bool:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


GRAPHQL = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes { name description url pushedAt stargazerCount }
    }
    contributionsCollection { contributionCalendar { totalContributions } }
  }
}
"""


def github_stats(cache: dict) -> dict:
    if TOKEN:
        body = json.dumps({"query": GRAPHQL, "variables": {"login": USER}}).encode()
        raw = fetch("https://api.github.com/graphql", {"Authorization": f"bearer {TOKEN}"}, body)
        u = json.loads(raw)["data"]["user"]
        repos = u["repositories"]["nodes"]
        return {
            "created": u["createdAt"],
            "followers": u["followers"]["totalCount"],
            "repos": u["repositories"]["totalCount"],
            "stars": sum(r["stargazerCount"] for r in repos),
            "contribs": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
            "recent": [
                {"name": r["name"], "desc": r["description"] or "", "url": r["url"], "pushed": r["pushedAt"]}
                for r in repos if r["name"] != USER
            ][:5],
        }

    # No token: public REST API, contributions come from the cache.
    u = json.loads(fetch(f"https://api.github.com/users/{USER}"))
    repos = json.loads(fetch(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed"))
    repos = [r for r in repos if not r["fork"]]
    return {
        "created": u["created_at"],
        "followers": u["followers"],
        "repos": len(repos),
        "stars": sum(r["stargazers_count"] for r in repos),
        "contribs": cache.get("github", {}).get("contribs"),
        "recent": [
            {"name": r["name"], "desc": r["description"] or "", "url": r["html_url"], "pushed": r["pushed_at"]}
            for r in repos if r["name"] != USER
        ][:5],
    }


def algomate_posts(limit: int = 4) -> list[dict]:
    root = ET.fromstring(fetch(FEED))
    posts = []
    for item in root.iter("item"):
        date = parsedate_to_datetime(item.findtext("pubDate")).date().isoformat()
        posts.append({"title": item.findtext("title").strip(), "url": item.findtext("link").strip(), "date": date})
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts[:limit]


# --------------------------------------------------------------------------- helpers

def uptime(created_iso: str, today: dt.date) -> str:
    start = dt.date.fromisoformat(created_iso[:10])
    months = (today.year - start.year) * 12 + today.month - start.month - (today.day < start.day)
    m = start.month - 1 + months
    year, month = start.year + m // 12, m % 12 + 1
    anchor = dt.date(year, month, min(start.day, calendar.monthrange(year, month)[1]))
    return f"{months // 12}y {months % 12}m {(today - anchor).days}d"


def replace_section(text: str, name: str, body: str) -> str:
    pattern = re.compile(rf"(<!-- {name}:start -->)(.*?)(<!-- {name}:end -->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"README is missing the <!-- {name}:start/end --> markers")
    return pattern.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text)


# --------------------------------------------------------------------------- card

PALETTE = ["#0B0D12", "#1A1E27", "#FF4D1F", "#FF6A2B", "#FF8A3D", "#FFA640", "#FFC24B", "#E6E8EE"]


def render_card(stats: dict, status: list[tuple[str, bool]], today: dt.date) -> str:
    up = sum(ok for _, ok in status)
    numbers = f"{stats['repos']} repos · {stats['followers']} followers"
    if stats.get("stars"):
        numbers += f" · {stats['stars']} stars"
    contribs = stats.get("contribs")

    rows = [
        ("OS", "Proxmox VE → Ubuntu VM"),
        ("Host", "POLITEHNICA Bucharest · FILS"),
        ("Degree", "Computer Engineering, year 1"),
        ("Uptime", f"{uptime(stats['created'], today)} on GitHub"),
        ("Focus", "software architecture"),
        ("Also", "security · networking · ML · devops"),
        ("Langs", "C · C++ · Python · Java · TypeScript"),
        ("Stack", "React · Django · Flask · Spring · PyTorch"),
        ("Tools", "Linux · Proxmox · Postgres · Git · Blender"),
        ("Services", f"{up}/{len(status)} online"),
        None,
        ("GitHub", numbers),
    ]
    if contribs is not None:
        rows.append(("Activity", f"{contribs} contributions in 12 months"))

    x_key, x_val, y0, step = 318, 418, 112, 25
    lines = []
    y = y0
    for row in rows:
        if row is None:
            y += step // 2
            continue
        key, val = row
        val_cls = "ok" if key == "Services" and up == len(status) else ("bad" if key == "Services" else "v")
        lines.append(
            f'<text class="mono k" x="{x_key}" y="{y}">{escape(key)}</text>'
            f'<text class="mono {val_cls}" x="{x_val}" y="{y}">{escape(val)}</text>'
        )
        y += step

    swatch_y = y + 6
    swatches = "".join(
        f'<rect x="{x_key + i * 34}" y="{swatch_y}" width="28" height="16" rx="3" fill="{c}" stroke="#2A2F3A"/>'
        for i, c in enumerate(PALETTE)
    )
    height = swatch_y + 16 + 34

    # Rack: one unit per service, LED shows the status from this build.
    rack_x, rack_y, unit_h, rack_w = 34, 82, 58, 236
    units = []
    for i, (name, ok) in enumerate(status):
        uy = rack_y + 14 + i * (unit_h + 8)
        led = "#4ADE80" if ok else "#F43F5E"
        bays = "".join(
            f'<rect x="{rack_x + 16 + b * 15}" y="{uy + 12}" width="11" height="{unit_h - 24}" rx="2" fill="#0B0D12" stroke="#2A2F3A"/>'
            for b in range(4)
        )
        vents = "".join(
            f'<line x1="{rack_x + 92}" y1="{uy + 16 + v * 7}" x2="{rack_x + 150}" y2="{uy + 16 + v * 7}" stroke="#2A2F3A" stroke-width="2"/>'
            for v in range(4)
        )
        units.append(
            f'<rect x="{rack_x + 8}" y="{uy}" width="{rack_w - 16}" height="{unit_h}" rx="6" fill="#151922" stroke="#262B36"/>'
            f"{bays}{vents}"
            f'<text class="mono unit" x="{rack_x + 92}" y="{uy + unit_h - 8}">{escape(name)}</text>'
            f'<circle cx="{rack_x + rack_w - 30}" cy="{uy + 20}" r="5" fill="{led}" class="led" style="animation-delay:{i * 0.45:.2f}s"/>'
            f'<circle cx="{rack_x + rack_w - 30}" cy="{uy + 38}" r="3" fill="#FF8A3D" opacity="0.55"/>'
        )
    rack_h = 14 + len(status) * (unit_h + 8) + 52
    plate_y = rack_y + rack_h - 44

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" width="900" height="{height}" role="img" aria-label="Terminal card: {escape(USER)} homelab and stack">
  <title>razvan@pve-01</title>
  <defs>
    <linearGradient id="ember" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FF4D1F"/><stop offset="0.5" stop-color="#FF8A3D"/><stop offset="1" stop-color="#FFC24B"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FF6A2B" stop-opacity="0.55"/><stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0.06"/><stop offset="1" stop-color="#FFC24B" stop-opacity="0.35"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', Consolas, 'DejaVu Sans Mono', monospace; font-size: 15px; }}
      .k {{ fill: #FF8A3D; font-weight: 700; }}
      .v {{ fill: #D4D7DE; }}
      .ok {{ fill: #4ADE80; }}
      .bad {{ fill: #F43F5E; }}
      .dim {{ fill: #6B7280; font-size: 12px; }}
      .unit {{ fill: #8B93A1; font-size: 11px; }}
      .led {{ animation: blink 1.8s ease-in-out infinite; }}
      @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="898" height="{height - 2}" rx="14" fill="#0B0D12" stroke="url(#edge)" stroke-width="1.5"/>
  <path d="M1 15 a14 14 0 0 1 14 -14 h870 a14 14 0 0 1 14 14 v25 h-898 z" fill="#11141B"/>
  <circle cx="24" cy="21" r="6" fill="#FF4D1F"/><circle cx="44" cy="21" r="6" fill="#FF8A3D"/><circle cx="64" cy="21" r="6" fill="#FFC24B"/>
  <text class="mono dim" x="450" y="25" text-anchor="middle">razvan@pve-01: ~/homelab — neofetch</text>

  <rect x="{rack_x}" y="{rack_y}" width="{rack_w}" height="{rack_h}" rx="10" fill="#0F1218" stroke="#262B36"/>
  {''.join(units)}
  <rect x="{rack_x + 8}" y="{plate_y}" width="{rack_w - 16}" height="32" rx="6" fill="url(#ember)" opacity="0.92"/>
  <text class="mono" x="{rack_x + rack_w / 2}" y="{plate_y + 21}" text-anchor="middle" font-size="12" font-weight="700" fill="#0B0D12">PVE-01 · PROXMOX VE</text>
  <text class="mono dim" x="{rack_x + rack_w / 2}" y="{rack_y + rack_h + 22}" text-anchor="middle">checked {today.isoformat()}</text>

  <text class="mono" x="{x_key}" y="78" font-size="19" font-weight="700" fill="url(#ember)">razvan<tspan fill="#6B7280">@</tspan>pve-01</text>
  <rect x="{x_key}" y="88" width="160" height="2" fill="url(#ember)"/>
  {''.join(lines)}
  {swatches}
</svg>
"""


# --------------------------------------------------------------------------- README sections

def short_date(iso: str) -> str:
    return iso[:10]


def render_algomate(posts: list[dict]) -> str:
    return "\n".join(f"- [{p['title']}]({p['url']}) <sub>{p['date']}</sub>" for p in posts)


def shorten(text: str, limit: int = 60) -> str:
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0].rstrip(",.:;") + "…"


def render_recent(repos: list[dict]) -> str:
    out = []
    for r in repos[:4]:
        desc = f" · {shorten(r['desc'])}" if r["desc"] else ""
        out.append(f"- [**{r['name']}**]({r['url']}){escape(desc)} <sub>{short_date(r['pushed'])}</sub>")
    return "\n".join(out)


def write_status_badges(checks: dict[str, bool]) -> None:
    """One shields.io endpoint JSON per service, used by the badges under the diagram."""
    STATUS_DIR.mkdir(exist_ok=True)
    for svc in SERVICES:
        ok = checks[svc["slug"]]
        badge = {
            "schemaVersion": 1,
            "label": svc["label"],
            "message": "online" if ok else "offline",
            "color": "4ADE80" if ok else "F43F5E",
            "labelColor": "0B0D12",
        }
        (STATUS_DIR / f"{svc['slug']}.json").write_text(json.dumps(badge) + "\n", encoding="utf-8", newline="\n")


# --------------------------------------------------------------------------- main

def main() -> None:
    today = dt.datetime.now(dt.timezone.utc).date()
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}

    try:
        stats = github_stats(cache)
        cache["github"] = stats
    except Exception as exc:  # keep the last good numbers rather than failing the build
        print(f"github stats failed, using cache: {exc}")
        stats = cache["github"]

    try:
        posts = algomate_posts()
        cache["posts"] = posts
    except Exception as exc:
        print(f"algomate feed failed, using cache: {exc}")
        posts = cache.get("posts", [])

    checks = {svc["slug"]: is_up(svc["url"]) for svc in SERVICES}
    write_status_badges(checks)
    status = [(svc["label"], checks[svc["slug"]]) for svc in SERVICES if svc["rack"]]

    CARD.write_text(render_card(stats, status, today), encoding="utf-8", newline="\n")

    text = README.read_text(encoding="utf-8")
    text = replace_section(text, "algomate", render_algomate(posts))
    text = replace_section(text, "recent", render_recent(stats["recent"]))
    README.write_text(text, encoding="utf-8", newline="\n")

    CACHE.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"ok · services {sum(checks.values())}/{len(checks)} · posts {len(posts)} · repos {stats['repos']}")


if __name__ == "__main__":
    main()
