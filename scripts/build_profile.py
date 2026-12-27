#!/usr/bin/env python3
"""
Migradorr Elite Obsidian Profile SVG Generator
- High-density color-shaded ASCII art from assets/migi_ref.jpg (Pillow)
- CSS-animated blinking Migi eye & subtle light sweep
- Live GitHub API telemetry + 14-day activity wave
- 35 individual luxury obsidian language cards (7x5 grid)
"""

import html
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageEnhance

USERNAME = "Migradorr"
ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
REF_IMAGE = ASSETS_DIR / "migi_ref.jpg"
OUTPUT_SVG = ASSETS_DIR / "profile_obsidian.svg"
TZ_TR = timezone(timedelta(hours=3))

ASCII_RAMP = "  .,:;i1tfLCG08@"

# 35 popular languages with restrained obsidian-luxury category accents
LANGUAGE_CARDS = [
    ("Python", "#72a8b8"), ("C++", "#c6b283"), ("C", "#c6b283"), ("Rust", "#b85656"),
    ("Go", "#72a8b8"), ("JavaScript", "#c6b283"), ("TypeScript", "#72a8b8"),
    ("Java", "#b85656"), ("C#", "#8b949e"), ("Kotlin", "#8b949e"), ("Swift", "#b85656"),
    ("Dart", "#72a8b8"), ("PHP", "#8b949e"), ("Ruby", "#b85656"),
    ("SQL", "#c6b283"), ("Bash / Shell", "#72a8b8"), ("PowerShell", "#5f7a94"),
    ("HTML / CSS", "#c6b283"), ("Lua", "#5f7a94"), ("Zig", "#c6b283"), ("Assembly", "#b85656"),
    ("R", "#72a8b8"), ("MATLAB", "#c6b283"), ("Julia", "#8b949e"), ("Scala", "#b85656"),
    ("Perl", "#5f7a94"), ("Haskell", "#8b949e"), ("Elixir", "#8b949e"),
    ("Objective-C", "#5f7a94"), ("Groovy", "#72a8b8"), ("Clojure", "#72a8b8"),
    ("Erlang", "#b85656"), ("Fortran", "#8b949e"), ("Solidity", "#c6b283"), ("SAS", "#5f7a94"),
]


def gh_get(path: str):
    url = f"https://api.github.com{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-obsidian-bot",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
        return None


