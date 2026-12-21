"""Compute the public repository snapshot and calendar summaries."""

from collections import Counter
from datetime import date, timedelta
from itertools import pairwise


def streak(days: list[int]) -> tuple[int, int]:
    current = best = 0
    for count in days:
        current = current + 1 if count else 0
        best = max(best, current)
    return current, best


def safe_count(x: int) -> int:
    if type(x) is not int or x < 0:
        raise ValueError("Expected an unsigned integer")
    return x


def summarize(user: dict, repos: list) -> dict:
    activity = user["contributionsCollection"]
    if activity["restrictedContributionsCount"]:
        raise ValueError("Use a public-only token to refresh contributions")
    calendar = activity["contributionCalendar"]
    entries = [d for w in calendar["weeks"] for d in w["contributionDays"]]
    days = [date.fromisoformat(e["date"]) for e in entries]
    counts = [safe_count(e["contributionCount"]) for e in entries]
    if (
        not 364 <= len(days) <= 366
        or any(y - x != timedelta(days=1) for x, y in pairwise(days))
        or sum(counts) != calendar["totalContributions"]
    ):
        raise ValueError("Calendar does not reconcile")
    current, best = streak(counts)
    languages = Counter()
    changes = {}
    for repo in repos:
        if repo["isFork"]:
            continue
        for edge in repo["languages"]["edges"]:
            languages[edge["node"]["name"]] += safe_count(edge["size"])
        for record in repo["changes"]:
            changes[record["oid"]] = (
                safe_count(record["additions"]),
                safe_count(record["deletions"]),
            )
    if not sum(languages.values()):
        raise ValueError("No language data")
    top = sorted(languages.items(), key=lambda pair: (-pair[1], pair[0]))[:5]
    return {
        "repos": len(repos),
        "commits": len(changes),
        "stars": sum(safe_count(r["stargazerCount"]) for r in repos),
        "followers": safe_count(user["followers"]["totalCount"]),
        "contributions": sum(counts),
        "additions": sum(a for a, _ in changes.values()),
        "deletions": sum(d for _, d in changes.values()),
        "languages": [
            (name, 100 * size / sum(languages.values())) for name, size in top
        ],
        "current": current,
        "best": best,
        "active": sum(value > 0 for value in counts),
        "issues": safe_count(activity["totalIssueContributions"]),
        "prs": safe_count(activity["totalPullRequestContributions"]),
        "daily": counts,
        "start": days[0],
        "end": days[-1],
    }


def duration(days: int) -> str:
    return f"{days} day" if days == 1 else f"{days} days"


def readable(stats: dict) -> str:
    from html import escape

    lines = [
        "# Public GitHub activity",
        "",
        f"Calendar window from {stats['start']} through {stats['end']} UTC.",
        "",
        "## Public repositories",
        "",
        f"- Owned repositories — {stats['repos']:,}",
        f"- Authored commits on default branches — {stats['commits']:,}",
        f"- Stars received — {stats['stars']:,}",
        f"- Followers — {stats['followers']:,}",
        f"- Lines added — {stats['additions']:,}",
        f"- Lines removed — {stats['deletions']:,}",
        "",
        "## Contribution calendar",
        "",
        f"- Contributions — {stats['contributions']:,}",
        f"- Pull requests opened — {stats['prs']:,}",
        f"- Issues opened — {stats['issues']:,}",
        f"- Active days — {stats['active']:,}",
        f"- Current streak — {duration(stats['current'])}",
        f"- Longest streak in this window — {duration(stats['best'])}",
        "",
        "## Language share by bytes",
        "",
    ]
    for name, value in stats["languages"]:
        label = "".join(ch for ch in name if ch.isalnum() or ch in " #-+./")
        lines.append(f"- {escape(label)} — {value:.1f}%")
    lines.extend(
        [
            "",
            "## Active days",
            "",
            "Dates omitted within the window have zero contributions.",
            "",
            "| Date | Contributions |",
            "| --- | ---: |",
        ]
    )
    for i, value in enumerate(stats["daily"]):
        if value:
            lines.append(f"| {stats['start'] + timedelta(days=i)} | {value:,} |")
    return "\n".join(lines) + "\n"
