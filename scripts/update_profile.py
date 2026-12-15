#!/usr/bin/env python3
"""Fetch fresh contribution data and regenerate the dynamic panels.

No token required: scrapes the public fragment
https://github.com/users/<user>/contributions (same one the profile page
uses). If GITHUB_TOKEN is set it is sent as a bearer token, which only
raises rate limits — the data is public either way.

Writes data/contributions.json, then runs generate_assets.py so
year-in-code.svg and fish.svg (and every static panel) stay in sync.
The GitHub Action runs this every morning and commits any changes.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

USER = "shivvpokhariya-lgtm"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "contributions.json")
HEADERS = {"User-Agent": f"profile-readme-art/1.0 (+github.com/{USER})"}
if os.environ.get("GITHUB_TOKEN"):
    HEADERS["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"


def parse_count(tip_text: str) -> int:
    tip_text = tip_text.strip()
    if tip_text.startswith("No contributions"):
        return 0
    m = re.match(r"(\d+)\s+contributions?", tip_text)
    return int(m.group(1)) if m else 0


def fetch():
    r = requests.get(f"https://github.com/users/{USER}/contributions",
                     headers=HEADERS, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    tips = {t.get("for", ""): t.get_text(strip=True)
            for t in soup.select("tool-tip[for]")}
    days = []
    for td in soup.select("td.ContributionCalendar-day"):
        d = td.get("data-date")
        if not d:
            continue
        days.append({
            "date": d,
            "count": parse_count(tips.get(td.get("id", ""), "")),
            "level": int(td.get("data-level", 0)),
        })
    days.sort(key=lambda x: x["date"])
    total = sum(d["count"] for d in days)
    # streaks (today may still be 0 — don't break the streak on it)
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    current = 0
    for d in reversed(days):
        if d["count"] > 0:
            current += 1
        elif current == 0 and d is days[-1]:
            continue
        else:
            break
    best = max(days, key=lambda d: d["count"])
    return {
        "user": USER,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "total": total,
        "current_streak": current,
        "longest_streak": longest,
        "best_day": {"date": best["date"], "count": best["count"]},
        "days": days,
    }


def main():
    data = fetch()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print(f"fetched: {data['total']} contributions, "
          f"streak {data['current_streak']}d (longest {data['longest_streak']}d)")
    subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts", "generate_assets.py")],
                   check=True)


if __name__ == "__main__":
    main()
