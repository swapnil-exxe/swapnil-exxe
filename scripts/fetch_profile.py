#!/usr/bin/env python3
"""
Fetch public GitHub profile, live avatar, and repository metadata
(unauthenticated REST API) and write data/profile.json + data/avatar_live.jpg.

Run daily by .github/workflows/update-profile-art.yml.
"""
import datetime
import json
import os
import sys

import requests

USERNAME = os.environ.get("GH_PROFILE_USER", "swapnil-exxe")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_PATH = os.path.join(ROOT, "data", "profile.json")
AVATAR_OUT = os.path.join(ROOT, "data", "avatar_live.jpg")
HEADERS = {
    "User-Agent": "profile-readme-bot/1.0",
    "Accept": "application/vnd.github+json",
}

# Curated featured projects (matching user's resume & GitHub repos)
CURATED_PROJECTS = [
    {
        "repo": "MPLADS-AI-Command-Center-AI-Powered-Government-Analytics-Platform",
        "display": "MPLADS-AI-Command-Center",
        "description": "SIH 2026 national governance analytics platform processing 98,825 works with 4 ML engines & FastAPI.",
        "language": "Python",
        "primary_pct": 88,
        "updated_fallback": "SIH 2026",
    },
    {
        "repo": "LOOP",
        "display": "LOOP",
        "description": "Full-stack placements & stories hub scaled to 100+ students with verified journeys & MongoDB admin.",
        "language": "JavaScript",
        "primary_pct": 94,
        "updated_fallback": "Live",
    },
    {
        "repo": "ShelfLife",
        "display": "ShelfLife",
        "description": "Hackathon-winning AI bookmarking & curation engine with visual decay & real-time WebSocket collab.",
        "language": "JavaScript",
        "primary_pct": 92,
        "updated_fallback": "Live",
    },
    {
        "repo": "Al-Voice-Cloning-Detection",
        "display": "Al-Voice-Cloning-Detection",
        "description": "AI voice cloning detection system built with TypeScript and ML audio authenticity analysis.",
        "language": "TypeScript",
        "primary_pct": 95,
        "updated_fallback": "ML Audio",
    },
    {
        "repo": "apex-fitness",
        "display": "apex-fitness",
        "description": "Full-stack fitness tracking & workout analytics web app with interactive progress dashboards.",
        "language": "JavaScript",
        "primary_pct": 92,
        "updated_fallback": "Web App",
    },
]


def get_json(url):
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return resp.json()


def relative_time(iso_str):
    if not iso_str:
        return "recently"
    dt = datetime.datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=datetime.timezone.utc
    )
    now = datetime.datetime.now(datetime.timezone.utc)
    secs = max(0, int((now - dt).total_seconds()))
    if secs < 3600:
        return f"{max(1, secs // 60)}m ago"
    if secs < 86400:
        return f"{secs // 3600}h ago"
    days = secs // 86400
    if days < 30:
        return f"{days}d ago"
    months = days // 30
    if months < 12:
        return f"{months}mo ago"
    return f"{days // 365}y ago"


def download_avatar(url):
    if not url:
        return
    resp = requests.get(url, headers={"User-Agent": "profile-readme-bot/1.0"}, timeout=20)
    resp.raise_for_status()
    os.makedirs(os.path.dirname(AVATAR_OUT), exist_ok=True)
    with open(AVATAR_OUT, "wb") as f:
        f.write(resp.content)


def fetch_profile():
    user = get_json(f"https://api.github.com/users/{USERNAME}")
    download_avatar(user.get("avatar_url"))

    repos = get_json(
        f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=100"
    )
    own_repos = [r for r in repos if isinstance(r, dict) and not r.get("fork")]
    repo_map = {r["name"]: r for r in own_repos}
    total_stars = sum(r.get("stargazers_count", 0) for r in own_repos)

    lang_counts = {}
    for r in own_repos:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    total_lang_repos = sum(lang_counts.values()) or 1
    language_breakdown = [
        {"name": k, "pct": round(100 * v / total_lang_repos)}
        for k, v in sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ][:5]

    landmarks = []
    for item in CURATED_PROJECTS:
        r = repo_map.get(item["repo"])
        primary_lang = item["language"]
        primary_pct = item["primary_pct"]
        stars = 0
        updated_rel = item["updated_fallback"]
        url = f"https://github.com/{USERNAME}/{item['repo']}"
        if r:
            stars = r.get("stargazers_count", 0)
            updated_rel = f"updated {relative_time(r.get('pushed_at') or r.get('updated_at'))}"
            url = r.get("html_url", url)
            primary_lang = r.get("language") or primary_lang
            try:
                langs = get_json(r["languages_url"])
                total_bytes = sum(langs.values()) or 1
                if primary_lang in langs:
                    primary_pct = round(100 * langs[primary_lang] / total_bytes)
            except Exception:
                pass

        landmarks.append(
            {
                "name": item["display"],
                "repo": item["repo"],
                "description": item["description"],
                "language": primary_lang,
                "primary_pct": primary_pct,
                "stars": stars,
                "updated_rel": updated_rel,
                "url": url,
            }
        )

    return {
        "username": USERNAME,
        "name": "Swapnil Patil",
        "headline": "B.Tech CSE @ SPIT · Full-Stack & AI/ML Builder",
        "highlights": "SIH 2025 & 2026 · Adobe Hackathon · Amazon ML Challenge · Oracle AI Certified",
        "email": "swapni15x@gmail.com",
        "public_repos": user.get("public_repos", len(own_repos)),
        "followers": user.get("followers", 0),
        "total_stars": total_stars,
        "top_languages": ["Python", "TypeScript", "React", "FastAPI", "Java"],
        "language_breakdown": language_breakdown,
        "landmarks": landmarks,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        ),
    }


if __name__ == "__main__":
    try:
        data = fetch_profile()
    except Exception as exc:
        if os.path.exists(OUT_PATH):
            print(f"warning: failed to refresh profile ({exc}); keeping cached data", file=sys.stderr)
            sys.exit(0)
        raise
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w") as f:
        json.dump(data, f, indent=2)
