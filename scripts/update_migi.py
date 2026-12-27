#!/usr/bin/env python3
"""
Migi Live Interactive Terminal Generator for GitHub Profile README (Migradorr)
Zero external dependencies (Python 3 stdlib only).
"""

import html
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / "migi_state.json"
ASSETS_DIR = ROOT / "assets"
SVG_FILE = ASSETS_DIR / "migi_terminal.svg"

TZ_TR = timezone(timedelta(hours=3))

STAGES = [
    (0, "Lv.1 // Larva"),
    (100, "Lv.2 // Sag El Simbiyozu"),
    (250, "Lv.3 // Bicak Formu"),
    (500, "Lv.4 // Tam Senkronizasyon"),
    (1000, "Lv.5 // Alfa Parazit"),
]

SLEEP_AFTER_HOURS = 18

MOOD_META = {
    "FED": {
        "label": "BESLENDI // VERI ISLENIYOR",
        "accent": "#5ba3b0",
        "eye_color": "#7ee787",
        "quote": "Ilginctir... bu veri paketi oldukca besleyici.",
        "ascii": [
            r'         .-""""""-.         ',
            r"       .'   ____   '.       ",
            r"      /   .' __ '.   \      ",
            r"     |   /  (◉◉)  \   |     ",
            r"     |   \  '__'  /   |     ",
            r"      \   '._  _.'   /      ",
            r"     /|'.   `--`   .'|\     ",
            r"    / |  '-.____.-'  | \    ",
            r"   /__|    / || \    |__\   ",
            r"      |___/  ||  \___|      ",
        ],
    },
    "AWAKE": {
        "label": "UYANIK // AKTIF GOZLEM",
        "accent": "#5ba3b0",
        "eye_color": "#5ba3b0",
        "quote": "Shinichi, biri profilimizi inceliyor.",
        "ascii": [
            r"            /\              ",
            r"           /  \    /\       ",
            r"      ____/    \__/  \      ",
            r"    .'    .------.    '.    ",
            r"   /     /  (◉)   \     \   ",
            r"  |     |  '----'  |     |  ",
            r"   \     \________/     /   ",
            r"    '.      ||||      .'    ",
            r"      '----/||||\----'      ",
            r"          / |||| \          ",
        ],
    },
    "SCAN": {
        "label": "ALARM // PARAZIT TARAMASI",
        "accent": "#c94a4a",
        "eye_color": "#ff6b6b",
        "quote": "300 metre icinde baska bir tur tespit edildi.",
        "ascii": [
            r"        /\        /\        ",
            r"       /  \  /\  /  \       ",
            r"      /    \/  \/    \      ",
            r"     |   .--------.   |     ",
            r"     |  /  <(◉)>   \  |     ",
            r"     |  \  '----'  /  |     ",
            r"      \  '--------'  /      ",
            r"       \    /||\    /       ",
            r"        \__/ || \__/        ",
            r"            /||\            ",
        ],
    },
    "SLEEP": {
        "label": "UYKU MODU // BEKLEMEDE",
        "accent": "#8b949e",
        "eye_color": "#6e7681",
        "quote": "Zzz... 18 saattir kimse ugramadi, uyku dongusundeyim.",
        "ascii": [
            r"                            ",
            r"         .--------.    z    ",
            r"       .'          '. z     ",
            r"      /    ______    \      ",
            r"     |    (______)    |     ",
            r"     |                |     ",
            r"      \   '------'   /      ",
            r"       '.    ||    .'       ",
            r"         '---||---'         ",
            r"             ||             ",
        ],
    },
}


def default_state() -> dict:
    now = datetime.now(TZ_TR)
    stamp = now.strftime("%Y-%m-%d %H:%M TRT")
    return {
        "xp": 35,
        "feeds": 1,
        "wakes": 1,
        "scans": 1,
        "mood": "AWAKE",
        "last_visitor": "Migradorr",
        "last_action": "system_boot",
        "last_updated": stamp,
        "last_interaction": now.isoformat(timespec="seconds"),
        "history": [
            f"{now.strftime('%H:%M')} | @Migradorr -> Migi cekirdegi baslatildi"
        ],
    }


def load_state() -> dict:
    defaults = default_state()
    if STATE_FILE.exists():
        try:
            data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            for k, v in defaults.items():
                data.setdefault(k, v)
            return data
        except (json.JSONDecodeError, OSError):
            pass
    return defaults


