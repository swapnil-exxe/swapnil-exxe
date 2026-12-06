#!/usr/bin/env python3
"""
Render 6 animated Cosmic Midnight Indigo/Violet/Cyan SVG cards from
data/contributions.json, data/profile.json, and data/avatar_live.jpg:
  - hero-card.svg
  - galaxy-card.svg
  - city-card.svg
  - signal-card.svg
  - landmarks-card.svg
  - visit-card.svg
"""
import base64
import html
import io
import json
import math
import os
import random
from datetime import datetime

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CONTRIB_PATH = os.path.join(ROOT, "data", "contributions.json")
PROFILE_PATH = os.path.join(ROOT, "data", "profile.json")
LIVE_AVATAR_PATH = os.path.join(ROOT, "data", "avatar_live.jpg")

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

LANG_COLORS = {
    "JavaScript": "#facc15",
    "Python": "#38bdf8",
    "TypeScript": "#60a5fa",
    "HTML": "#fb7185",
    "Jupyter Notebook": "#fb923c",
    "CSS": "#c084fc",
    "Java": "#f97316",
}


def load_json(path):
    with open(path) as f:
        return json.load(f)


def avatar_data_uri():
    if not os.path.exists(LIVE_AVATAR_PATH):
        return ""
    img = Image.open(LIVE_AVATAR_PATH).convert("RGB")
    img.thumbnail((200, 200), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def shared_defs(uid):
    return f"""
  <defs>
    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050816"/>
      <stop offset="50%" stop-color="#0a1029"/>
      <stop offset="100%" stop-color="#0f1738"/>
    </linearGradient>
    <radialGradient id="{uid}-glow" cx="74%" cy="22%" r="65%">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="0.24"/>
      <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#050816" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#818cf8" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#c084fc" stop-opacity="0.45"/>
    </linearGradient>
    <linearGradient id="{uid}-inner" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#090e24" stop-opacity="0.78"/>
      <stop offset="100%" stop-color="#060a1a" stop-opacity="0.9"/>
    </linearGradient>
  </defs>"""


def card_shell(uid, width, height, inner_rect=True, extra_style=""):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
        shared_defs(uid),
    ]
    if extra_style:
        parts.append(f"  <style>\n{extra_style}\n  </style>")
    parts.extend(
        [
            f'  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" fill="url(#{uid}-bg)" stroke="url(#{uid}-border)" stroke-width="1.2"/>',
            f'  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" fill="url(#{uid}-glow)"/>',
        ]
    )
    if inner_rect:
        parts.append(
            f'  <rect x="18" y="18" width="{width - 36}" height="{height - 36}" rx="14" fill="url(#{uid}-inner)" stroke="#283873" stroke-opacity="0.7" stroke-width="1"/>'
        )
    return "\n".join(parts)


def fmt_k(n):
    if n >= 1000:
        return f"{n / 1000.0:.1f}K"
    return f"{n:,}"


