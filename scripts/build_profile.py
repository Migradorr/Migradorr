#!/usr/bin/env python3
"""
Migradorr Luxury Obsidian SVG Generator (v3 - 8x Resolution Unicode Braille)
- 272x168 sub-pixel Unicode Braille dot-matrix (136x42 cells) with Bayer 4x4 dithering
- Luxury crimson / champagne-ivory / platinum color shading on pure obsidian void
- Clean eye socket mask + pixel-locked CSS blinking Migi eye & diagonal sheen
- 15 large luxury obsidian language cards (5x3 grid)
"""

import html
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
REF_IMAGE = ASSETS_DIR / "migi_ref.jpg"
OUTPUT_SVG = ASSETS_DIR / "profile_obsidian.svg"

EYE_REL_X = 0.612
EYE_REL_Y = 0.392

# Unicode Braille 2x4 sub-pixel bit offsets
BRAILLE_BITS = (
    (0, 0, 0x01), (0, 1, 0x02), (0, 2, 0x04), (0, 3, 0x40),
    (1, 0, 0x08), (1, 1, 0x10), (1, 2, 0x20), (1, 3, 0x80),
)

# 4x4 Ordered Bayer matrix (normalized 0..1) for smooth engraving-style shading
BAYER_4X4 = (
    (0 / 16,  8 / 16,  2 / 16, 10 / 16),
    (12 / 16, 4 / 16, 14 / 16,  6 / 16),
    (3 / 16, 11 / 16,  1 / 16,  9 / 16),
    (15 / 16, 7 / 16, 13 / 16,  5 / 16),
)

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


def quantize_migi_color(r: float, g: float, b: float, lum: float) -> str:
    if g > r + 4 and g > b + 12 and 50 < lum < 195:
        return "#a6b370"
    if r > g + 20 and r > b + 18:
        if lum > 135:
            return "#d46868"
        if lum > 72:
            return "#a84447"
        return "#782d31"
    if r > b + 14 and lum > 140:
        return "#e0ccb6"
    if lum > 195:
        return "#f4f7fa"
    if lum > 135:
        return "#c6cfd8"
    if lum > 75:
        return "#87929f"
    return "#56606d"


def build_braille_art(cell_cols: int = 136, cell_rows: int = 42, x0: float = 28.0, y0: float = 36.0, dy: float = 8.9) -> str:
    if not REF_IMAGE.exists():
        return (
            '  <text x="480" y="220" text-anchor="middle" class="mono" fill="#6e7681" font-size="12">'
            'Upload assets/migi_ref.jpg to render Braille Migi</text>'
        )

    px_w = cell_cols * 2
    px_h = cell_rows * 4

    img = Image.open(REF_IMAGE).convert("RGB")
    img = ImageEnhance.Contrast(img).enhance(1.18)
    img = ImageEnhance.Sharpness(img).enhance(1.30)
    img = img.resize((px_w, px_h), Image.Resampling.LANCZOS)
    pixels = img.load()

    braille_blank = "\u2800"
    svg_lines = []

    for row in range(cell_rows):
        y = y0 + row * dy
        runs = []
        curr_color = None
        curr_buf = []
        has_ink = False

        for col in range(cell_cols):
            # Mask out Migi's eye socket cleanly so only the animated vector eye renders there
            dx_eye = (col / cell_cols - EYE_REL_X) / 0.030
            dy_eye = (row / cell_rows - EYE_REL_Y) / 0.062
            if dx_eye * dx_eye + dy_eye * dy_eye < 1.0:
                char = braille_blank
                color = "NONE"
            else:
                mask = 0
                r_sum = g_sum = b_sum = l_sum = lit = 0.0

                for dx, dy_sub, bit in BRAILLE_BITS:
                    px = col * 2 + dx
                    py = row * 4 + dy_sub
                    r, g, b = pixels[px, py]
                    lum = 0.299 * r + 0.587 * g + 0.114 * b
                    if lum >= 16:
                        # Gamma lift + Bayer 4x4 ordered dithering for smooth luxury shading
                        val = (lum / 255.0) ** 0.72
                        threshold = BAYER_4X4[py & 3][px & 3] * 0.85
                        if val > threshold:
                            mask |= bit
                            r_sum += r
                            g_sum += g
                            b_sum += b
                            l_sum += lum
                            lit += 1.0

                if mask == 0:
                    char = braille_blank
                    color = "NONE"
                else:
                    char = chr(0x2800 | mask)
                    color = quantize_migi_color(r_sum / lit, g_sum / lit, b_sum / lit, l_sum / lit)
                    has_ink = True

            if color == curr_color:
                curr_buf.append(char)
            else:
                if curr_buf:
                    runs.append((curr_color, "".join(curr_buf)))
                curr_color = color
                curr_buf = [char]

        if curr_buf:
            runs.append((curr_color, "".join(curr_buf)))

        if not has_ink:
            continue

        parts = []
        for c, txt in runs:
            escaped = html.escape(txt)
            if c == "NONE":
                parts.append(escaped)
            else:
                parts.append(f'<tspan fill="{c}">{escaped}</tspan>')

        svg_lines.append(
            f'    <text x="{x0}" y="{y:.1f}" textLength="904" lengthAdjust="spacing" xml:space="preserve">{"".join(parts)}</text>'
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
    cell_rows = 42
    dy = 8.9
    braille_art = build_braille_art(cell_cols=136, cell_rows=cell_rows, x0=28.0, y0=36.0, dy=dy)
    cards_svg = render_large_cards()

    eye_x = round(28 + EYE_REL_X * 904, 1)
    eye_y = round(36 + EYE_REL_Y * (cell_rows * dy), 1)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 666" width="960" height="666" role="img" aria-label="Migradorr Obsidian Braille Edition">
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
    .braille-hero text {{
      font-family: 'DejaVu Sans Mono', 'Segoe UI Symbol', 'Apple Symbols', 'JetBrains Mono', Consolas, monospace;
      font-size: 9.2px;
      font-weight: 400;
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

  <!-- Massive Diagonal Unicode Braille Migi Canvas -->
  <g clip-path="url(#heroClip)">
    <g class="braille-hero">
{braille_art}
    </g>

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

  <!-- Minimalist Floating Editorial Signature -->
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
    print("Obsidian 8x Unicode Braille Migi SVG generated.")


if __name__ == "__main__":
    main()
