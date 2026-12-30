"""Refreshes data/profile.json from the GitHub API. Public data only.

Needs GITHUB_TOKEN; the one that GitHub Actions provides is enough.
"""
import json
import os
import re
import urllib.request
from collections import Counter

from pixel import ROOT

LOGIN = "sadowee"
PROJECTS = ["SkiPS", "pipefault"]         # cards in the README, in this order
COMMITS = 14                              # how many the right monitor scrolls through
SOURCES = [                               # real code for the left monitor
    ("pipefault", "src/pipefault/runner.py"),
    ("SkiPS", "app/status.js"),
    ("pipefault", "src/pipefault/models.py"),
    ("SkiPS", "app/offline.js"),
]

QUERY = """
query($login: String!) {
  user(login: $login) {
    name bio
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
    repositories(first: 50, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes {
        name description stargazerCount
        primaryLanguage { name }
        languages(first: 10) { edges { size node { name } } }
        defaultBranchRef { target { ... on Commit { history(first: 50) {
          nodes { messageHeadline committedDate parents { totalCount } author { user { login } } }
        } } } }
      }
    }
  }
}
"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def streaks(counts):
    best = run = 0
    for n in counts:
        run = run + 1 if n else 0
        best = max(best, run)
    current = 0
    # A day that has only just started does not break the streak.
    for n in reversed(counts[:-1] if counts and not counts[-1] else counts):
        if not n:
            break
        current += 1
    return current, best


def excerpt(text, size=26, chars=27):
    """The stretch of a file that starts at a definition and fits a narrow monitor best."""
    lines = [l.rstrip() for l in text.expandtabs(4).splitlines()]
    if any(re.match(r"    \S", l) for l in lines) and not any(re.match(r"  \S", l) for l in lines):
        lines = [narrow(l) for l in lines]
    starts = [i for i, l in enumerate(lines) if re.match(r"(@|class |(async )?def |(export )?(async )?(function|const) )", l)]
    if not starts:
        return lines[:size]

    def fit(i):
        part = lines[i:i + size]
        return sum(0 < len(l) <= chars for l in part) - (size - len(part))

    best = max(starts, key=lambda i: (fit(i), -i))
    part = lines[best:best + size]
    while part and not part[-1]:
        part.pop()
    return part


def narrow(line):
    """Show four-space indentation as two, so more of each line fits on the screen."""
    body = line.lstrip()
    return " " * ((len(line) - len(body)) // 2) + body


def source(repo, path, token):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{LOGIN}/{repo}/contents/{path}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.raw+json", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode("utf-8", "replace")


def sources(old, get):
    """Fresh excerpts; a file that has moved or cannot be read keeps its last one."""
    before, out = {(s["repo"], s["path"]): s for s in old.get("sources", [])}, []
    for repo, path in SOURCES:
        try:
            out.append({"repo": repo, "path": path, "lines": excerpt(get(repo, path))})
        except OSError as e:
            print(f"kept the old excerpt of {repo}/{path}: {e}")
            if (repo, path) in before:
                out.append(before[repo, path])
    return out


def shape(user, old):
    c = user["contributionsCollection"]
    days = [d for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    repos = [r for r in user["repositories"]["nodes"] if r["name"].lower() != LOGIN.lower()]
    current, best = streaks([d["contributionCount"] for d in days])

    langs, commits = Counter(), []
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] += e["size"]
        for n in ((r["defaultBranchRef"] or {}).get("target") or {}).get("history", {}).get("nodes", []):
            who = (n["author"] or {}).get("user") or {}
            if who.get("login", "").lower() == LOGIN.lower() and n["parents"]["totalCount"] < 2:
                commits.append((n["committedDate"], r["name"], n["messageHeadline"]))
    commits.sort(reverse=True)

    by_name = {r["name"].lower(): r for r in repos}
    cards = []
    for name in PROJECTS:
        r = by_name.get(name.lower())
        before = next((p for p in old["projects"] if p["name"].lower() == name.lower()), None)
        if r:
            cards.append({"name": r["name"], "description": r["description"] or "",
                          "language": (r["primaryLanguage"] or {}).get("name", "Text"), "stars": r["stargazerCount"]})
        elif before:
            cards.append(before)
    return {
        "as_of": days[-1]["date"], "login": LOGIN,
        "name": user["name"] or LOGIN, "bio": user["bio"] or "",
        "totals": {"commits": c["totalCommitContributions"], "pull_requests": c["totalPullRequestContributions"],
                   "contributions": c["contributionCalendar"]["totalContributions"]},
        "current_streak": current, "best_streak": best,
        "languages": [name for name, _ in langs.most_common(6)],
        "projects": cards,
        "commits": [{"repo": r, "message": m} for _, r, m in commits[:COMMITS]] or old["commits"],
        "calendar": [[d["date"], LEVELS.index(d["contributionLevel"])] for d in days if d["contributionCount"]],
    }


def main():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        reply = json.load(res)
    if reply.get("errors"):
        raise SystemExit(f"GitHub API error: {reply['errors']}")
    path = ROOT / "data" / "profile.json"
    old = json.loads(path.read_text())
    data = shape(reply["data"]["user"], old)
    data["sources"] = sources(old, lambda repo, file: source(repo, file, os.environ["GITHUB_TOKEN"]))
    path.write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    main()