def render_hero(profile):
    w, h = 860, 250
    uid = "hero"
    username = html.escape(profile["username"])
    name = html.escape(profile["name"])
    headline = html.escape(profile["headline"])
    highlights = html.escape(profile["highlights"])
    langs = profile.get("top_languages") or ["Python", "TypeScript", "React", "FastAPI", "Java"]
    avatar_uri = avatar_data_uri()

    style = """
    @keyframes orbit { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes pulseDot { 0%, 100% { opacity: 0.45; r: 3; } 50% { opacity: 1; r: 4.5; } }
    @keyframes fadeSlide { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
    .orbit { transform-origin: 725px 125px; animation: orbit 18s linear infinite; }
    .pulse { animation: pulseDot 2.4s ease-in-out infinite; }
    .hero-text { animation: fadeSlide 0.8s ease-out both; }
    """

    pills = []
    px = 154
    for lang in langs[:5]:
        pw = max(72, len(lang) * 8 + 26)
        pills.append(
            f'  <rect x="{px}" y="176" width="{pw}" height="28" rx="14" fill="#0d1536" stroke="#435399" stroke-width="1"/>'
        )
        pills.append(
            f'  <text x="{px + pw / 2:.1f}" y="194" text-anchor="middle" fill="#e2e8f0" font-family="{FONT_SANS}" font-size="12" font-weight="600">{html.escape(lang)}</text>'
        )
        px += pw + 10

    svg = [
        card_shell(uid, w, h, inner_rect=True, extra_style=style),
        f'  <defs><clipPath id="avatar-clip"><circle cx="88" cy="112" r="44"/></clipPath></defs>',
        f'  <circle cx="725" cy="125" r="56" fill="none" stroke="#3b4d8f" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="4 4"/>',
        f'  <circle cx="725" cy="125" r="32" fill="none" stroke="#6366f1" stroke-opacity="0.28" stroke-width="1"/>',
        f'  <g class="orbit"><circle cx="781" cy="125" r="4" fill="#38bdf8"/></g>',
        f'  <circle cx="725" cy="125" r="3.5" fill="#c084fc" class="pulse"/>',
        f'  <circle cx="88" cy="112" r="47" fill="none" stroke="#818cf8" stroke-opacity="0.75" stroke-width="1.8"/>',
    ]
    if avatar_uri:
        svg.append(
            f'  <image href="{avatar_uri}" x="44" y="68" width="88" height="88" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatar-clip)"/>'
        )
    svg.extend(
        [
            f'  <g class="hero-text">',
            f'    <text x="154" y="58" fill="#38bdf8" font-family="{FONT_MONO}" font-size="13" font-weight="600">@{username}</text>',
            f'    <text x="154" y="102" fill="#f8fafc" font-family="{FONT_SANS}" font-size="38" font-weight="800" letter-spacing="-0.8">{name}</text>',
            f'    <text x="154" y="130" fill="#a5b4fc" font-family="{FONT_SANS}" font-size="14" font-weight="600">{headline}</text>',
            f'    <text x="154" y="154" fill="#94a3b8" font-family="{FONT_SANS}" font-size="12">{highlights}</text>',
            *pills,
            f'  </g>',
            "</svg>",
        ]
    )
    return "\n".join(svg)


