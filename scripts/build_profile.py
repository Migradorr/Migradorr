#!/usr/bin/env python3
"""
Migradorr Luxury Obsidian SVG Generator
- Full-width massive diagonal ASCII Migi forearm (148x46) from assets/migi_ref.jpg
- Realistic CSS blinking Migi eye + subtle diagonal champagne/platinum sheen
- 15 large luxury obsidian language cards (5x3 grid), zero telemetry clutter
"""

import html
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
REF_IMAGE = ASSETS_DIR / "migi_ref.jpg"
OUTPUT_SVG = ASSETS_DIR / "profile_obsidian.svg"

ASCII_RAMP = "  .,:;i1tfLCG08@"

# Top 15 popular languages: (Name, Domain Label, Luxury Accent)
TOP_15_LANGUAGES = [
    ("Python", "AI · AUTOMATION", "#c6b283"),
    ("C++", "ENGINE · SYSTEMS", "#c6b283"),
    ("C", "KERNEL · CORE", "#a8b3be"),
    ("Rust", "SAFE SYSTEMS", "#b85656"),
    ("JavaScript", "WEB · RUNTIME", "#c6b283"),
    ("TypeScript", "TYPED WEB", "#72a8b8"),
    ("Java", "ENTERPRISE · JVM", "#b85656"),
    ("C#", ".NET · ARCHITECTURE", "#a8b3be"),
    ("Go", "CLOUD · CONCURRENCY", "#72a8b8"),
    ("SQL", "DATA · QUERIES", "#c6b283"),
    ("Bash / Shell", "OS · SCRIPTING", "#72a8b8"),
    ("Kotlin", "MOBILE · JVM", "#a8b3be"),
    ("Swift", "APPLE SYSTEMS", "#b85656"),
    ("PHP", "BACKEND WEB", "#a8b3be"),
    ("Ruby", "SCRIPTING · WEB", "#b85656"),
]


def quantize_migi_color(r: int, g: int, b: int, lum: float) -> str:
    """Luxury obsidian palette: pure black void, platinum blades, rich crimson tendons, warm ivory highlights."""
    if lum < 18:
        return ""
    # Migi's olive-gold iris
    if g > r + 4 and g > b + 12 and 60 < lum < 190:
        return "#a6b370"
    # Rich dark crimson muscle fibers
    if r > g + 26 and r > b + 24:
        if lum > 145:
            return "#c45b5b"
        if lum > 85:
            return "#94393b"
        return "#5e2225"
    # Warm ivory / sinew highlights
    if r > b + 16 and lum > 150:
        return "#d8c4ae"
    # Razor-sharp platinum-white blades
    if lum > 205:
        return "#f2f5f8"
    if lum > 150:
        return "#bcc6d0"
    if lum > 90:
        return "#76818e"
    return "#3d4550"


def build_massive_ascii(cols: int = 148, rows: int = 46, x0: float = 26.0, y0: float = 36.0, dy: float = 8.2) -> str:
    if not REF_IMAGE.exists():
        return (
            '  <text x="480" y="220" text-anchor="middle" class="mono" fill="#6e7681" font-size="12">'
            'Upload assets/migi_ref.jpg to render diagonal ASCII Migi</text>'
        )

    img = Image.open(REF_IMAGE).convert("RGB")
    img = ImageEnhance.Contrast(img).enhance(1.22)
    img = ImageEnhance.Sharpness(img).enhance(1.30)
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
            color = quantize_migi_color(r, g, b, lum)
            if not color:
                char = " "
                color = "NONE"
            else:
                char = ASCII_RAMP[max(1, int((lum / 255.0) * ramp_len))]

            if color == curr_color:
                curr_buf.append(char)
            else:
                if curr_buf:
                    runs.append((curr_color, "".join(curr_buf)))
                curr_color = color
                curr_buf = [char]

        if curr_buf:
            runs.append((curr_color, "".join(curr_buf)))

        # Skip completely empty rows
        if all(c == "NONE" for c, _ in runs):
            continue

        parts = []
        for c, txt in runs:
            escaped = html.escape(txt)
            if c == "NONE":
                parts.append(escaped)
            else:
                parts.append(f'<tspan fill="{c}">{escaped}</tspan>')

        svg_lines.append(
            f'    <text x="{x0}" y="{y:.1f}" xml:space="preserve">{"".join(parts)}</text>'
        )

    return "\n".join(svg_lines)


def render_large_cards() -> str:
    cols = 5
    x0 = 28
    y0 = 466
    card_w = 172
    card_h = 54
    step_x = 183
    step_y = 62

    cards = []
    for idx, (lang, domain, accent) in enumerate(TOP_15_LANGUAGES[:15]):
        row = idx // cols
        col = idx % cols
        cx = x0 + col * step_x
        cy = y0 + row * step_y
        num = f"{idx + 1:02d}"

        cards.append(
            f'  <g class="lang-card">\n'
            f'    <rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="9" fill="url(#cardGrad)" stroke="#1f2530" stroke-width="1" />\n'
            f'    <rect x="{cx + 14}" y="{cy + 1}" width="26" height="2" rx="1" fill="{accent}" opacity="0.9" />\n'
            f'    <text x="{cx + 14}" y="{cy + 27}" class="sans" fill="#f0f4f8" font-size="14" font-weight="600" letter-spacing="0.3">{html.escape(lang)}</text>\n'
            f'    <text x="{cx + 14}" y="{cy + 42}" class="mono" fill="#656f7c" font-size="8.2" letter-spacing="1.2">{html.escape(domain)}</text>\n'
            f'    <text x="{cx + card_w - 13}" y="{cy + 26}" text-anchor="end" class="mono" fill="#323945" font-size="9.5" font-weight="600">{num}</text>\n'
            f'  </g>'
        )
    return "\n".join(cards)


