"""Draw the stats and languages cards shown on the profile README."""
import json
import os
import sys
import urllib.request
from collections import Counter
from html import escape

USER = "GauthamiNP"
COLORS = {"Python": "#3572A5", "TypeScript": "#3178C6", "JavaScript": "#F1E05A", "HTML": "#E34C26",
          "C++": "#F34B7D", "PHP": "#4F5D95", "Jupyter Notebook": "#DA5B0B", "CSS": "#663399"}
GOLD, TEXT, BG = "#D4AF37", "#E6E6E6", "#111111"


def get(path):
    request = urllib.request.Request("https://api.github.com" + path)
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def card(title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="390" height="190" viewBox="0 0 390 190" '
            f'font-family="Segoe UI, Helvetica, Arial, sans-serif"><rect x=".5" y=".5" width="389" height="189" '
            f'rx="8" fill="{BG}" stroke="{GOLD}"/><text x="24" y="36" font-size="17" font-weight="600" '
            f'fill="{GOLD}">{escape(title)}</text>{body}</svg>\n')


def stats_card(repos, followers):
    rows = [("Public repositories", len(repos)), ("Stars", sum(r["stargazers_count"] for r in repos)),
            ("Followers", followers)]
    body = "".join(f'<text x="24" y="{76 + 36 * i}" font-size="15" fill="{TEXT}">{name}</text>'
                   f'<text x="366" y="{76 + 36 * i}" font-size="17" font-weight="600" text-anchor="end" '
                   f'fill="{TEXT}">{value}</text>' for i, (name, value) in enumerate(rows))
    return card("GitHub stats", body)


def languages_card(repos):
    counts = Counter(r["language"] for r in repos if r["language"])
    top = counts.most_common(6)
    total = sum(count for _, count in top)
    bar, legend, x = "", "", 24.0
    for i, (name, count) in enumerate(top):
        width, color = 342 * count / total, COLORS.get(name, "#999999")
        bar += f'<rect x="{x:.1f}" y="54" width="{width:.1f}" height="12" fill="{color}"/>'
        x += width
        cx, cy = 30 + 176 * (i % 2), 96 + 30 * (i // 2)
        legend += (f'<circle cx="{cx}" cy="{cy - 5}" r="5" fill="{color}"/><text x="{cx + 14}" y="{cy}" '
                   f'font-size="14" fill="{TEXT}">{escape(name)} ({count})</text>')
    return card("Main language by repository", bar + legend)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    repos, page = [], 1
    while batch := get(f"/users/{USER}/repos?per_page=100&page={page}"):
        repos += batch
        page += 1
    repos = [r for r in repos if not r["fork"] and not r["private"]]
    with open(f"{out}/stats.svg", "w") as f:
        f.write(stats_card(repos, get(f"/users/{USER}")["followers"]))
    with open(f"{out}/languages.svg", "w") as f:
        f.write(languages_card(repos))
