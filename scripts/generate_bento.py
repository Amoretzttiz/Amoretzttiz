#!/usr/bin/env python3
"""Generate dark & light GitHub-native Bento SVG tiles for Amoretzttiz profile README.

Zero external image CDNs, zero personal domains/secrets.
Fetches public release metadata from github.com/amoretzttiz-lzc.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ORG = "amoretzttiz-lzc"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Friendly labels and source hints for known packages; unknown future repos fall back cleanly.
KNOWN_META: dict[str, tuple[str, str]] = {
    "calends-lazycat": ("Calends", "ghcr.io"),
    "sub-store-lazycat": ("Sub Store", "docker.io"),
    "changedetection-lazycat": ("changedetection.io", "ghcr.io"),
    "readeck-lazycat": ("Readeck", "codeberg"),
    "ignis-lazycat": ("Ignis", "obsidian web"),
    "dstatus-lazycat": ("DStatus", "digest-pin"),
}

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "card": "#161b22",
        "card2": "#1b2230",
        "accent_bg1": "#1a2433",
        "accent_bg2": "#161b22",
        "inner": "#0d1117",
        "pill_bg": "#1f2937",
        "border": "#30363d",
        "divider": "#21262d",
        "fg": "#f0f6fc",
        "fg2": "#c9d1d9",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "green": "#3fb950",
        "blue": "#58a6ff",
        "purple": "#a371f7",
    },
    "light": {
        "bg": "#ffffff",
        "card": "#f6f8fa",
        "card2": "#eef2f7",
        "accent_bg1": "#f3f6fb",
        "accent_bg2": "#f6f8fa",
        "inner": "#ffffff",
        "pill_bg": "#ffffff",
        "border": "#d0d7de",
        "divider": "#d8dee4",
        "fg": "#1f2328",
        "fg2": "#24292f",
        "muted": "#57606a",
        "subtle": "#6e7781",
        "green": "#1a7f37",
        "blue": "#0969da",
        "purple": "#8250df",
    },
}


def api_get(url: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Amoretzttiz-Bento-Generator/1.0",
    }
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_org_packages() -> list[dict[str, str]]:
    repos = api_get(f"https://api.github.com/orgs/{ORG}/repos?type=public&per_page=100")
    assert isinstance(repos, list)
    pkgs: list[dict[str, str]] = []
    for r in repos:
        name = r.get("name", "")
        if not name or name.startswith(".") or r.get("archived"):
            continue
        ver = "latest"
        try:
            rel = api_get(f"https://api.github.com/repos/{ORG}/{name}/releases/latest")
            if isinstance(rel, dict) and rel.get("tag_name"):
                ver = str(rel["tag_name"])
        except urllib.error.HTTPError:
            pass
        display, hint = KNOWN_META.get(name, (name.replace("-lazycat", "").title(), "oci"))
        pkgs.append(
            {
                "repo": name,
                "display": display,
                "hint": hint,
                "version": ver,
                "pushed": (r.get("pushed_at") or "")[:10],
            }
        )
    # Stable curated order first, then alphabetical for newly added repos
    order = list(KNOWN_META.keys())
    pkgs.sort(key=lambda x: (order.index(x["repo"]) if x["repo"] in order else 999, x["repo"]))
    return pkgs


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def render_top_svg(mode: str, app_count: int, synced_date: str) -> str:
    t = THEMES[mode]
    return f'''<svg viewBox="0 0 840 148" width="840" height="148" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Amoretzttiz Profile Header">
  <defs>
    <linearGradient id="hero-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card']}"/>
      <stop offset="100%" stop-color="{t['card2']}"/>
    </linearGradient>
  </defs>
  <!-- Left Hero Tile -->
  <rect x="0.5" y="0.5" width="547" height="147" rx="16" fill="url(#hero-{mode})" stroke="{t['border']}" stroke-width="1"/>
  <rect x="24" y="22" width="116" height="22" rx="11" fill="{t['pill_bg']}" stroke="{t['border']}"/>
  <circle cx="37" cy="33" r="3.5" fill="{t['green']}"/>
  <text x="48" y="37" fill="{t['fg2']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11">OPEN SOURCE</text>
  <text x="24" y="82" fill="{t['fg']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="28" font-weight="700" letter-spacing="-0.5">Amoretzttiz</text>
  <text x="24" y="108" fill="{t['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="13.5">Self-Hosting Automation · Container Packaging · Lightweight iOS Tools</text>
  <text x="24" y="130" fill="{t['subtle']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5">Building quiet, reproducible tools that run on their own.</text>

  <!-- Right Automation Tile -->
  <rect x="562.5" y="0.5" width="277" height="147" rx="16" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="584" y="30" fill="{t['muted']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" letter-spacing="0.8">AUTOMATION</text>
  <text x="584" y="76" fill="{t['fg']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="34" font-weight="700">{app_count}</text>
  <text x="{584 + (24 if app_count < 10 else 44)}" y="76" fill="{t['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="14">auto-synced apps</text>
  <rect x="584" y="94" width="234" height="1" fill="{t['divider']}"/>
  <circle cx="590" cy="116" r="4" fill="{t['green']}"/>
  <text x="602" y="120" fill="{t['fg2']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5">Daily OCI check · CI Green</text>
  <text x="584" y="137" fill="{t['subtle']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5">Synced {esc(synced_date)} UTC</text>
</svg>
'''


def render_org_svg(mode: str, pkgs: list[dict[str, str]]) -> str:
    t = THEMES[mode]
    cols = 3
    rows = max(1, (len(pkgs) + cols - 1) // cols)
    card_w = 256
    card_h = 54
    gap_x = 12
    gap_y = 12
    start_x = 24
    start_y = 86
    total_h = start_y + rows * card_h + (rows - 1) * gap_y + 38

    cards_svg: list[str] = []
    for idx, pkg in enumerate(pkgs):
        c = idx % cols
        r = idx // cols
        x = start_x + c * (card_w + gap_x)
        y = start_y + r * (card_h + gap_y)
        display = esc(pkg["display"])
        sub = esc(f"{pkg['version']} · {pkg['hint']}")
        cards_svg.append(
            f'  <rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="10" fill="{t["inner"]}" stroke="{t["border"]}"/>\n'
            f'  <text x="{x + 14}" y="{y + 23}" fill="{t["fg"]}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="13.5" font-weight="600">{display}</text>\n'
            f'  <text x="{x + 14}" y="{y + 42}" fill="{t["muted"]}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11">{sub}</text>'
        )

    footer_y = total_h - 14
    return f'''<svg viewBox="0 0 840 {total_h}" width="840" height="{total_h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="amoretzttiz-lzc Automated Packages">
  <defs>
    <linearGradient id="org-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['accent_bg1']}"/>
      <stop offset="100%" stop-color="{t['accent_bg2']}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="839" height="{total_h - 1}" rx="16" fill="url(#org-{mode})" stroke="{t['border']}" stroke-width="1"/>
  <text x="24" y="30" fill="{t['blue']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" letter-spacing="0.8">ORGANIZATION · AUTOMATED LPK RELEASES</text>
  <text x="24" y="56" fill="{t['fg']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="20" font-weight="700">{ORG}</text>
  <text x="24" y="75" fill="{t['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="12.5">Automated LazyCat LPK v2 packages with scheduled upstream tracking &amp; SHA256 verification</text>
{chr(10).join(cards_svg)}
  <text x="24" y="{footer_y}" fill="{t['subtle']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11">github.com/{ORG} →</text>
</svg>
'''


def render_safari_tile_svg(mode: str, tag: str, title: str, line1: str, line2: str, accent: str) -> str:
    t = THEMES[mode]
    return f'''<svg viewBox="0 0 412 126" width="412" height="126" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(title)}">
  <rect x="0.5" y="0.5" width="411" height="125" rx="16" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="22" y="29" fill="{t[accent]}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" letter-spacing="0.8">{esc(tag)}</text>
  <text x="22" y="57" fill="{t['fg']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="16.5" font-weight="700">{esc(title)}</text>
  <text x="22" y="81" fill="{t['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="12.5">{esc(line1)}</text>
  <text x="22" y="106" fill="{t['subtle']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11">{esc(line2)}</text>
</svg>
'''


def render_toolbox_svg(mode: str) -> str:
    t = THEMES[mode]
    pills = [
        ("Docker / OCI", 112),
        ("GitHub Actions", 124),
        ("Python", 78),
        ("TypeScript", 102),
        ("Linux", 74),
        ("Self-Hosting", 110),
        ("Automation", 104),
    ]
    x = 24
    parts: list[str] = []
    for label, w in pills:
        parts.append(
            f'  <rect x="{x}" y="42" width="{w}" height="28" rx="8" fill="{t["inner"]}" stroke="{t["border"]}"/>\n'
            f'  <text x="{x + w / 2:.1f}" y="60" text-anchor="middle" fill="{t["fg2"]}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5">{esc(label)}</text>'
        )
        x += w + 10
    return f'''<svg viewBox="0 0 840 88" width="840" height="88" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Toolbox">
  <rect x="0.5" y="0.5" width="839" height="87" rx="16" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="24" y="27" fill="{t['muted']}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" letter-spacing="0.8">TOOLBOX &amp; FOCUS</text>
{chr(10).join(parts)}
</svg>
'''


def render_readme(pkgs: list[dict[str, str]]) -> str:
    pkg_links = " · ".join(
        f'<a href="https://github.com/{ORG}/{p["repo"]}">{esc(p["display"])} <code>{esc(p["version"])}</code></a>'
        for p in pkgs
    )
    return f'''<p align="center">
  <a href="https://github.com/{ORG}">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/bento-top-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="./assets/bento-top-light.svg">
      <img width="100%" alt="Amoretzttiz Profile Header" src="./assets/bento-top-light.svg">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://github.com/{ORG}">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/bento-lzc-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="./assets/bento-lzc-light.svg">
      <img width="100%" alt="{ORG} Automated Packages" src="./assets/bento-lzc-light.svg">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://github.com/Amoretzttiz/bilingual-learning-assistant">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/bento-safari-1-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="./assets/bento-safari-1-light.svg">
      <img width="49%" alt="bilingual-learning-assistant" src="./assets/bento-safari-1-light.svg">
    </picture>
  </a>
  <a href="https://github.com/Amoretzttiz/safari-quick-navigation-bar">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/bento-safari-2-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="./assets/bento-safari-2-light.svg">
      <img width="49%" alt="safari-quick-navigation-bar" src="./assets/bento-safari-2-light.svg">
    </picture>
  </a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/bento-toolbox-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/bento-toolbox-light.svg">
    <img width="100%" alt="Toolbox and Focus" src="./assets/bento-toolbox-light.svg">
  </picture>
</p>

<p align="center">
  <samp>
    {pkg_links}
  </samp>
</p>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    pkgs = fetch_org_packages()
    synced = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    for mode in ("dark", "light"):
        (ASSETS / f"bento-top-{mode}.svg").write_text(
            render_top_svg(mode, len(pkgs), synced), encoding="utf-8"
        )
        (ASSETS / f"bento-lzc-{mode}.svg").write_text(
            render_org_svg(mode, pkgs), encoding="utf-8"
        )
        (ASSETS / f"bento-safari-1-{mode}.svg").write_text(
            render_safari_tile_svg(
                mode,
                "IOS SAFARI · EXTENSION",
                "bilingual-learning-assistant",
                "网页沉浸双语翻译、选词生词本与 YouTube 学习模式",
                "github.com/Amoretzttiz/bilingual-learning-assistant →",
                "purple",
            ),
            encoding="utf-8",
        )
        (ASSETS / f"bento-safari-2-{mode}.svg").write_text(
            render_safari_tile_svg(
                mode,
                "IOS SAFARI · UTILITY",
                "safari-quick-navigation-bar",
                "移动端网页快捷导航底栏、稍后读与页面效率工具",
                "github.com/Amoretzttiz/safari-quick-navigation-bar →",
                "blue",
            ),
            encoding="utf-8",
        )
        (ASSETS / f"bento-toolbox-{mode}.svg").write_text(
            render_toolbox_svg(mode), encoding="utf-8"
        )

    (ROOT / "README.md").write_text(render_readme(pkgs), encoding="utf-8")
    print(f"Generated Bento SVGs + README.md for {len(pkgs)} org packages (synced {synced} UTC)")


if __name__ == "__main__":
    main()
