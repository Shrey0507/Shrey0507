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

def weather():
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=12.97&longitude=77.59&current=temperature_2m,weather_code,is_day"
        w = json.load(urllib.request.urlopen(url, timeout=10))["current"]
        return w["weather_code"], w["is_day"], f'{round(w["temperature_2m"])}°C'
    except Exception:
        return 0, 0, ""

def box(x, y, w, h, c, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>'

code, day, temp = weather()
sky = ("#8fd0f5" if code < 3 else "#93a7b8") if day else "#17234d"
view = box(48, 58, 204, 164, sky)
view += f'<circle cx="212" cy="94" r="18" fill="{"#ffd34d" if day else "#f4f0d0"}"/>'
if code >= 2:
    view += '<g class="cloud" fill="#d5dde8"><rect x="60" y="88" width="66" height="18" rx="9"/><rect x="76" y="76" width="34" height="22" rx="11"/></g>'
for x, h in [(48,50),(82,82),(118,60),(156,96),(196,66),(226,44)]:
    view += box(x, 222-h, 30, h, "#0d1330") + box(x+8, 232-h, 6, 6, "#ffd77a") + box(x+18, 248-h, 6, 6, "#ffd77a")
if code >= 51:
    view += "".join(f'<path class="rain" style="animation-delay:-{i*.13:.2f}s" d="M{56+i*14} 58l-4 14" stroke="#bfe3ff" stroke-width="2"/>' for i in range(14))

lines = "".join(f'<text x="8" y="{i*22+18}">{escape((r + ": " + m)[:38])}</text>' for i, (_, r, m, _) in enumerate(items + items))
h = len(items) * 22

lights = '<path d="M0 16Q100 44 200 16T400 16T600 16T800 16" fill="none" stroke="#111"/>'
lights += "".join(f'<circle class="glow" style="animation-delay:-{i*.3:.1f}s" cx="{x}" cy="{30 if x%200==100 else 24}" r="5" fill="{["#ffd34d","#ff7a90","#6ee7c8"][i%3]}"/>' for i, x in enumerate(range(50, 800, 50)))

# blocky cat on the window sill
cat = '<g transform="translate(70 176)">' + box(0,22,48,26,"#e8943a") + box(34,2,34,30,"#e8943a") + box(34,-8,10,10,"#e8943a") + box(58,-8,10,10,"#e8943a")
cat += box(48,20,20,12,"#fff3df") + box(12,22,8,26,"#b9641f") + '<g class="blink">' + box(42,12,6,7,"#173b2a") + box(57,12,6,7,"#173b2a") + '</g>'
cat += box(55,22,6,4,"#d9647a") + '<g class="tail">' + box(-10,8,10,34,"#b9641f") + '</g></g>'

dog = '<g class="breathe"><ellipse cx="128" cy="374" rx="58" ry="26" fill="#b98552"/><circle cx="178" cy="374" r="24" fill="#c8945f"/><path d="M166 354l-10 26 18-8z" fill="#7d5330"/><path d="M174 372q7 6 14 0" stroke="#3a2415" stroke-width="3" fill="none"/><circle cx="199" cy="380" r="5" fill="#3a2415"/><path d="M76 374q-24 22 22 22" stroke="#c8945f" stroke-width="12" fill="none" stroke-linecap="round"/></g><text class="z" x="196" y="345">z z</text>'

room = box(0,0,800,420,"#2b2147") + box(0,320,800,100,"#5a3b34")
room += "".join(box(0, y, 800, 3, "#432a26") for y in (346, 378, 408))
room += box(38,48,224,184,"#c9a27a") + view + box(147,58,6,164,"#c9a27a") + box(30,224,240,12,"#a87d56")
room += box(292,284,390,16,"#a8713f") + box(310,300,14,90,"#7b4f2c") + box(650,300,14,90,"#7b4f2c")
room += box(310,82,354,190,"#11131a",'rx="10"') + box(320,92,334,170,"#0d1117") + box(284,270,406,14,"#b8bfcc",'rx="6"')
room += f'<text x="328" y="112">$ git log --oneline</text><svg x="320" y="122" width="334" height="136"><g class="roll">{lines}</g></svg>'
room += box(706,250,30,34,"#c77b3b",'rx="4"') + '<g class="steam" stroke="#fff" stroke-width="3" fill="none"><path d="M714 242q-8-10 0-20M728 242q-8-10 0-20"/></g>'
room += box(690,70,88,120,"#f4e9cf") + '<g style="fill:#2b2147;font:bold 17px Verdana" text-anchor="middle"><text x="734" y="106">ship</text><text x="734" y="132">then</text><text x="734" y="158">sleep</text></g>'

css = f"""text{{font:bold 13px Consolas,monospace;fill:#6ee787}}
.roll{{animation:roll {len(items)*2}s linear infinite}}@keyframes roll{{to{{transform:translateY(-{h}px)}}}}
.rain{{animation:rain .8s linear infinite}}@keyframes rain{{to{{transform:translateY(160px)}}}}
.cloud{{animation:drift 9s ease-in-out infinite alternate}}@keyframes drift{{to{{transform:translateX(90px)}}}}
.glow,.z{{animation:glow 2s ease-in-out infinite alternate}}@keyframes glow{{to{{opacity:.3}}}}
.blink{{animation:blink 5s infinite}}@keyframes blink{{96%{{opacity:0}}}}
.tail{{animation:tail 1.6s ease-in-out infinite alternate;transform-origin:-5px 42px}}@keyframes tail{{to{{transform:rotate(-18deg)}}}}
.breathe{{animation:br 3s ease-in-out infinite alternate}}@keyframes br{{to{{transform:translateY(-3px)}}}}
.steam{{animation:glow 1.5s infinite alternate}}"""

sign = box(292,40,390,32,"#f4e9cf",'rx="4"') + f'<text x="487" y="62" text-anchor="middle" style="fill:#2b2147;font:bold 19px Verdana">SHREYANK YELIGAR</text>'
temp_label = f'<text x="150" y="254" text-anchor="middle" style="fill:#fff">Bengaluru {temp}</text>'
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 420" role="img" aria-label="Hostel room with live Bengaluru weather and recent commits"><style>{css}</style>{room}{lights}{sign}{temp_label}{cat}{dog}</svg>'
def t(x, y, text, size=15, color="#2b2147", bold=False):
    return f'<text x="{x}" y="{y}" style="fill:{color};font:{"bold " if bold else ""}{size}px Verdana">{escape(text)}</text>'

# noticeboard: about me
p = box(0,420,800,520,"#2b2147") + box(30,440,740,120,"#a8713f",'rx="8"') + box(44,452,712,96,"#f4e9cf") + '<circle cx="400" cy="452" r="7" fill="#e0556b"/>'
p += t(68,485,"About me",20,bold=True) + t(68,512,"Full-stack developer who likes what happens after the button click.") + t(68,535,"CSE at SJBIT, class of 2028. Looking for full-stack and backend internships.")
# two doors: projects
p += t(30,598,"Rooms I've built",20,"#f4e9cf",True)
for x, name, l1, l2, stack, c in [
    (30,"NIVASA","Smart hostel management with","role-based, per-hostel access","Node.js, Express, PostgreSQL, React","#6ee7c8"),
    (410,"WholesaleFlow","Inventory and orders with","trigger-driven stock updates","Python, Flask, MySQL, Bootstrap","#ffd34d")]:
    p += box(x,614,360,140,c,'rx="10"') + box(x+326,678,14,14,"#2b2147",'rx="7"') + t(x+20,646,name,19,bold=True) + t(x+20,674,l1,14) + t(x+20,694,l2,14) + t(x+20,734,stack,12,bold=True)
# bookshelf: skills
p += t(30,794,"On my shelf",20,"#f4e9cf",True)
for row_y, books in [(812,["Java","Python","JavaScript","SQL","C","C++"]),(874,["Node.js","Express","Flask","React","PostgreSQL","MySQL"])]:
    for i, b in enumerate(books):
        c = ["#ff7a90","#ffd34d","#6ee7c8","#8fd0f5","#c9a4ff","#ffab6b"][i]
        p += box(36+i*122,row_y,116,40,c,'rx="4"') + t(48+i*122,row_y+25,b,14,bold=True)
    p += box(30,row_y+40,740,8,"#a8713f")
svg = svg.replace('viewBox="0 0 800 420"', 'viewBox="0 0 800 940"').replace("</svg></svg>", "</svg></svg>")
svg = svg[:-len("</svg>")] + p + "</svg>"
open("feed.svg", "w", encoding="utf-8").write(svg)
print(len(items), "items")