def collect_telemetry() -> dict:
    user = gh_get(f"/users/{USERNAME}") or {}
    repos = gh_get(f"/users/{USERNAME}/repos?per_page=100&sort=pushed") or []
    events = gh_get(f"/users/{USERNAME}/events/public?per_page=100") or []

    public_repos = int(user.get("public_repos", len(repos)))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if isinstance(r, dict))

    own_repos = [
        r for r in repos
        if isinstance(r, dict)
        and not r.get("fork")
        and r.get("name", "").lower() != USERNAME.lower()
    ]

    now = datetime.now(TZ_TR)
    day_keys = [(now - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(13, -1, -1)]
    day_counts = {k: 0 for k in day_keys}
    recent_commits = 0

    for ev in events:
        if not isinstance(ev, dict):
            continue
        created = ev.get("created_at", "")
        if not created:
            continue
        try:
            dt = datetime.fromisoformat(created.replace("Z", "+00:00")).astimezone(TZ_TR)
            dkey = dt.strftime("%Y-%m-%d")
        except ValueError:
            continue

        if ev.get("type") == "PushEvent":
            commits = len(ev.get("payload", {}).get("commits", [])) or 1
            recent_commits += commits
            if dkey in day_counts:
                day_counts[dkey] += commits
        elif dkey in day_counts:
            day_counts[dkey] += 1

    series = [day_counts[k] for k in day_keys]
    top_systems = [
        {
            "name": r.get("name", "unknown"),
            "lang": r.get("language") or "Code",
            "stars": int(r.get("stargazers_count", 0)),
        }
        for r in own_repos[:3]
    ]

    return {
        "public_repos": public_repos,
        "total_stars": total_stars,
        "recent_commits": recent_commits,
        "series": series,
        "peak_day": max(series) if series else 0,
        "top_systems": top_systems,
        "synced_time": now.strftime("%H:%M TRT"),
    }


def quantize_luxury_color(r: int, g: int, b: int, lum: float) -> str:
    if lum < 40:
        return "#1f2630"
    if r > g + 22 and r > b + 20:
        return "#c46666" if lum > 135 else "#9a4545"
    if b > r + 15 and g > r + 10:
        return "#5d9aa8" if lum > 155 else "#365f6b"
    if lum > 205:
        return "#e6edf3"
    if lum > 150:
        return "#a8b3be"
    if lum > 95:
        return "#6b7684"
    return "#3b434f"


def build_ascii_svg_rows(cols: int = 78, rows: int = 42, x0: int = 24, y0: int = 74, dy: float = 6.8) -> str:
    if not REF_IMAGE.exists():
        return (
            f'  <text x="{x0 + 18}" y="{y0 + 130}" class="mono" fill="#6e7681" font-size="10.5">'
            f'Upload assets/migi_ref.jpg to render ASCII</text>'
        )

    img = Image.open(REF_IMAGE).convert("RGB")
    img = ImageEnhance.Contrast(img).enhance(1.28)
    img = ImageEnhance.Sharpness(img).enhance(1.35)
    img = img.resize((cols, rows), Image.Resampling.LANCZOS)

    ramp_len = len(ASCII_RAMP) - 1
    svg_lines = []

    for row_idx in range(rows):
        y = y0 + row_idx * dy
        runs = []
        curr_color = None
        curr_buf = []

        for col_idx in range(cols):
            r, g, b = img.getpixel((col_idx, row_idx))
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            char = ASCII_RAMP[int((lum / 255.0) * ramp_len)]
            color = quantize_luxury_color(r, g, b, lum)

            if color == curr_color:
                curr_buf.append(char)
            else:
                if curr_buf:
                    runs.append((curr_color, "".join(curr_buf)))
                curr_color = color
                curr_buf = [char]

        if curr_buf:
            runs.append((curr_color, "".join(curr_buf)))

        tspans = "".join(
            f'<tspan fill="{c}">{html.escape(txt)}</tspan>' for c, txt in runs
        )
        svg_lines.append(
            f'    <text x="{x0}" y="{y:.1f}" xml:space="preserve">{tspans}</text>'
        )

    return "\n".join(svg_lines)


def build_smooth_curve(series: list[int], x0: float, y0: float, w: float, h: float):
    n = len(series)
    max_val = max(max(series), 1)
    pts = []
    for i, val in enumerate(series):
        x = x0 + (i / max(1, n - 1)) * w
        norm = val / max_val
        y = (y0 + h) - (norm * (h - 12) + 5)
        pts.append((round(x, 1), round(y, 1)))

    line_d = f"M {pts[0][0]},{pts[0][1]}"
    for i in range(n - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        cx = round((x1 + x2) / 2, 1)
        line_d += f" C {cx},{y1} {cx},{y2} {x2},{y2}"

    area_d = f"{line_d} L {pts[-1][0]},{y0 + h} L {pts[0][0]},{y0 + h} Z"
    return line_d, area_d, pts[-1][0], pts[-1][1]


def render_language_cards() -> str:
    cols = 7
    x0 = 25
    y0 = 408
    card_w = 122
    card_h = 30
    step_x = 131
    step_y = 38

    cards = []
    for idx, (lang, accent) in enumerate(LANGUAGE_CARDS[:35]):
        row = idx // cols
        col = idx % cols
        cx = x0 + col * step_x
        cy = y0 + row * step_y
        num = f"{idx + 1:02d}"
        cards.append(
            f'  <rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="6" fill="#0b0f16" stroke="#1e2530" stroke-width="1" />\n'
            f'  <rect x="{cx + 1}" y="{cy + 7}" width="2.5" height="16" rx="1.2" fill="{accent}" />\n'
            f'  <text x="{cx + 12}" y="{cy + 19}" class="mono" fill="#e6edf3" font-size="10.2" font-weight="500">{html.escape(lang)}</text>\n'
            f'  <text x="{cx + card_w - 8}" y="{cy + 18.5}" text-anchor="end" class="mono" fill="#3f4752" font-size="8.2">{num}</text>'
        )
    return "\n".join(cards)


def render_svg(data: dict) -> str:
    ascii_block = build_ascii_svg_rows(cols=78, rows=42, x0=24, y0=74, dy=6.8)
    line_d, area_d, last_x, last_y = build_smooth_curve(
        data["series"], x0=408, y0=176, w=522, h=74
    )
    lang_cards_svg = render_language_cards()

    sys_cards = []
    for idx, item in enumerate(data["top_systems"][:3]):
        sx = 408 + idx * 178
        rname = html.escape(item["name"][:18])
        rlang = html.escape(item["lang"])
        star_txt = f' · ★ {item["stars"]}' if item["stars"] > 0 else ""
        sys_cards.append(
            f'  <rect x="{sx}" y="302" width="166" height="50" rx="7" fill="#0d1117" stroke="#1e242d" stroke-width="1" />\n'
            f'  <text x="{sx + 12}" y="323" class="mono" fill="#e6edf3" font-size="11" font-weight="600">{rname}</text>\n'
            f'  <text x="{sx + 12}" y="340" class="mono" fill="#6e7681" font-size="9.5">{rlang}{star_txt}</text>'
        )

    eye_x = 236
    eye_y = 171

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 612" width="960" height="612" role="img" aria-label="Migradorr Obsidian Profile">
  <defs>
    <linearGradient id="obsidianBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#07090d" />
      <stop offset="100%" stop-color="#0d1117" />
    </linearGradient>
    <linearGradient id="waveFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#72a8b8" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#72a8b8" stop-opacity="0.0" />
    </linearGradient>
    <linearGradient id="sweepGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#72a8b8" stop-opacity="0" />
      <stop offset="50%" stop-color="#72a8b8" stop-opacity="0.11" />
      <stop offset="100%" stop-color="#72a8b8" stop-opacity="0" />
    </linearGradient>
    <radialGradient id="eyeGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#d4e6b5" stop-opacity="0.85" />
      <stop offset="45%" stop-color="#72a8b8" stop-opacity="0.35" />
      <stop offset="100%" stop-color="#72a8b8" stop-opacity="0" />
    </radialGradient>
    <clipPath id="asciiClip">
      <rect x="14" y="60" width="356" height="302" rx="8" />
    </clipPath>
  </defs>

  <style>
    .sans {{
      font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif;
    }}
    .mono {{
      font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
    }}
    .ascii-art text {{
      font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, monospace;
      font-size: 6.75px;
      font-weight: 600;
    }}
    .migi-eye-blink {{
      transform-box: fill-box;
      transform-origin: center;
      animation: migiBlink 5.2s ease-in-out infinite;
    }}
    .migi-sweep {{
      animation: lightSweep 6.8s linear infinite;
    }}
    .pulse-ring {{
      transform-box: fill-box;
      transform-origin: center;
      animation: ringExpand 2.8s cubic-bezier(0.22, 1, 0.36, 1) infinite;
    }}
    @keyframes migiBlink {{
      0%, 44%, 52%, 100% {{ transform: scaleY(1); opacity: 0.95; }}
      47%, 49% {{ transform: scaleY(0.06); opacity: 0.3; }}
    }}
    @keyframes lightSweep {{
      0% {{ transform: translateY(30px); }}
      100% {{ transform: translateY(370px); }}
    }}
    @keyframes ringExpand {{
      0% {{ transform: scale(1); opacity: 0.75; }}
      100% {{ transform: scale(2.8); opacity: 0; }}
    }}
  </style>

  <!-- Outer Obsidian Frame -->
  <rect x="1" y="1" width="958" height="610" rx="14" fill="url(#obsidianBg)" stroke="#21262d" stroke-width="1" />

  <!-- Top Editorial Header -->
  <line x1="1" y1="52" x2="959" y2="52" stroke="#1b2028" stroke-width="1" />
  <text x="28" y="32" class="sans" fill="#f0f4f8" font-size="13.5" font-weight="600" letter-spacing="4.5">MIGRADORR</text>
  <line x1="166" y1="20" x2="166" y2="34" stroke="#262c36" stroke-width="1" />
  <text x="180" y="31.5" class="mono" fill="#6e7681" font-size="10" letter-spacing="2">ATABERK // ARCHIVE</text>

  <circle cx="764" cy="27.5" r="3" fill="#72a8b8" />
  <circle class="pulse-ring" cx="764" cy="27.5" r="3" fill="none" stroke="#72a8b8" stroke-width="1" />
  <text x="776" y="31.5" class="mono" fill="#8b949e" font-size="9.5" letter-spacing="1.8">ISTANBUL</text>
  <text x="932" y="31.5" text-anchor="end" class="mono" fill="#c9d1d9" font-size="10">{html.escape(data["synced_time"])}</text>

  <!-- Left Panel: Ultra-Detailed Shaded ASCII Shinichi & Migi -->
  <rect x="14" y="60" width="356" height="302" rx="8" fill="#06080b" stroke="#1b2028" stroke-width="1" />
  <g clip-path="url(#asciiClip)">
    <g class="ascii-art">
{ascii_block}
    </g>
    <rect class="migi-sweep" x="14" y="0" width="356" height="28" fill="url(#sweepGrad)" />
    <g class="migi-eye-blink">
      <circle cx="{eye_x}" cy="{eye_y}" r="14" fill="url(#eyeGlow)" />
      <ellipse cx="{eye_x}" cy="{eye_y}" rx="6.2" ry="5.4" fill="#d9e4cc" stroke="#161b22" stroke-width="1.2" />
      <circle cx="{eye_x}" cy="{eye_y}" r="2.7" fill="#0b0e12" />
      <circle cx="{eye_x - 1.4}" cy="{eye_y - 1.3}" r="1" fill="#ffffff" />
    </g>
  </g>

  <!-- Vertical Split Divider -->
  <line x1="384" y1="52" x2="384" y2="372" stroke="#1b2028" stroke-width="1" />

  <!-- Right Panel Row 1: 3 Swiss-Grid KPIs -->
  <line x1="384" y1="136" x2="959" y2="136" stroke="#1b2028" stroke-width="1" />
  <line x1="576" y1="52" x2="576" y2="136" stroke="#1b2028" stroke-width="1" />
  <line x1="768" y1="52" x2="768" y2="136" stroke="#1b2028" stroke-width="1" />

  <text x="408" y="78" class="mono" fill="#6e7681" font-size="9" letter-spacing="2">REPOSITORIES</text>
  <text x="408" y="114" class="sans" fill="#f0f4f8" font-size="26" font-weight="300">{data["public_repos"]}</text>

  <text x="600" y="78" class="mono" fill="#6e7681" font-size="9" letter-spacing="2">RECENT COMMITS</text>
  <text x="600" y="114" class="sans" fill="#f0f4f8" font-size="26" font-weight="300">{data["recent_commits"]}</text>

  <text x="792" y="78" class="mono" fill="#6e7681" font-size="9" letter-spacing="2">TOTAL STARS</text>
  <text x="792" y="114" class="sans" fill="#c6b283" font-size="26" font-weight="300">{data["total_stars"]}</text>

  <!-- Right Panel Row 2: 14-Day Activity Telemetry -->
  <text x="408" y="160" class="mono" fill="#6e7681" font-size="9" letter-spacing="2">14-DAY ACTIVITY PULSE</text>
  <text x="930" y="160" text-anchor="end" class="mono" fill="#72a8b8" font-size="9" letter-spacing="1.2">PEAK {data["peak_day"]} / DAY</text>

  <line x1="408" y1="176" x2="930" y2="176" stroke="#151a21" stroke-width="1" stroke-dasharray="2 4" />
  <line x1="408" y1="213" x2="930" y2="213" stroke="#151a21" stroke-width="1" stroke-dasharray="2 4" />
  <line x1="408" y1="250" x2="930" y2="250" stroke="#1b2028" stroke-width="1" />

  <path d="{area_d}" fill="url(#waveFill)" />
  <path d="{line_d}" fill="none" stroke="#72a8b8" stroke-width="1.65" stroke-linecap="round" />
  <circle cx="{last_x}" cy="{last_y}" r="3.2" fill="#f0f4f8" />
  <circle class="pulse-ring" cx="{last_x}" cy="{last_y}" r="3.2" fill="none" stroke="#72a8b8" stroke-width="1.1" />

  <!-- Right Panel Row 3: Active Systems -->
  <line x1="384" y1="272" x2="959" y2="272" stroke="#1b2028" stroke-width="1" />
  <text x="408" y="292" class="mono" fill="#6e7681" font-size="9" letter-spacing="2">ACTIVE REPOSITORIES</text>
{chr(10).join(sys_cards)}

  <!-- Bottom Section: 35 Individual Language Cards -->
  <line x1="1" y1="372" x2="959" y2="372" stroke="#1b2028" stroke-width="1" />
  <text x="25" y="395" class="mono" fill="#e6edf3" font-size="9.5" font-weight="600" letter-spacing="2.2">LANGUAGE MATRIX // 35</text>
  <text x="935" y="395" text-anchor="end" class="mono" fill="#484f58" font-size="9" letter-spacing="1.5">35 MODULES</text>
{lang_cards_svg}
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    data = collect_telemetry()
    OUTPUT_SVG.write_text(render_svg(data), encoding="utf-8")
    print("Obsidian profile SVG with 35 cards generated:", data["synced_time"])


if __name__ == "__main__":
    main()
