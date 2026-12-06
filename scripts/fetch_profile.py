#!/usr/bin/env python3
"""
Fetch public GitHub profile and repository metadata (unauthenticated REST API)
and write data/profile.json for the SVG card generators.

Run daily by .github/workflows/update-profile-art.yml.
"""
import datetime
import json
import os
import sys

import requests

USERNAME = os.environ.get("GH_PROFILE_USER", "swapnil-exxe")
OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "profile.json")
HEADERS = {
    "User-Agent": "profile-readme-bot/1.0",
    "Accept": "application/vnd.github+json",
}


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
    diff = now - dt
    secs = max(0, int(diff.total_seconds()))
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


def fetch_profile():
    user = get_json(f"https://api.github.com/users/{USERNAME}")
    repos = get_json(
        f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=100"
    )
    own_repos = [r for r in repos if isinstance(r, dict) and not r.get("fork")]
    total_stars = sum(r.get("stargazers_count", 0) for r in own_repos)

    lang_counts = {}
    for r in own_repos:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    top_languages = [
        k for k, _ in sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ][:4]

    # Top 4 recently pushed repositories with language breakdown
    own_repos.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    landmarks = []
    for r in own_repos[:4]:
        langs = {}
        try:
            langs = get_json(r["languages_url"])
        except Exception:
            if r.get("language"):
                langs = {r["language"]: 1}
        total_bytes = sum(langs.values()) or 1
        primary_lang = r.get("language") or (
            max(langs, key=langs.get) if langs else "Code"
        )
        primary_pct = (
            round(100 * langs.get(primary_lang, total_bytes) / total_bytes)
            if langs
            else 100
        )
        lang_slices = [
            {"name": k, "pct": round(100 * v / total_bytes, 1)}
            for k, v in sorted(langs.items(), key=lambda kv: -kv[1])
        ]
        landmarks.append(
            {
                "name": r["name"],
                "description": r.get("description") or "No description provided.",
                "language": primary_lang,
                "primary_pct": primary_pct,
                "languages": lang_slices,
                "stars": r.get("stargazers_count", 0),
                "updated_at": r.get("pushed_at") or r.get("updated_at"),
                "updated_rel": relative_time(
                    r.get("pushed_at") or r.get("updated_at")
                ),
                "url": r.get("html_url"),
            }
        )

    return {
        "username": USERNAME,
        "name": user.get("name") or USERNAME,
        "bio": user.get("bio") or "",
        "public_repos": user.get("public_repos", len(own_repos)),
        "followers": user.get("followers", 0),
        "total_stars": total_stars,
        "top_languages": top_languages,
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