def render_svg() -> str:
    ascii_art = build_massive_ascii(cols=148, rows=46, x0=26.0, y0=36.0, dy=8.2)
    cards_svg = render_large_cards()

    # Migi's eye center on the 906x377 diagonal forearm canvas
    eye_x = 581
    eye_y = 184

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 666" width="960" height="666" role="img" aria-label="Migradorr Obsidian Edition">
  <defs>
    <linearGradient id="obsidianBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050609" />
      <stop offset="55%" stop-color="#090c11" />
      <stop offset="100%" stop-color="#0c1017" />
    </linearGradient>
    <linearGradient id="cardGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#10151e" />
      <stop offset="100%" stop-color="#090c11" />
    </linearGradient>
    <linearGradient id="goldEdge" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#c6b283" stop-opacity="0" />
      <stop offset="50%" stop-color="#c6b283" stop-opacity="0.45" />
      <stop offset="100%" stop-color="#c6b283" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="diagSheen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#c6b283" stop-opacity="0" />
      <stop offset="48%" stop-color="#e8dcc0" stop-opacity="0.09" />
      <stop offset="52%" stop-color="#ffffff" stop-opacity="0.11" />
      <stop offset="100%" stop-color="#c6b283" stop-opacity="0" />
    </linearGradient>
    <radialGradient id="eyeAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#d8e3b0" stop-opacity="0.85" />
      <stop offset="45%" stop-color="#c6b283" stop-opacity="0.28" />
      <stop offset="100%" stop-color="#c6b283" stop-opacity="0" />
    </radialGradient>
    <clipPath id="heroClip">
      <rect x="2" y="2" width="956" height="422" rx="13" />
    </clipPath>
  </defs>

  <style>
    .sans {{
      font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif;
    }}
    .mono {{
      font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
    }}
    .ascii-hero text {{
      font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, monospace;
      font-size: 10.2px;
      font-weight: 600;
    }}
    .migi-eye {{
      transform-box: fill-box;
      transform-origin: center;
      animation: naturalBlink 5.6s ease-in-out infinite;
    }}
    .eye-aura-pulse {{
      animation: auraBreathe 3.8s ease-in-out infinite;
    }}
    .sheen-sweep {{
      animation: sweepAcross 7.5s ease-in-out infinite;
    }}
    @keyframes naturalBlink {{
      0%, 42%, 49%, 54%, 100% {{ transform: scaleY(1); }}
      45.5% {{ transform: scaleY(0.05); }}
      51.5% {{ transform: scaleY(0.08); }}
    }}
    @keyframes auraBreathe {{
      0%, 100% {{ opacity: 0.9; }}
      50% {{ opacity: 0.45; }}
    }}
    @keyframes sweepAcross {{
      0% {{ transform: translateX(-980px); }}
      45%, 100% {{ transform: translateX(980px); }}
    }}
  </style>

  <!-- Outer Obsidian Luxury Frame -->
  <rect x="1" y="1" width="958" height="664" rx="14" fill="url(#obsidianBg)" stroke="#1f2530" stroke-width="1" />
  <rect x="180" y="1" width="600" height="1.2" fill="url(#goldEdge)" />

  <!-- Massive Diagonal ASCII Migi Hero Canvas -->
  <g clip-path="url(#heroClip)">
    <g class="ascii-hero">
{ascii_art}
    </g>

    <!-- Subtle Luxury Specular Light Sweep -->
    <polygon class="sheen-sweep" points="-120,0 160,0 40,424 -240,424" fill="url(#diagSheen)" />

    <!-- Animated Blinking Migi Eye -->
    <circle class="eye-aura-pulse" cx="{eye_x}" cy="{eye_y}" r="26" fill="url(#eyeAura)" />
    <g class="migi-eye">
      <ellipse cx="{eye_x}" cy="{eye_y}" rx="13.5" ry="11" fill="#e6ebd8" stroke="#14181f" stroke-width="1.8" />
      <circle cx="{eye_x}" cy="{eye_y}" r="7.2" fill="#8b9658" stroke="#1c2118" stroke-width="1" />
      <circle cx="{eye_x}" cy="{eye_y}" r="3.4" fill="#07090c" />
      <circle cx="{eye_x - 2.4}" cy="{eye_y - 2.2}" r="1.4" fill="#ffffff" />
    </g>
  </g>

  <!-- Minimalist Floating Editorial Signature (Top-Left Negative Space) -->
  <text x="32" y="44" class="sans" fill="#f3f4f6" font-size="16" font-weight="600" letter-spacing="6.5">MIGRADORR</text>
  <rect x="32" y="54" width="34" height="1.5" fill="#c6b283" />
  <text x="76" y="58.5" class="mono" fill="#6e7681" font-size="9.5" letter-spacing="3">ATABERK</text>

  <!-- Section Divider -->
  <line x1="1" y1="424" x2="959" y2="424" stroke="#1b2029" stroke-width="1" />
  <rect x="28" y="423.5" width="90" height="1.5" fill="#c6b283" opacity="0.7" />

  <!-- Bottom Section: 15 Large Luxury Language Cards -->
  <text x="28" y="450" class="mono" fill="#c6b283" font-size="9.5" font-weight="600" letter-spacing="3">CORE LANGUAGES</text>
  <text x="932" y="450" text-anchor="end" class="mono" fill="#484f58" font-size="9" letter-spacing="2">01 — 15</text>

{cards_svg}
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_SVG.write_text(render_svg(), encoding="utf-8")
    print("Luxury diagonal Migi + 15 large cards SVG generated.")


if __name__ == "__main__":
    main()