def render_galaxy(profile):
    w, h = 860, 360
    uid = "galaxy"
    username = html.escape(profile["username"])
    total_repos = profile["public_repos"]
    stars = profile["total_stars"]
    breakdown = profile.get("language_breakdown") or [
        {"name": "JavaScript", "pct": 58},
        {"name": "Python", "pct": 25},
        {"name": "TypeScript", "pct": 12},
        {"name": "Jupyter Notebook", "pct": 5},
    ]
    featured = profile.get("landmarks", [])[:5]

    style = """
    @keyframes spinSlow { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes twinkle { 0%, 100% { opacity: 0.25; } 50% { opacity: 0.95; } }
    @keyframes corePulse { 0%, 100% { opacity: 0.7; } 50% { opacity: 1; } }
    .galaxy-spin { transform-origin: 575px 190px; animation: spinSlow 48s linear infinite; }
    .core { animation: corePulse 3s ease-in-out infinite; }
    """

    # Deterministic spiral galaxy dots
    rng = random.Random(42)
    galaxy_dots = []
    cx, cy = 575, 190
    arm_colors = ["#facc15", "#38bdf8", "#c084fc", "#818cf8"]
    for i in range(150):
        arm = i % 4
        t = (i / 150.0) ** 0.85
        angle = arm * (math.pi / 2) + t * 4.2 + rng.uniform(-0.28, 0.28)
        rad = 18 + t * 155 + rng.uniform(-8, 8)
        sx = cx + math.cos(angle) * rad * 1.18
        sy = cy + math.sin(angle) * rad * 0.68
        r = rng.uniform(1.0, 2.3)
        col = arm_colors[arm]
        delay = f"{(i % 12) * 0.25:.2f}s"
        dur = f"{2.2 + (i % 5) * 0.5:.1f}s"
        galaxy_dots.append(
            f'    <circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r:.1f}" fill="{col}" style="animation: twinkle {dur} ease-in-out {delay} infinite;"/>'
        )

    # Language arms legend on the left
    lang_rows = []
    ly = 210
    for item in breakdown[:5]:
        lname = item["name"]
        lpct = item["pct"]
        lcol = LANG_COLORS.get(lname, "#818cf8")
        lang_rows.extend(
            [
                f'  <circle cx="42" cy="{ly - 4}" r="4.5" fill="{lcol}"/>',
                f'  <text x="56" y="{ly}" fill="#e2e8f0" font-family="{FONT_SANS}" font-size="12.5" font-weight="500">{html.escape(lname)}</text>',
                f'  <text x="235" y="{ly}" text-anchor="end" fill="#94a3b8" font-family="{FONT_MONO}" font-size="12">{lpct}%</text>',
            ]
        )
        ly += 24

    # Only the 5 curated featured projects as bright labeled stars
    star_coords = [
        (480, 128, "end", -12, 4),
        (675, 134, "start", 12, 4),
        (465, 224, "end", -12, 4),
        (690, 232, "start", 12, 4),
        (565, 282, "middle", 0, 18),
    ]
    featured_stars = []
    for idx, proj in enumerate(featured):
        sx, sy, anchor, dx, dy = star_coords[idx]
        pcol = LANG_COLORS.get(proj["language"], "#38bdf8")
        pname = html.escape(proj["name"])
        featured_stars.extend(
            [
                f'  <circle cx="{sx}" cy="{sy}" r="8" fill="{pcol}" fill-opacity="0.22" class="core"/>',
                f'  <circle cx="{sx}" cy="{sy}" r="4" fill="{pcol}" stroke="#ffffff" stroke-width="1"/>',
                f'  <text x="{sx + dx}" y="{sy + dy}" text-anchor="{anchor}" fill="#f8fafc" font-family="{FONT_SANS}" font-size="11.5" font-weight="700">{pname}</text>',
            ]
        )

    svg = [
        card_shell(uid, w, h, inner_rect=False, extra_style=style),
        f'  <text x="34" y="48" fill="#818cf8" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="2.2">REPO GALAXY</text>',
        f'  <text x="34" y="84" fill="#f8fafc" font-family="{FONT_SANS}" font-size="28" font-weight="800">@{username}</text>',
        f'  <text x="34" y="108" fill="#cbd5e1" font-family="{FONT_SANS}" font-size="13" font-weight="500">{stars} stars · {total_repos} repositories · {len(featured)} featured</text>',
        f'  <text x="34" y="130" fill="#64748b" font-family="{FONT_SANS}" font-size="11.5">Curated projects orbiting in the cosmic stack.</text>',
        f'  <text x="34" y="182" fill="#818cf8" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.8">ARMS</text>',
        *lang_rows,
        f'  <g class="galaxy-spin">',
        *galaxy_dots,
        f'  </g>',
        f'  <ellipse cx="{cx}" cy="{cy}" rx="48" ry="26" fill="#6366f1" fill-opacity="0.18" class="core"/>',
        f'  <ellipse cx="{cx}" cy="{cy}" rx="24" ry="13" fill="#38bdf8" fill-opacity="0.28" class="core"/>',
        f'  <circle cx="{cx}" cy="{cy}" r="5.5" fill="#ffffff" class="core"/>',
        *featured_stars,
        "</svg>",
    ]
    return "\n".join(svg)


