import json, os, urllib.request
from html import escape
USER = "Shrey0507"

def get(path):
    req = urllib.request.Request("https://api.github.com" + path)
    if os.getenv("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    return json.load(urllib.request.urlopen(req))

items = []
for repo in get(f"/users/{USER}/repos?sort=pushed&per_page=8"):
    try:
        for c in get(f"/repos/{USER}/{repo['name']}/commits?author={USER}&per_page=8"):
            items.append((c["commit"]["author"]["date"], repo["name"],
                          c["commit"]["message"].split("\n")[0], len(c["parents"]) > 1))
    except urllib.error.HTTPError as e:
        if e.code != 409: raise  # 409 = empty repo
items = sorted(items, reverse=True)[:12]
if not items: raise SystemExit("No commits found")

def row(i, item):
    date, repo, msg, merge = item
    y = i * 40 + 28
    color, tag = ("#7ee0ff", "MERGE") if merge else ("#ffc857", "COMMIT")
    return (f'<g fill="{color}"><text x="28" y="{y}">{date[5:10]}</text><text x="110" y="{y}">{escape(repo[:16])}</text>'
            f'<text x="290" y="{y}" fill="#f5f2e8">{escape(msg[:46])}</text><text x="772" y="{y}" text-anchor="end">{tag}</text></g>'
            f'<path d="M20 {y+13}H780" stroke="#2c2f36"/>')

h = len(items) * 40
rows = "".join(row(i, x) for i, x in enumerate(items + items))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300" role="img" aria-label="Latest commits and merges">
<style>text{{font:15px Consolas,Menlo,monospace}}.roll{{animation:r {len(items)*2.5}s linear infinite}}@keyframes r{{to{{transform:translateY(-{h}px)}}}}
.dot{{animation:b 1.4s steps(2) infinite}}@keyframes b{{50%{{opacity:.2}}}}</style>
<rect width="800" height="300" rx="16" fill="#15171c"/>
<text x="28" y="38" fill="#f5f2e8" style="font:bold 22px Verdana">Departures from Shreyank's keyboard</text>
<circle class="dot" cx="764" cy="31" r="7" fill="#ff5a5f"/>
<svg y="60" width="800" height="225" viewBox="0 0 800 225"><g class="roll">{rows}</g></svg></svg>'''
open("feed.svg", "w", encoding="utf-8").write(svg)
print(len(items), "items")