def save_state(state: dict) -> None:
    STATE_FILE.write_text(
        json.dumps(state, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def get_stage_info(xp: int) -> tuple[int, str, int, int]:
    current_idx = 0
    for i, (threshold, _) in enumerate(STAGES):
        if xp >= threshold:
            current_idx = i
    level = current_idx + 1
    stage_name = STAGES[current_idx][1]
    base_xp = STAGES[current_idx][0]
    next_xp = STAGES[current_idx + 1][0] if current_idx + 1 < len(STAGES) else base_xp + 500
    progress = min(100, int(((xp - base_xp) / max(1, next_xp - base_xp)) * 100))
    return level, stage_name, next_xp, progress


def _parse_last_interaction(state: dict) -> datetime | None:
    raw = state.get("last_interaction")
    if raw:
        try:
            dt = datetime.fromisoformat(str(raw))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=TZ_TR)
            return dt
        except (ValueError, TypeError):
            pass
    # Eski state dosyalariyla geriye donuk uyumluluk
    legacy = str(state.get("last_updated", ""))
    try:
        return datetime.strptime(legacy.replace(" TRT", ""), "%Y-%m-%d %H:%M").replace(tzinfo=TZ_TR)
    except ValueError:
        return None


def process_event(state: dict) -> tuple[dict, str]:
    event_name = os.environ.get("GITHUB_EVENT_NAME", "manual")
    issue_title = os.environ.get("ISSUE_TITLE", "").strip().upper()
    author = os.environ.get("ISSUE_AUTHOR", "Migradorr").strip() or "Migradorr"
    now = datetime.now(TZ_TR)
    ts_short = now.strftime("%H:%M")
    ts_full = now.strftime("%Y-%m-%d %H:%M TRT")

    reply_msg = "Migi durumu guncellendi."

    if event_name == "issues" and issue_title:
        if "[MIGI:FEED]" in issue_title:
            state["xp"] += 15
            state["feeds"] += 1
            state["mood"] = "FED"
            state["last_visitor"] = author
            state["last_action"] = "feed"
            entry = f"{ts_short} | @{author} -> +15 XP veri besledi"
            reply_msg = f"Veri paketi alindi, @{author}. (+15 XP) — *\"Ilginctir... bu kod parcasi oldukca besleyici.\"*"
        elif "[MIGI:WAKE]" in issue_title:
            state["xp"] += 10
            state["wakes"] += 1
            state["mood"] = "AWAKE"
            state["last_visitor"] = author
            state["last_action"] = "wake"
            entry = f"{ts_short} | @{author} -> Migi'yi uyandirdi"
            reply_msg = f"Uyandim, @{author}. (+10 XP) — *\"Shinichi, @{author} profilimizi inceliyor.\"*"
        elif "[MIGI:SCAN]" in issue_title:
            state["xp"] += 20
            state["scans"] += 1
            state["mood"] = "SCAN"
            state["last_visitor"] = author
            state["last_action"] = "scan"
            entry = f"{ts_short} | @{author} -> parazit taramasi baslatti"
            reply_msg = f"Tarama tamamlandi, @{author}. (+20 XP) — *\"300 metre icinde baska bir tur tespit edildi.\"*"
        else:
            state["xp"] += 5
            state["mood"] = "AWAKE"
            state["last_visitor"] = author
            state["last_action"] = "visit"
            entry = f"{ts_short} | @{author} -> terminale iz birakti"
            reply_msg = f"Kayit alindi, @{author}. (+5 XP)"

        state["history"] = ([entry] + state.get("history", []))[:3]
        state["last_interaction"] = now.isoformat(timespec="seconds")
        state["last_updated"] = ts_full

    elif event_name == "schedule":
        last_dt = _parse_last_interaction(state)
        if last_dt is not None and (now - last_dt) > timedelta(hours=SLEEP_AFTER_HOURS):
            state["mood"] = "SLEEP"
        state["last_updated"] = ts_full

    else:
        state["last_updated"] = ts_full

    return state, reply_msg


def render_main_svg(state: dict) -> str:
    mood_key = state.get("mood", "AWAKE")
    meta = MOOD_META.get(mood_key, MOOD_META["AWAKE"])
    accent = meta["accent"]
    eye_color = meta["eye_color"]
    _, stage_name, next_xp, pct = get_stage_info(state["xp"])

    bar_max_w = 446
    bar_fill_w = max(8, int((pct / 100) * bar_max_w))

    ascii_lines = []
    start_y = 112
    for idx, line in enumerate(meta["ascii"]):
        y = start_y + idx * 20
        escaped = html.escape(line)
        fill = eye_color if "◉" in line else "#c9d1d9"
        cls = ' class="eye-pulse"' if "◉" in line else ""
        ascii_lines.append(
            f'    <text x="36" y="{y}" fill="{fill}"{cls} xml:space="preserve">{escaped}</text>'
        )

    history_lines = []
    hist_y = 358
    for idx, item in enumerate(state.get("history", [])[:3]):
        y = hist_y + idx * 19
        truncated = item[:72] + ("..." if len(item) > 72 else "")
        history_lines.append(
            f'  <text x="38" y="{y}" fill="#8b949e" font-size="11.5">&gt; {html.escape(truncated)}</text>'
        )

    visitor = html.escape(str(state.get("last_visitor", "Migradorr"))[:20])
    updated = html.escape(str(state.get("last_updated", "")))
    quote = html.escape(meta["quote"])
    mood_label = html.escape(meta["label"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 430" width="840" height="430" role="img" aria-label="Migradorr Interactive Migi Terminal">
  <defs>
    <linearGradient id="xpGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" />
      <stop offset="100%" stop-color="{eye_color}" />
    </linearGradient>
    <linearGradient id="scanGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0" />
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.14" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0" />
    </linearGradient>
    <clipPath id="termClip">
      <rect x="8" y="8" width="824" height="414" rx="12" />
    </clipPath>
  </defs>

  <style>
    text {{
      font-family: 'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
    }}
    .migi-float {{
      animation: floatY 3.6s ease-in-out infinite;
    }}
    .eye-pulse {{
      animation: pulseGlow 2.2s ease-in-out infinite;
    }}
    .cursor-blink {{
      animation: blink 1.05s steps(2, start) infinite;
    }}
    .scanline {{
      animation: scanMove 5.5s linear infinite;
    }}
    .status-dot {{
      animation: dotPulse 1.8s ease-in-out infinite;
    }}
    @keyframes floatY {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
    @keyframes pulseGlow {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.55; }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes scanMove {{
      0% {{ transform: translateY(-40px); }}
      100% {{ transform: translateY(430px); }}
    }}
    @keyframes dotPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
  </style>

  <rect x="8" y="8" width="824" height="414" rx="12" fill="#0d1117" stroke="#262c36" stroke-width="1.5" />

  <g clip-path="url(#termClip)">
    <rect class="scanline" x="8" y="0" width="824" height="36" fill="url(#scanGrad)" />
  </g>

  <path d="M 8 20 Q 8 8 20 8 L 820 8 Q 832 8 832 20 L 832 44 L 8 44 Z" fill="#161b22" />
  <line x1="8" y1="44" x2="832" y2="44" stroke="#262c36" stroke-width="1" />
  <circle cx="30" cy="26" r="5.5" fill="#c94a4a" />
  <circle cx="48" cy="26" r="5.5" fill="#d29922" />
  <circle cx="66" cy="26" r="5.5" fill="#3fb950" />
  <text x="420" y="30" text-anchor="middle" fill="#8b949e" font-size="12" font-weight="600">migradorr@parasyte: ~/migi-core — live interactive session</text>

  <rect x="24" y="60" width="320" height="252" rx="8" fill="#090d13" stroke="#21262d" stroke-width="1" />
  <text x="38" y="82" fill="{accent}" font-size="11" font-weight="700">[ SPECIMEN: MIGI // RIGHT_HAND ]</text>
  <g class="migi-float" font-size="13.5">
{chr(10).join(ascii_lines)}
  </g>

  <circle class="status-dot" cx="372" cy="75" r="4.5" fill="{eye_color}" />
  <text x="386" y="79" fill="{accent}" font-size="12" font-weight="700">{mood_label}</text>

  <text x="366" y="106" fill="#e6edf3" font-size="13" font-weight="700">HOST</text>
  <text x="470" y="106" fill="#c9d1d9" font-size="13">Ataberk (@Migradorr)</text>

  <text x="366" y="129" fill="#e6edf3" font-size="13" font-weight="700">STAGE</text>
  <text x="470" y="129" fill="{eye_color}" font-size="13" font-weight="600">{html.escape(stage_name)}</text>

  <text x="366" y="152" fill="#e6edf3" font-size="13" font-weight="700">LAST USER</text>
  <text x="470" y="152" fill="#c9d1d9" font-size="13">@{visitor}</text>

  <text x="366" y="175" fill="#e6edf3" font-size="13" font-weight="700">UPDATED</text>
  <text x="470" y="175" fill="#8b949e" font-size="12">{updated}</text>

  <text x="366" y="206" fill="#8b949e" font-size="11.5">EVOLUTION XP</text>
  <text x="812" y="206" text-anchor="end" fill="#e6edf3" font-size="11.5" font-weight="700">{state["xp"]} / {next_xp} XP ({pct}%)</text>
  <rect x="366" y="214" width="{bar_max_w}" height="10" rx="5" fill="#161b22" stroke="#262c36" stroke-width="1" />
  <rect x="366" y="214" width="{bar_fill_w}" height="10" rx="5" fill="url(#xpGrad)" />

  <rect x="366" y="238" width="136" height="44" rx="6" fill="#11161d" stroke="#21262d" stroke-width="1" />
  <text x="434" y="256" text-anchor="middle" fill="#8b949e" font-size="10.5">VERI BESLEME</text>
  <text x="434" y="274" text-anchor="middle" fill="#5ba3b0" font-size="15" font-weight="700">{state["feeds"]}</text>

  <rect x="514" y="238" width="136" height="44" rx="6" fill="#11161d" stroke="#21262d" stroke-width="1" />
  <text x="582" y="256" text-anchor="middle" fill="#8b949e" font-size="10.5">UYANDIRMA</text>
  <text x="582" y="274" text-anchor="middle" fill="#e6edf3" font-size="15" font-weight="700">{state["wakes"]}</text>

  <rect x="662" y="238" width="150" height="44" rx="6" fill="#11161d" stroke="#21262d" stroke-width="1" />
  <text x="737" y="256" text-anchor="middle" fill="#8b949e" font-size="10.5">PARAZIT TARAMA</text>
  <text x="737" y="274" text-anchor="middle" fill="#c94a4a" font-size="15" font-weight="700">{state["scans"]}</text>

  <text x="366" y="306" fill="#8b949e" font-size="11.5" font-style="italic">migi$ &quot;{quote}&quot;</text>

  <rect x="24" y="324" width="792" height="84" rx="8" fill="#090d13" stroke="#21262d" stroke-width="1" />
  <text x="38" y="340" fill="{accent}" font-size="10.5" font-weight="700">tail -n 3 ~/.migi_activity.log</text>
{chr(10).join(history_lines)}
  <rect class="cursor-blink" x="798" y="387" width="7" height="12" fill="{accent}" />
</svg>
'''


def render_button_svg(label: str, sublabel: str, accent: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 264 54" width="264" height="54" role="img" aria-label="{html.escape(label)}">
  <style>
    text {{
      font-family: 'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, monospace;
    }}
  </style>
  <rect x="2" y="2" width="260" height="50" rx="9" fill="#0d1117" stroke="{accent}" stroke-width="1.5" />
  <rect x="12" y="14" width="4" height="26" rx="2" fill="{accent}" />
  <text x="28" y="25" fill="#e6edf3" font-size="13" font-weight="700">{html.escape(label)}</text>
  <text x="28" y="41" fill="#8b949e" font-size="10.5">{html.escape(sublabel)}</text>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    state = load_state()
    state, reply_msg = process_event(state)
    save_state(state)

    SVG_FILE.write_text(render_main_svg(state), encoding="utf-8")

    (ASSETS_DIR / "btn_feed.svg").write_text(
        render_button_svg(">> VERI BESLE", "+15 XP // Migi'yi besle", "#5ba3b0"),
        encoding="utf-8",
    )
    (ASSETS_DIR / "btn_wake.svg").write_text(
        render_button_svg(">> UYANDIR", "+10 XP // Gozlem moduna al", "#8b949e"),
        encoding="utf-8",
    )
    (ASSETS_DIR / "btn_scan.svg").write_text(
        render_button_svg(">> PARAZIT TARA", "+20 XP // Alarm taramasi", "#c94a4a"),
        encoding="utf-8",
    )

    gh_output = os.environ.get("GITHUB_OUTPUT")
    if gh_output:
        with open(gh_output, "a", encoding="utf-8") as f:
            f.write(f"reply={reply_msg}\n")

    print("Migi SVG & butonlar guncellendi:", reply_msg)


if __name__ == "__main__":
    main()
