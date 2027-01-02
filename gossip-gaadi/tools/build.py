"""Build all deliverables for one story or the global shorts.
usage: python3 build.py story <slug> <te|en> [--no-short]
       python3 build.py global <slug>
Outputs go to build/out/<slug>/<lang>/ ; metadata json next to them."""
import sys, os, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gg
import numpy as np, soundfile as sf

B = gg.B; S = gg.S
FOOT = {
 "te": "\n\n⏱ Chapters\n{ch}\n\n🛺 Gossip Gaadi: సినిమా తెర వెనుక నిజాలు. Gossip కాదు, నిజాలు మాత్రమే.\n🔔 రోజూ కొత్త కథ కోసం సబ్‌స్క్రైబ్ చేయండి: https://youtube.com/@gossipgaadi\n📸 Instagram: https://instagram.com/gossip_gaadi\n🌍 English version: https://youtube.com/@GossipGaadiEnglish\n\n{tags}",
 "en": "\n\n⏱ Chapters\n{ch}\n\n🛺 Gossip Gaadi English: untold stories from Indian and world cinema. Facts only, no rumours.\n🔔 Subscribe for a new story every day: https://youtube.com/@GossipGaadiEnglish\n📸 Instagram: https://instagram.com/gossip_gaadi_english\n🎬 Watch in Telugu: https://youtube.com/@gossipgaadi\n\n{tags}",
}
SHORT_FOOT = {
 "te": "\n\nపూర్తి కథ రేపు ఉదయం మా ఛానల్‌లో: https://youtube.com/@gossipgaadi\n📸 Instagram: @gossip_gaadi\n\n#Shorts #Tollywood #TeluguFacts #GossipGaadi",
 "en": "\n\nFull story tomorrow morning on our channel: https://youtube.com/@GossipGaadiEnglish\n📸 Instagram: @gossip_gaadi_english\n\n#Shorts #IndianCinema #CinemaFacts #GossipGaadi",
}
BRAND = {"te": "Gossip Gaadi", "en": "Gossip Gaadi English"}

def hashtags(lang, name):
    base = "#" + "".join(name.split())
    return f"{base} #TeluguCinema #Tollywood #UntoldStory #GossipGaadi" if lang == "te" else f"{base} #IndianCinema #UntoldStory #CinemaFacts #GossipGaadi"

def story(slug, lang, do_short=True):
    st = json.load(open(f"{S}/stories/{slug}.json"))
    L = st[lang]; lines = L["lines"]
    out = f"{B}/out/{slug}/{lang}"; os.makedirs(out, exist_ok=True)
    vdir = f"{B}/voice/{slug}/{lang}"
    if lang == "en":
        durs = gg.en_voice(lines, vdir)
    else:
        durs = gg.te_voice_from_job(f"{B}/jobs/{slug}.json", vdir)
        assert len(durs) == len(lines), (len(durs), len(lines))
    # long
    gg.join_voice(vdir, len(lines), f"{out}/voice_long.wav")
    imgs = gg.render_cards(lines, durs, "land", BRAND[lang], f"{B}/cards/{slug}/{lang}", "L")
    total = gg.make_video(imgs, durs, f"{out}/voice_long.wav", f"{out}/{slug}-long.mp4", extra=(f"{B}/assets/outro_{lang}.mp4", 20, "video"))
    gg.thumb(L["thumb"], lang, f"{out}/{slug}-thumb.png")
    ch = gg.chapters(lines, durs, lang)
    yt = L["youtube"]
    meta = {"long": {"file": f"{slug}-long.mp4", "duration": round(total, 1), "title": yt["title"][:100],
                     "description": (yt["description"] + FOOT[lang].format(ch="\n".join(ch), tags=hashtags(lang, st["name_en"])))[:4900],
                     "tags": yt["tags"], "thumbnail": f"{slug}-thumb.png"}}
    if do_short:
        n = L["short_lines"]
        gg.join_voice(vdir, n, f"{out}/voice_short.wav")
        simgs = gg.render_cards(lines[:n], durs[:n], "port", BRAND[lang], f"{B}/cards/{slug}/{lang}", "S")
        end = f"{B}/cards/{slug}/{lang}/end.png"
        gg.render_html(gg.endcard_html(lang, "port", "tomorrow"), 1080, 1920, end)
        stot = gg.make_video(simgs, durs[:n], f"{out}/voice_short.wav", f"{out}/{slug}-short.mp4", extra=(end, 3, "image"))
        sy = L["short_youtube"]
        meta["short"] = {"file": f"{slug}-short.mp4", "duration": round(stot, 1), "title": sy["title"][:100],
                         "description": sy["description"] + SHORT_FOOT[lang], "tags": sy["tags"],
                         "instagram_caption": L["instagram_caption"]}
    for f in ("voice_long.wav", "voice_short.wav"):
        try: os.remove(f"{out}/{f}")
        except OSError: pass
    json.dump(meta, open(f"{out}/meta.json", "w"), ensure_ascii=False, indent=1)
    print(slug, lang, meta["long"]["duration"], meta.get("short", {}).get("duration"))

def glob_short(slug):
    G = json.load(open(f"{S}/stories/global.json"))[slug]
    lines = G["lines"]
    out = f"{B}/out/global/{slug}"; os.makedirs(out, exist_ok=True)
    vdir = f"{B}/voice/global/{slug}"
    durs = gg.en_voice(lines, vdir)
    gg.join_voice(vdir, len(lines), f"{out}/voice.wav")
    imgs = gg.render_cards(lines, durs, "port", BRAND["en"], f"{B}/cards/global/{slug}", "S")
    end = f"{B}/cards/global/{slug}/end.png"
    gg.render_html(gg.endcard_html("en", "port", "follow"), 1080, 1920, end)
    tot = gg.make_video(imgs, durs, f"{out}/voice.wav", f"{out}/{slug}-short.mp4", extra=(end, 2.5, "image"))
    os.remove(f"{out}/voice.wav")
    yt = G["youtube"]
    meta = {"short": {"file": f"{slug}-short.mp4", "duration": round(tot, 1), "title": yt["title"][:100],
            "description": yt["description"] + "\n\n📸 Instagram: @gossip_gaadi_english\n🔔 Subscribe: https://youtube.com/@GossipGaadiEnglish\n\n#Shorts #MovieFacts #CinemaFacts #GossipGaadi",
            "tags": yt["tags"], "instagram_caption": G["instagram_caption"]}}
    json.dump(meta, open(f"{out}/meta.json", "w"), ensure_ascii=False, indent=1)
    print("global", slug, tot)

if __name__ == "__main__":
    if sys.argv[1] == "story":
        story(sys.argv[2], sys.argv[3], "--no-short" not in sys.argv)
    else:
        for s in sys.argv[2:]:
            glob_short(s)
