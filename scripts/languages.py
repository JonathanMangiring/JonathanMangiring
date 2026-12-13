"""Regenerate assets/languages.svg from the languages of your own (non-fork) public repos.

Run from the repo root:  python scripts/languages.py
"""
import datetime
import json
import os
import urllib.request

USER = "JonathanMangiring"
OUT = "assets/languages.svg"
SKIP = {"JonathanMangiring"}  # this profile repo itself

# muted palette from the portfolio; unknown languages fall back to gray
COLORS = {
    "Jupyter Notebook": "#c9a96e",
    "Python": "#8fb3a0",
    "HTML": "#8aa1c1",
    "JavaScript": "#a59cc4",
    "SQL": "#d9c7a3",
    "R": "#7fa9ad",
    "CSS": "#c99a9e",
}
FALLBACK = "#75736d"


def get(url):
    headers = {"User-Agent": "profile-readme-script", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):  # set in GitHub Actions; avoids the 60-requests/hour limit
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def main():
    repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100")
             if not r["fork"] and r["name"] not in SKIP]
    totals = {}
    for r in repos:
        for lang, n in get(r["languages_url"]).items():
            totals[lang] = totals.get(lang, 0) + n
    used = sum(1 for r in repos if r.get("language"))
    total = sum(totals.values())
    langs = sorted(totals.items(), key=lambda kv: -kv[1])[:6]

    W, H, PAD = 1200, 210, 64
    font = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
    mono = "ui-monospace, SFMono-Regular, Consolas, Menlo, monospace"
    bar_w, bar_y = W - 2 * PAD, 96

    parts, x = [], PAD
    for lang, n in langs:
        w = bar_w * n / total
        parts.append(f'<rect x="{x:.1f}" y="{bar_y}" width="{max(w - 3, 2):.1f}" height="10" rx="2" '
                     f'fill="{COLORS.get(lang, FALLBACK)}"/>')
        x += w

    legend, col_w = [], bar_w / 3
    for i, (lang, n) in enumerate(langs):
        lx, ly = PAD + (i % 3) * col_w, 146 + (i // 3) * 34
        legend.append(
            f'<circle cx="{lx + 6:.1f}" cy="{ly - 6}" r="6" fill="{COLORS.get(lang, FALLBACK)}"/>'
            f'<text x="{lx + 22:.1f}" y="{ly}" fill="#f2ede4" font-family="{font}" font-size="20">{lang}</text>'
            f'<text x="{lx + col_w - 40:.1f}" y="{ly}" fill="#9a9890" font-family="{mono}" font-size="18" '
            f'text-anchor="end">{100 * n / total:.1f}%</text>')

    month = datetime.date.today().strftime("%b %Y")
    rows = (len(langs) + 2) // 3
    H = 146 + rows * 34 + 14
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Languages used across my public repositories</title>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="#101215" stroke="#c9a96e" stroke-opacity=".25"/>
<text x="{PAD}" y="62" fill="#f2ede4" font-family="{font}" font-size="26" font-weight="600">Languages I write in</text>
<text x="{W - PAD}" y="62" fill="#c9a96e" font-family="{mono}" font-size="16" text-anchor="end">{used} original repos · {month}</text>
<rect x="{PAD}" y="{bar_y}" width="{bar_w}" height="10" rx="2" fill="#1b1f25"/>
{''.join(parts)}
{''.join(legend)}
</svg>
'''
    open(OUT, "w", encoding="utf-8").write(svg)
    print("wrote", OUT, {k: f"{100 * v / total:.1f}%" for k, v in langs})


if __name__ == "__main__":
    main()
