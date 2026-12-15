#!/usr/bin/env python3
"""Fetch live GitHub data for the red squares profile. Runs in the
update-red-profile GitHub Action every 2 hours (and on push).
Writes data/contributions.json + data/profile.json."""
import json, os, urllib.request

USER = "shivvpokhariya-lgtm"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = os.environ.get("GITHUB_TOKEN", "")

def api(url, payload=None):
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None)
    req.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)

# --- contributions calendar + totals (GraphQL) ---
q = """query($login:String!){user(login:$login){contributionsCollection{
  totalCommitContributions totalPullRequestContributions totalIssueContributions
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
cc = api("https://api.github.com/graphql", {"query": q, "variables": {"login": USER}})["data"]["user"]["contributionsCollection"]
days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
def level(c):
    return 0 if c == 0 else 1 if c <= 2 else 2 if c <= 5 else 3 if c <= 9 else 4
contributions = {
    "total": {"lastYear": cc["contributionCalendar"]["totalContributions"]},
    "contributions": [{"date": d["date"], "count": d["contributionCount"],
                       "level": level(d["contributionCount"])} for d in days],
}

# --- repos: stars, languages, project meta ---
repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
own = [r for r in repos if not r["fork"]]
lang_bytes = {}
for r in own:
    for lang, n in api(r["languages_url"]).items():
        lang_bytes[lang] = lang_bytes.get(lang, 0) + n
total_bytes = sum(lang_bytes.values()) or 1
languages = [[name, round(n / total_bytes * 100, 2)]
             for name, n in sorted(lang_bytes.items(), key=lambda kv: -kv[1])[:6]]

projects = {}
for name in ("aarthik", "sableshield", "mirai-progression-tracker"):
    r = next((x for x in repos if x["name"] == name), None)
    if r:
        projects[name] = {"stars": r["stargazers_count"], "forks": r["forks_count"]}

profile = {
    "stats": {
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "stars": sum(r["stargazers_count"] for r in own),
        "repos": len(own),
    },
    "languages": languages,
    "projects": projects,
}

os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(contributions, open(os.path.join(ROOT, "data", "contributions.json"), "w"))
json.dump(profile, open(os.path.join(ROOT, "data", "profile.json"), "w"), indent=1)
print("contributions:", contributions["total"]["lastYear"], profile)
