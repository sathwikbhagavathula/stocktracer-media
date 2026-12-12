"""Copy built media into the repo (posts/<date>/<lang>/) and write schedule/week-2026-12-06.json."""
import json, os, shutil, datetime as dt
B = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/claude/stocktracer-media"
RAW = "https://raw.githubusercontent.com/sathwikbhagavathula/stocktracer-media/main/"
CDN = "https://cdn.jsdelivr.net/gh/sathwikbhagavathula/stocktracer-media@main/"
YT = {"te": "155953", "en": "157680"}
IG = {"te": "17841472808714445", "en": "17841426520492843"}
D = lambda s: dt.date.fromisoformat(s)

# (date, long story [published that morning], evening short story, global short)
WEEK = [
 ("2026-12-06", "silk-smitha", "chiranjeevi", "jackie-chan"),
 ("2026-12-07", "chiranjeevi", "rajinikanth", "tom-cruise"),
 ("2026-12-08", "rajinikanth", "nani", "bruce-lee"),
 ("2026-12-09", "nani", "ravi-teja", "bong-joon-ho"),
 ("2026-12-10", "ravi-teja", "savitri", "keanu-reeves"),
 ("2026-12-11", "savitri", "sridevi", "charlie-chaplin"),
 ("2026-12-12", "sridevi", "ntr", "akshay-kumar"),
 ("2026-12-13", "ntr", None, None),
]
TE_SHORT_EXISTS = {"chiranjeevi", "rajinikanth", "nani", "ravi-teja"}  # already scheduled on IG + YouTube

def morning(date):
    return "09:30" if D(date).weekday() >= 5 else "08:00"

def put(src, date, lang, name):
    rel = f"posts/{date}/{lang}/{name}"
    os.makedirs(os.path.dirname(f"{REPO}/{rel}"), exist_ok=True)
    shutil.copy2(src, f"{REPO}/{rel}")
    return rel

items = []
def add(**k):
    k["id"] = f"{k['date']}-{k['lang']}-{k['platform']}-{k['kind']}-{k['slug']}"
    items.append(k)

for date, long_slug, eve_slug, glob in WEEK:
    prev = (D(date) - dt.timedelta(days=1)).isoformat()
    for lang in ("te", "en"):
        m = json.load(open(f"{B}/out/{long_slug}/{lang}/meta.json"))["long"]
        f = put(f"{B}/out/{long_slug}/{lang}/{m['file']}", date, lang, m["file"])
        th = put(f"{B}/out/{long_slug}/{lang}/{m['thumbnail']}", date, lang, m["thumbnail"])
        add(date=date, lang=lang, platform="youtube", kind="long", slug=long_slug, account=YT[lang],
            publish_at=("2026-12-06T18:00:00+05:30" if date == "2026-12-06" else f"{date}T{morning(date)}:00+05:30"), file=f, thumbnail=th,
            title=m["title"], description=m["description"], tags=m["tags"])
    # Sunday launch: English Silk Smitha short goes out with the long
    if date == "2026-12-06":
        s = json.load(open(f"{B}/out/silk-smitha/en/meta.json"))["short"]
        f = put(f"{B}/out/silk-smitha/en/silk-smitha-short-now.mp4", date, "en", "silk-smitha-short.mp4")
        add(date=date, lang="en", platform="instagram", kind="short", slug="silk-smitha", account=IG["en"], post_at=f"{date}T18:15:00+05:30",
            slot="1815", file=f, caption=s["instagram_caption"].replace("Full story tomorrow morning on our YouTube channel!", "Full story now on our YouTube channel!"))
    if eve_slug:
        for lang in ("te", "en"):
            if lang == "te" and eve_slug in TE_SHORT_EXISTS:
                continue
            s = json.load(open(f"{B}/out/{eve_slug}/{lang}/meta.json"))["short"]
            f = put(f"{B}/out/{eve_slug}/{lang}/{s['file']}", date, lang, s["file"])
            add(date=date, lang=lang, platform="youtube", kind="short", slug=eve_slug, account=YT[lang],
                publish_at=f"{date}T19:30:00+05:30", file=f, title=s["title"], description=s["description"], tags=s["tags"])
            add(date=date, lang=lang, platform="instagram", kind="short", slug=eve_slug, account=IG[lang],
                post_at=f"{date}T19:30:00+05:30", slot="1930", file=f, caption=s["instagram_caption"])
    if glob:
        g = json.load(open(f"{B}/out/global/{glob}/meta.json"))["short"]
        f = put(f"{B}/out/global/{glob}/{g['file']}", date, "en", "global-" + g["file"])
        up = prev if date == "2026-12-06" else date
        add(date=date, lang="en", platform="youtube", kind="global", slug=glob, account=YT["en"],
            publish_at=f"{date}T21:30:00+05:30", file=f, title=g["title"], description=g["description"], tags=g["tags"])
        add(date=date, lang="en", platform="instagram", kind="global", slug=glob, account=IG["en"],
            post_at=f"{date}T21:30:00+05:30", slot="2130", file=f, caption=g["instagram_caption"])

for it in items:
    it["url"] = RAW + it["file"]; it["fallback_url"] = CDN + it["file"]
    if "thumbnail" in it:
        it["thumbnail_url"] = RAW + it["thumbnail"]
os.makedirs(f"{REPO}/schedule", exist_ok=True)
json.dump({"week": "2026-12-06 to 2026-12-13", "timezone": "Asia/Kolkata", "items": items},
          open(f"{REPO}/schedule/week-2026-12-06.json", "w"), ensure_ascii=False, indent=1)
print(len(items), "items")
for it in items:
    print(it["id"], it.get("publish_at", it.get("post_at")))