def iso_bar(cx, cy, dx, dy, h, top_c, left_c, right_c, delay_ms, is_peak=False):
    tx, ty = cx, cy - h
    p_top = (tx, ty - dy)
    p_right = (tx + dx, ty)
    p_bottom = (tx, ty + dy)
    p_left = (tx - dx, ty)

    top_poly = (
        f"{p_top[0]:.1f},{p_top[1]:.1f} "
        f"{p_right[0]:.1f},{p_right[1]:.1f} "
        f"{p_bottom[0]:.1f},{p_bottom[1]:.1f} "
        f"{p_left[0]:.1f},{p_left[1]:.1f}"
    )
    if h <= 0.5:
        return (
            f'  <polygon points="{top_poly}" fill="{top_c}" stroke="#0b132b" stroke-width="0.45"/>'
        )

    b_right = (cx + dx, cy)
    b_bottom = (cx, cy + dy)
    b_left = (cx - dx, cy)

    left_poly = (
        f"{p_left[0]:.1f},{p_left[1]:.1f} "
        f"{p_bottom[0]:.1f},{p_bottom[1]:.1f} "
        f"{b_bottom[0]:.1f},{b_bottom[1]:.1f} "
        f"{b_left[0]:.1f},{b_left[1]:.1f}"
    )
    right_poly = (
        f"{p_bottom[0]:.1f},{p_bottom[1]:.1f} "
        f"{p_right[0]:.1f},{p_right[1]:.1f} "
        f"{b_right[0]:.1f},{b_right[1]:.1f} "
        f"{b_bottom[0]:.1f},{b_bottom[1]:.1f}"
    )
    peak_beacon = (
        f'\n    <circle cx="{tx:.1f}" cy="{ty - dy - 4:.1f}" r="3.2" fill="#facc15" class="beacon"/>'
        if is_peak
        else ""
    )
    return (
        f'  <g class="bldg" style="animation-delay: {delay_ms}ms;">\n'
        f'    <polygon points="{left_poly}" fill="{left_c}" stroke="#0a1026" stroke-width="0.35"/>\n'
        f'    <polygon points="{right_poly}" fill="{right_c}" stroke="#0a1026" stroke-width="0.35"/>\n'
        f'    <polygon points="{top_poly}" fill="{top_c}" stroke="#121d42" stroke-width="0.35"/>'
        f"{peak_beacon}\n"
        f"  </g>"
    )


def bar_colors(count, max_count):
    if count == 0:
        return "#141d3b", "#0f1630", "#0b1126"
    ratio = math.sqrt(count / max(1, max_count))
    if ratio < 0.25:
        return "#6366f1", "#4338ca", "#312e81"
    if ratio < 0.55:
        return "#38bdf8", "#0284c7", "#0369a1"
    if ratio < 0.8:
        return "#7dd3fc", "#0ea5e9", "#0284c7"
    return "#e0f2fe", "#38bdf8", "#0ea5e9"


def render_city(contrib):
    w, h = 860, 420
    uid = "city"
    total = contrib["total_contributions"]
    active = contrib["active_days"]
    best = contrib["best_day"]["count"]
    best_date = contrib["best_day"]["date"]
    username = html.escape(contrib["username"])
    days = contrib["days"]

    style = """
    @keyframes rise {
      0% { opacity: 0.15; transform: translateY(30px) scaleY(0.06); }
      18% { opacity: 1; transform: translateY(-2px) scaleY(1.03); }
      24%, 78% { opacity: 1; transform: translateY(0) scaleY(1); }
      92%, 100% { opacity: 0.15; transform: translateY(30px) scaleY(0.06); }
    }
    @keyframes beacon {
      0%, 100% { opacity: 0.35; r: 2.6; }
      50% { opacity: 1; r: 4.8; }
    }
    .bldg {
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: rise 7.2s cubic-bezier(0.22, 1, 0.36, 1) infinite;
    }
    .beacon { animation: beacon 1.8s ease-in-out infinite; }
    """

    first_dt = datetime.strptime(days[0]["date"], "%Y-%m-%d")
    first_wd = (first_dt.weekday() + 1) % 7
    grid = []
    week = [None] * first_wd
    for d in days:
        week.append(d)
        if len(week) == 7:
            grid.append(week)
            week = []
    if week:
        while len(week) < 7:
            week.append(None)
        grid.append(week)

    max_count = max((d["count"] for d in days), default=1)
    n_weeks = len(grid)

    origin_x = 345
    origin_y = 66
    dx = 7.4
    dy = 4.25

    bars = []
    for wi in range(n_weeks):
        for di in range(7):
            cell = grid[wi][di]
            if cell is None:
                continue
            cx = origin_x + (wi - di) * dx + 38
            cy = origin_y + (wi + di) * dy + 22
            count = cell["count"]
            bar_h = 0.0 if count == 0 else max(4.5, (count / max(1, max_count)) ** 0.65 * 98.0)
            tc, lc, rc = bar_colors(count, max_count)
            delay_ms = wi * 24 + di * 18
            is_peak = cell["date"] == best_date and count > 0
            bars.append(iso_bar(cx, cy, dx * 0.92, dy * 0.92, bar_h, tc, lc, rc, delay_ms, is_peak))

    svg = [
        card_shell(uid, w, h, inner_rect=False, extra_style=style),
        f'  <text x="34" y="54" fill="#818cf8" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="2.2">CONTRIBUTION CITY</text>',
        f'  <text x="34" y="96" fill="#f8fafc" font-family="{FONT_SANS}" font-size="38" font-weight="800">{fmt_k(total)}</text>',
        f'  <text x="34" y="118" fill="#a5b4fc" font-family="{FONT_SANS}" font-size="12.5" font-weight="500">contributions in the last year</text>',
        f'  <text x="34" y="154" fill="#38bdf8" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">{active} active days</text>',
        f'  <text x="34" y="174" fill="#c084fc" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">Busiest day: {best}</text>',
        *bars,
        f'  <text x="34" y="382" fill="#38bdf8" font-family="{FONT_MONO}" font-size="11">@{username}</text>',
        f'  <text x="34" y="399" fill="#94a3b8" font-family="{FONT_SANS}" font-size="10.5">Animated isometric contribution skyline</text>',
        "</svg>",
    ]
    return "\n".join(svg)


