#!/usr/bin/env python3
"""Builds assets/languages.svg: language usage across a user's public GitHub repositories.

Uses only the standard library. Set GITHUB_TOKEN to avoid rate limits.
Usage: python scripts/languages.py [username]
"""
import json, os, sys, urllib.request
from html import escape

USER = sys.argv[1] if len(sys.argv) > 1 else "adibgafur"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "languages.svg")
COLORS = {"Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "HTML": "#e34c26",
          "CSS": "#8a63d2", "Java": "#b07219", "Jupyter Notebook": "#DA5B0B", "Shell": "#89e051",
          "Dockerfile": "#384d54", "C": "#8a8a8a", "C++": "#f34b7d", "SQL": "#e38c00"}


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "lang-chart"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def collect():
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    total, count = {}, 0
    for r in repos:
        if r["fork"]:
            continue
        count += 1
        for lang, n in get(r["languages_url"]).items():
            total[lang] = total.get(lang, 0) + n
    return total, count


def render(total, repos, top=7):
    s = sum(total.values()) or 1
    items = sorted(total.items(), key=lambda kv: -kv[1])
    shown = [(k, v / s * 100) for k, v in items[:top]]
    rest = sum(v for _, v in items[top:]) / s * 100
    if rest > 0.05:
        shown.append(("Other", rest))
    W, pad = 800, 36
    inner = W - 2 * pad
    H = 150 + len(shown) * 34 + 24
    F = "font-family=\"Georgia,'Times New Roman',serif\""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Language usage across public repositories">',
         f'<rect width="{W}" height="{H}" rx="22" fill="#0d1128"/>',
         f'<text x="{pad}" y="52" {F} font-size="26" font-weight="700" fill="#edf0ff">Language usage</text>',
         f'<text x="{pad}" y="78" {F} font-size="15" fill="#a9b0d6">Across {repos} public repositories · updated automatically</text>',
         f'<clipPath id="c"><rect x="{pad}" y="98" width="{inner}" height="16" rx="8"/></clipPath><g clip-path="url(#c)">']
    x = float(pad)
    for name, p in shown:
        w = inner * p / 100
        o.append(f'<rect x="{x:.1f}" y="98" width="{max(w - 2, 1):.1f}" height="16" fill="{COLORS.get(name, "#8b93b8")}"/>')
        x += w
    o.append("</g>")
    y = 150
    for name, p in shown:
        col = COLORS.get(name, "#8b93b8")
        o.append(f'<circle cx="{pad + 6}" cy="{y}" r="6" fill="{col}"/>')
        o.append(f'<text x="{pad + 22}" y="{y + 5}" {F} font-size="16" fill="#edf0ff">{escape(name)}</text>')
        bx, bw = pad + 190, inner - 190 - 70
        o.append(f'<rect x="{bx}" y="{y - 5}" width="{bw}" height="10" rx="5" fill="#232a55"/>')
        o.append(f'<rect x="{bx}" y="{y - 5}" width="{max(bw * p / 100, 4):.1f}" height="10" rx="5" fill="{col}"/>')
        o.append(f'<text x="{W - pad}" y="{y + 5}" text-anchor="end" {F} font-size="16" fill="#a9b0d6">{p:.1f}%</text>')
        y += 34
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    total, repos = collect()
    if not total:
        sys.exit("No language data found")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(render(total, repos))
    print("Wrote", os.path.normpath(OUT))
