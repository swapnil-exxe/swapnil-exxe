#!/usr/bin/env python3
"""
Render the 5 GitSkins-style dark teal glassmorphic SVG cards from
data/contributions.json, data/profile.json, and avatar.jpg:
  - hero-card.svg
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
from datetime import datetime

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CONTRIB_PATH = os.path.join(ROOT, "data", "contributions.json")
PROFILE_PATH = os.path.join(ROOT, "data", "profile.json")
AVATAR_PATH = os.path.join(ROOT, "avatar.jpg")

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

LANG_COLORS = {
    "JavaScript": "#facc15",
    "Python": "#3b82f6",
    "HTML": "#f97316",
    "CSS": "#a855f7",
    "TypeScript": "#38bdf8",
    "Jupyter Notebook": "#fb923c",
    "Shell": "#34d399",
}


def load_json(path):
    with open(path) as f:
        return json.load(f)


def avatar_data_uri():
    if not os.path.exists(AVATAR_PATH):
        return ""
    img = Image.open(AVATAR_PATH).convert("RGB")
    img.thumbnail((192, 192), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=88)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def shared_defs(uid):
    return f"""
  <defs>
    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#072222"/>
      <stop offset="50%" stop-color="#0b3634"/>
      <stop offset="100%" stop-color="#09212c"/>
    </linearGradient>
    <radialGradient id="{uid}-glow" cx="72%" cy="18%" r="65%">
      <stop offset="0%" stop-color="#14b8a6" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#0f766e" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#071a1d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#2dd4bf" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#14b8a6" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.35"/>
    </linearGradient>
    <linearGradient id="{uid}-inner" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#071c1f" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#06141a" stop-opacity="0.86"/>
    </linearGradient>
  </defs>"""


def card_shell(uid, width, height, inner_rect=True):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
        shared_defs(uid),
        f'  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" fill="url(#{uid}-bg)" stroke="url(#{uid}-border)" stroke-width="1.2"/>',
        f'  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" fill="url(#{uid}-glow)"/>',
    ]
    if inner_rect:
        parts.append(
            f'  <rect x="18" y="18" width="{width - 36}" height="{height - 36}" rx="14" fill="url(#{uid}-inner)" stroke="#1d5f59" stroke-opacity="0.65" stroke-width="1"/>'
        )
    return "\n".join(parts)


def fmt_k(n):
    if n >= 1000:
        val = n / 1000.0
        return f"{val:.1f}K"
    return f"{n:,}"


def render_hero(profile):
    w, h = 860, 232
    uid = "hero"
    username = html.escape(profile["username"])
    name = html.escape(profile["name"])
    langs = profile.get("top_languages") or ["JavaScript", "Python"]
    primary = html.escape(langs[0])
    avatar_uri = avatar_data_uri()

    pills = []
    px = 148
    for lang in langs[:4]:
        label = lang if len(lang) <= 14 else lang[:12] + "..."
        pw = max(78, len(label) * 8 + 28)
        pills.append(
            f'  <rect x="{px}" y="156" width="{pw}" height="28" rx="14" fill="#0b282b" stroke="#26736b" stroke-width="1"/>'
        )
        pills.append(
            f'  <text x="{px + pw / 2:.1f}" y="174" text-anchor="middle" fill="#cbd5e1" font-family="{FONT_SANS}" font-size="12" font-weight="500">{html.escape(label)}</text>'
        )
        px += pw + 12

    svg = [
        card_shell(uid, w, h, inner_rect=True),
        f'  <defs><clipPath id="avatar-clip"><circle cx="88" cy="100" r="42"/></clipPath></defs>',
        f'  <circle cx="670" cy="116" r="56" fill="none" stroke="#1e6660" stroke-opacity="0.25" stroke-width="1"/>',
        f'  <circle cx="670" cy="116" r="28" fill="none" stroke="#1e6660" stroke-opacity="0.2" stroke-width="1"/>',
        f'  <circle cx="716" cy="82" r="3" fill="#5eead4" fill-opacity="0.75"/>',
        f'  <path d="M 148 64 Q 250 40 375 68" fill="none" stroke="#2dd4bf" stroke-opacity="0.35" stroke-width="1.2"/>',
        f'  <circle cx="88" cy="100" r="45" fill="none" stroke="#2dd4bf" stroke-opacity="0.6" stroke-width="1.5"/>',
    ]
    if avatar_uri:
        svg.append(
            f'  <image href="{avatar_uri}" x="46" y="58" width="84" height="84" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatar-clip)"/>'
        )
    svg.extend(
        [
            f'  <text x="148" y="58" fill="#5eead4" font-family="{FONT_MONO}" font-size="13" font-weight="600">@{username}</text>',
            f'  <text x="148" y="108" fill="#ffffff" font-family="{FONT_SANS}" font-size="40" font-weight="800" letter-spacing="-0.8">{name}</text>',
            f'  <text x="148" y="136" fill="#6ee7b7" font-family="{FONT_SANS}" font-size="14" font-weight="500">Building with {primary} on GitHub.</text>',
            *pills,
            "</svg>",
        ]
    )
    return "\n".join(svg)


def iso_bar(cx, cy, dx, dy, h, top_c, left_c, right_c):
    # Top diamond centered at (cx, cy - h)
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
            f'  <polygon points="{top_poly}" fill="{top_c}" stroke="#0a2e2c" stroke-width="0.45"/>'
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
    return "\n".join(
        [
            f'  <polygon points="{left_poly}" fill="{left_c}" stroke="#092927" stroke-width="0.35"/>',
            f'  <polygon points="{right_poly}" fill="{right_c}" stroke="#092927" stroke-width="0.35"/>',
            f'  <polygon points="{top_poly}" fill="{top_c}" stroke="#0b3532" stroke-width="0.35"/>',
        ]
    )


def bar_colors(count, max_count):
    if count == 0:
        return "#144845", "#0f3836", "#0b2c2a"
    ratio = math.sqrt(count / max(1, max_count))
    if ratio < 0.25:
        return "#2dd4bf", "#14988a", "#0f766e"
    if ratio < 0.55:
        return "#5eead4", "#22b3a4", "#158f83"
    if ratio < 0.8:
        return "#99f6e4", "#3bc8b8", "#1fa396"
    return "#ccfbf1", "#5eead4", "#2dd4bf"


def render_city(contrib):
    w, h = 860, 420
    uid = "city"
    total = contrib["total_contributions"]
    active = contrib["active_days"]
    best = contrib["best_day"]["count"]
    username = html.escape(contrib["username"])
    days = contrib["days"]

    # Group days into 7-day columns (weeks)
    # Align first day to its weekday (Sunday=0 .. Saturday=6)
    first_dt = datetime.strptime(days[0]["date"], "%Y-%m-%d")
    first_wd = (first_dt.weekday() + 1) % 7  # Sunday=0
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

    # Isometric projection parameters tuned to fit the right 62% of the 860x420 card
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
            bar_h = 0.0 if count == 0 else max(4.0, (count / max(1, max_count)) ** 0.65 * 96.0)
            tc, lc, rc = bar_colors(count, max_count)
            bars.append(iso_bar(cx, cy, dx * 0.92, dy * 0.92, bar_h, tc, lc, rc))

    svg = [
        card_shell(uid, w, h, inner_rect=False),
        f'  <text x="34" y="54" fill="#5eead4" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="2.2">CONTRIBUTION CITY</text>',
        f'  <text x="34" y="96" fill="#ffffff" font-family="{FONT_SANS}" font-size="38" font-weight="800">{fmt_k(total)}</text>',
        f'  <text x="34" y="118" fill="#99f6e4" font-family="{FONT_SANS}" font-size="12.5" font-weight="500">contributions in the last year</text>',
        f'  <text x="34" y="154" fill="#5eead4" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">{active} active days</text>',
        f'  <text x="34" y="174" fill="#5eead4" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">Busiest day: {best}</text>',
        *bars,
        f'  <text x="34" y="382" fill="#5eead4" font-family="{FONT_MONO}" font-size="11">@{username}</text>',
        f'  <text x="34" y="399" fill="#5eead4" fill-opacity="0.65" font-family="{FONT_SANS}" font-size="10.5">3D view: isometric contribution city</text>',
        "</svg>",
    ]
    return "\n".join(svg)


def render_signal(profile, contrib):
    w, h = 860, 226
    uid = "signal"
    stats = [
        ("Stars", f"{profile['total_stars']:,}", "#34d399", min(1.0, max(0.06, profile["total_stars"] / 50))),
        ("Contributions", f"{contrib['total_contributions']:,}", "#a78bfa", min(1.0, max(0.15, contrib["total_contributions"] / 1500))),
        ("Repos", f"{profile['public_repos']:,}", "#60a5fa", min(1.0, max(0.1, profile["public_repos"] / 40))),
        ("Followers", f"{profile['followers']:,}", "#38bdf8", min(1.0, max(0.08, profile["followers"] / 100))),
    ]

    boxes = []
    bx = 34
    bw = 188
    gap = 14
    for label, val, color, fill_ratio in stats:
        bar_w = round((bw - 32) * fill_ratio, 1)
        boxes.extend(
            [
                f'  <rect x="{bx}" y="84" width="{bw}" height="108" rx="12" fill="#07191d" fill-opacity="0.85" stroke="#1e5e58" stroke-width="1"/>',
                f'  <text x="{bx + 16}" y="110" fill="#cbd5e1" font-family="{FONT_SANS}" font-size="12" font-weight="600">{label}</text>',
                f'  <text x="{bx + 16}" y="152" fill="{color}" font-family="{FONT_SANS}" font-size="30" font-weight="800">{val}</text>',
                f'  <rect x="{bx + 16}" y="170" width="{bw - 32}" height="5" rx="2.5" fill="#18383d"/>',
                f'  <rect x="{bx + 16}" y="170" width="{bar_w}" height="5" rx="2.5" fill="{color}"/>',
            ]
        )
        bx += bw + gap

    svg = [
        card_shell(uid, w, h, inner_rect=True),
        f'  <text x="36" y="50" fill="#ffffff" font-family="{FONT_SANS}" font-size="22" font-weight="800">Profile Signal</text>',
        f'  <text x="36" y="69" fill="#5eead4" font-family="{FONT_MONO}" font-size="11.5">Live GitHub stats</text>',
        f'  <circle cx="826" cy="36" r="3" fill="#34d399"/>',
        *boxes,
        "</svg>",
    ]
    return "\n".join(svg)


def donut_svg(cx, cy, r, pct, color):
    circ = 2 * math.pi * r
    dash = circ * (pct / 100.0)
    return "\n".join(
        [
            f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#183a3e" stroke-width="7"/>',
            f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="7" stroke-dasharray="{dash:.2f} {circ:.2f}" stroke-linecap="round" transform="rotate(-90 {cx} {cy})"/>',
            f'  <text x="{cx}" y="{cy + 4}" text-anchor="middle" fill="#e2e8f0" font-family="{FONT_SANS}" font-size="11" font-weight="700">{pct}%</text>',
        ]
    )


def render_landmarks(profile):
    w, h = 860, 414
    uid = "landmarks"
    repos = profile.get("landmarks", [])[:4]

    cards = []
    positions = [(32, 64), (438, 64), (32, 232), (438, 232)]
    cw, ch = 390, 152

    for idx, repo in enumerate(repos):
        x, y = positions[idx]
        rname = html.escape(repo["name"])
        desc = repo.get("description") or "No description provided."
        if len(desc) > 46:
            desc = desc[:43] + "..."
        desc = html.escape(desc)
        lang = repo.get("language") or "Code"
        lang_color = LANG_COLORS.get(lang, "#5eead4")
        pct = repo.get("primary_pct", 100)
        stars = repo.get("stars", 0)
        rel = html.escape(repo.get("updated_rel", "recently"))
        pill_w = max(72, len(lang) * 7.5 + 22)

        cards.extend(
            [
                f'  <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" fill="#071b1f" fill-opacity="0.82" stroke="#1d5f59" stroke-width="1"/>',
                f'  <line x1="{x}" y1="{y + 28}" x2="{x + cw}" y2="{y + 28}" stroke="#144440" stroke-width="1"/>',
                f'  <text x="{x + 16}" y="{y + 19}" fill="#5eead4" font-family="{FONT_MONO}" font-size="11">• {rname}</text>',
                f'  <circle cx="{x + cw - 16}" cy="{y + 15}" r="3.5" fill="#34d399"/>',
                f'  <text x="{x + 16}" y="{y + 56}" fill="#ffffff" font-family="{FONT_SANS}" font-size="18" font-weight="800">{rname}</text>',
                f'  <text x="{x + 16}" y="{y + 77}" fill="#94a3b8" font-family="{FONT_SANS}" font-size="12">{desc}</text>',
                f'  <rect x="{x + 16}" y="{y + 92}" width="{pill_w:.0f}" height="22" rx="11" fill="#0d2f33" stroke="#1f6660" stroke-width="1"/>',
                f'  <text x="{x + 16 + pill_w / 2:.1f}" y="{y + 107}" text-anchor="middle" fill="#6ee7b7" font-family="{FONT_SANS}" font-size="11" font-weight="600">{html.escape(lang)}</text>',
                f'  <text x="{x + 16}" y="{y + 135}" fill="#64748b" font-family="{FONT_MONO}" font-size="11">★ {stars}   updated {rel}</text>',
                donut_svg(x + cw - 48, y + 92, 23, pct, lang_color),
            ]
        )

    svg = [
        card_shell(uid, w, h, inner_rect=False),
        f'  <line x1="18" y1="48" x2="{w - 18}" y2="48" stroke="#18544f" stroke-width="1"/>',
        f'  <text x="34" y="34" fill="#5eead4" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.4">PROJECTS.LIST</text>',
        f'  <text x="172" y="34" fill="#6ee7b7" fill-opacity="0.7" font-family="{FONT_MONO}" font-size="11.5">./projects.sh --all</text>',
        f'  <text x="{w - 34}" y="34" text-anchor="end" fill="#5eead4" font-family="{FONT_MONO}" font-size="11.5">{len(repos)} projects</text>',
        *cards,
        "</svg>",
    ]
    return "\n".join(svg)


def render_visit(profile):
    w, h = 860, 128
    uid = "visit"
    username = html.escape(profile["username"])
    bw, bh = 186, 50
    bx = (w - bw) / 2
    by = (h - bh) / 2

    svg = [
        card_shell(uid, w, h, inner_rect=True),
        f'  <rect x="{bx:.0f}" y="{by:.0f}" width="{bw}" height="{bh}" rx="25" fill="#071a1e" stroke="#2dd4bf" stroke-opacity="0.6" stroke-width="1.2"/>',
        f'  <circle cx="{bx + 30:.0f}" cy="{by + 25:.0f}" r="14" fill="#1e3a3d"/>',
        f'  <text x="{bx + 30:.0f}" y="{by + 29:.0f}" text-anchor="middle" fill="#e2e8f0" font-family="{FONT_SANS}" font-size="13" font-weight="700">G</text>',
        f'  <text x="{bx + 54:.0f}" y="{by + 22:.0f}" fill="#5eead4" font-family="{FONT_SANS}" font-size="11" font-weight="600">GitHub</text>',
        f'  <text x="{bx + 54:.0f}" y="{by + 38:.0f}" fill="#ffffff" font-family="{FONT_SANS}" font-size="13.5" font-weight="700">@{username}</text>',
        "</svg>",
    ]
    return "\n".join(svg)


def main():
    contrib = load_json(CONTRIB_PATH)
    profile = load_json(PROFILE_PATH)

    outputs = {
        "hero-card.svg": render_hero(profile),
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