def render_signal(profile, contrib):
    w, h = 860, 226
    uid = "signal"
    style = """
    @keyframes growBar {
      0% { transform: scaleX(0.08); opacity: 0.55; }
      22% { transform: scaleX(1); opacity: 1; }
      78% { transform: scaleX(1); opacity: 1; }
      94%, 100% { transform: scaleX(0.08); opacity: 0.55; }
    }
    @keyframes livePulse { 0%, 100% { opacity: 0.35; r: 3; } 50% { opacity: 1; r: 4.5; } }
    .bar-fill { transform-box: fill-box; transform-origin: left center; animation: growBar 5.5s cubic-bezier(0.22, 1, 0.36, 1) infinite; }
    .live-dot { animation: livePulse 2s ease-in-out infinite; }
    """
    stats = [
        ("Stars", f"{profile['total_stars']:,}", "#facc15", min(1.0, max(0.08, profile["total_stars"] / 50))),
        ("Contributions", f"{contrib['total_contributions']:,}", "#c084fc", min(1.0, max(0.15, contrib["total_contributions"] / 1500))),
        ("Repos", f"{profile['public_repos']:,}", "#38bdf8", min(1.0, max(0.12, profile["public_repos"] / 40))),
        ("Followers", f"{profile['followers']:,}", "#818cf8", min(1.0, max(0.1, profile["followers"] / 100))),
    ]

    boxes = []
    bx = 34
    bw = 188
    gap = 14
    for idx, (label, val, color, fill_ratio) in enumerate(stats):
        bar_w = round((bw - 32) * fill_ratio, 1)
        boxes.extend(
            [
                f'  <rect x="{bx}" y="84" width="{bw}" height="108" rx="12" fill="#070c20" fill-opacity="0.88" stroke="#283873" stroke-width="1"/>',
                f'  <text x="{bx + 16}" y="110" fill="#cbd5e1" font-family="{FONT_SANS}" font-size="12" font-weight="600">{label}</text>',
                f'  <text x="{bx + 16}" y="152" fill="{color}" font-family="{FONT_SANS}" font-size="30" font-weight="800">{val}</text>',
                f'  <rect x="{bx + 16}" y="170" width="{bw - 32}" height="5" rx="2.5" fill="#172042"/>',
                f'  <rect x="{bx + 16}" y="170" width="{bar_w}" height="5" rx="2.5" fill="{color}" class="bar-fill" style="animation-delay: {idx * 120}ms;"/>',
            ]
        )
        bx += bw + gap

    svg = [
        card_shell(uid, w, h, inner_rect=True, extra_style=style),
        f'  <text x="36" y="50" fill="#f8fafc" font-family="{FONT_SANS}" font-size="22" font-weight="800">Profile Signal</text>',
        f'  <text x="36" y="69" fill="#38bdf8" font-family="{FONT_MONO}" font-size="11.5">Live GitHub stats</text>',
        f'  <circle cx="826" cy="36" r="3.5" fill="#38bdf8" class="live-dot"/>',
        *boxes,
        "</svg>",
    ]
    return "\n".join(svg)


