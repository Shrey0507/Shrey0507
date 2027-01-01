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
    return f'<text x="24" y="{i * 40 + 28}">{escape((repo + ": " + msg)[:78])}</text>'

h = len(items) * 40
rows = "".join(row(i, x) for i, x in enumerate(items + items))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300" role="img" aria-label="Latest commits and merges">
<style>text{{font:bold 16px Consolas,Menlo,monospace;fill:#6ee787}}.roll{{animation:r {len(items)*2.5}s linear infinite}}@keyframes r{{to{{transform:translateY(-{h}px)}}}}
.dot{{animation:b 1.4s steps(2) infinite}}@keyframes b{{50%{{opacity:.2}}}}</style>
<rect width="800" height="300" rx="10" fill="#0d1117" stroke="#3a4050" stroke-width="8"/>
<text x="24" y="40">$ git log --oneline</text>
<svg y="60" width="800" height="225" viewBox="0 0 800 225"><g class="roll">{rows}</g></svg></svg>'''
open("feed.svg", "w", encoding="utf-8").write(svg)
print(len(items), "items")