def donut_svg(cx, cy, r, pct, color, delay_ms=0):
    circ = 2 * math.pi * r
    dash = circ * (pct / 100.0)
    offset = circ - dash
    return "\n".join(
        [
            f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#182246" stroke-width="6.5"/>',
            f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="6.5" stroke-dasharray="{circ:.2f}" stroke-dashoffset="{offset:.2f}" stroke-linecap="round" transform="rotate(-90 {cx} {cy})" class="donut" style="--target-offset: {offset:.2f}; --circ: {circ:.2f}; animation-delay: {delay_ms}ms;"/>',
            f'  <text x="{cx}" y="{cy + 4}" text-anchor="middle" fill="#f8fafc" font-family="{FONT_SANS}" font-size="11" font-weight="700">{pct}%</text>',
        ]
    )


def render_landmarks(profile):
    w, h = 860, 560
    uid = "landmarks"
    repos = profile.get("landmarks", [])[:5]

    style = """
    @keyframes drawDonut { from { stroke-dashoffset: var(--circ); } to { stroke-dashoffset: var(--target-offset); } }
    @keyframes cardIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
    .donut { animation: drawDonut 1.1s cubic-bezier(0.22, 1, 0.36, 1) both; }
    .proj-card { animation: cardIn 0.6s ease-out both; }
    """

    cards = []
    # Card 0: full-width featured card (MPLADS-AI-Command-Center)
    # Cards 1..4: 2x2 grid (LOOP, ShelfLife, Al-Voice-Cloning-Detection, apex-fitness)
    layout = [
        (32, 64, 796, 126),
        (32, 206, 390, 152),
        (438, 206, 390, 152),
        (32, 374, 390, 152),
        (438, 374, 390, 152),
    ]

    for idx, repo in enumerate(repos):
        x, y, cw, ch = layout[idx]
        rname = html.escape(repo["name"])
        desc = repo.get("description") or ""
        if idx > 0 and len(desc) > 54:
            desc = desc[:51] + "..."
        desc = html.escape(desc)
        lang = repo.get("language") or "Code"
        lang_color = LANG_COLORS.get(lang, "#38bdf8")
        pct = repo.get("primary_pct", 100)
        stars = repo.get("stars", 0)
        rel = html.escape(repo.get("updated_rel", "featured"))
        pill_w = max(72, len(lang) * 7.5 + 22)

        cards.append(f'  <g class="proj-card" style="animation-delay: {idx * 90}ms;">')
        cards.extend(
            [
                f'  <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" fill="#070c20" fill-opacity="0.88" stroke="#283873" stroke-width="1"/>',
                f'  <line x1="{x}" y1="{y + 28}" x2="{x + cw}" y2="{y + 28}" stroke="#19244d" stroke-width="1"/>',
                f'  <text x="{x + 16}" y="{y + 19}" fill="#38bdf8" font-family="{FONT_MONO}" font-size="11">• {rname}</text>',
                f'  <circle cx="{x + cw - 16}" cy="{y + 15}" r="3.5" fill="#818cf8"/>',
                f'  <text x="{x + 16}" y="{y + 54}" fill="#f8fafc" font-family="{FONT_SANS}" font-size="17.5" font-weight="800">{rname}</text>',
                f'  <text x="{x + 16}" y="{y + 75}" fill="#94a3b8" font-family="{FONT_SANS}" font-size="12">{desc}</text>',
                f'  <rect x="{x + 16}" y="{y + ch - 52}" width="{pill_w:.0f}" height="22" rx="11" fill="#111a3d" stroke="#3b4d8f" stroke-width="1"/>',
                f'  <text x="{x + 16 + pill_w / 2:.1f}" y="{y + ch - 37}" text-anchor="middle" fill="#a5b4fc" font-family="{FONT_SANS}" font-size="11" font-weight="600">{html.escape(lang)}</text>',
                f'  <text x="{x + 16}" y="{y + ch - 13}" fill="#64748b" font-family="{FONT_MONO}" font-size="11">★ {stars}   {rel}</text>',
                donut_svg(x + cw - 46, y + ch - 50, 22, pct, lang_color, idx * 110),
            ]
        )
        cards.append("  </g>")

    svg = [
        card_shell(uid, w, h, inner_rect=False, extra_style=style),
        f'  <line x1="18" y1="48" x2="{w - 18}" y2="48" stroke="#223066" stroke-width="1"/>',
        f'  <text x="34" y="34" fill="#818cf8" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.4">PROJECTS.LIST</text>',
        f'  <text x="172" y="34" fill="#38bdf8" fill-opacity="0.8" font-family="{FONT_MONO}" font-size="11.5">./projects.sh --featured</text>',
        f'  <text x="{w - 34}" y="34" text-anchor="end" fill="#a5b4fc" font-family="{FONT_MONO}" font-size="11.5">{len(repos)} featured</text>',
        *cards,
        "</svg>",
    ]
    return "\n".join(svg)


def render_visit(profile):
    w, h = 860, 128
    uid = "visit"
    username = html.escape(profile["username"])
    email = html.escape(profile.get("email", "swapni15x@gmail.com"))
    bw, bh = 280, 54
    bx = (w - bw) / 2
    by = (h - bh) / 2

    style = """
    @keyframes visitGlow { 0%, 100% { stroke-opacity: 0.45; } 50% { stroke-opacity: 1; } }
    @keyframes visitDot { 0%, 100% { opacity: 0.5; r: 2.5; } 50% { opacity: 1; r: 4; } }
    .visit-pill { animation: visitGlow 2.8s ease-in-out infinite; }
    .visit-dot { animation: visitDot 2.2s ease-in-out infinite; }
    """

    svg = [
        card_shell(uid, w, h, inner_rect=True, extra_style=style),
        f'  <rect x="{bx:.0f}" y="{by:.0f}" width="{bw}" height="{bh}" rx="27" fill="#070c20" stroke="#6366f1" stroke-width="1.4" class="visit-pill"/>',
        f'  <circle cx="{bx + 32:.0f}" cy="{by + 27:.0f}" r="15" fill="#172047"/>',
        f'  <text x="{bx + 32:.0f}" y="{by + 31:.0f}" text-anchor="middle" fill="#e2e8f0" font-family="{FONT_SANS}" font-size="13" font-weight="700">G</text>',
        f'  <text x="{bx + 58:.0f}" y="{by + 23:.0f}" fill="#38bdf8" font-family="{FONT_SANS}" font-size="11.5" font-weight="700">GitHub · @{username}</text>',
        f'  <text x="{bx + 58:.0f}" y="{by + 40:.0f}" fill="#cbd5e1" font-family="{FONT_MONO}" font-size="11">{email}</text>',
        f'  <circle cx="{bx + bw - 22:.0f}" cy="{by + 27:.0f}" r="3" fill="#38bdf8" class="visit-dot"/>',
        "</svg>",
    ]
    return "\n".join(svg)


def main():
    contrib = load_json(CONTRIB_PATH)
    profile = load_json(PROFILE_PATH)

    outputs = {
        "hero-card.svg": render_hero(profile),
        "galaxy-card.svg": render_galaxy(profile),
        "city-card.svg": render_city(contrib),
        "signal-card.svg": render_signal(profile, contrib),
        "landmarks-card.svg": render_landmarks(profile),
        "visit-card.svg": render_visit(profile),
    }
    for name, content in outputs.items():
        path = os.path.join(ROOT, name)
        with open(path, "w") as f:
            f.write(content)
        print(f"wrote {name} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
