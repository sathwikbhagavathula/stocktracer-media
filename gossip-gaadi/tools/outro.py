"""Animated 20 s subscribe outro (16:9) for each language, recorded from a CSS animation."""
import os, sys, shutil, subprocess, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import MASCOT, FONT, B
from playwright.sync_api import sync_playwright

TXT = {
 "te": dict(sub="సబ్‌స్క్రైబ్ చేయండి", bell="బెల్ ఐకాన్ నొక్కండి", line="రోజూ ఉదయం ఒక కొత్త నిజమైన కథ", nxt="తర్వాతి కథ చూడండి", brand="Gossip Gaadi", tag="Gossip కాదు, నిజాలు మాత్రమే"),
 "en": dict(sub="SUBSCRIBE", bell="Turn on the bell", line="A new untold story every morning", nxt="Watch next", brand="Gossip Gaadi English", tag="Facts only, no rumours"),
}

def html(t):
    return f"""<html><head><meta charset="utf-8"><style>
body{{margin:0;width:1920px;height:1080px;background:#1b1a17;color:#f5efe3;font-family:{FONT};overflow:hidden;position:relative}}
@keyframes pop{{0%{{transform:scale(0) rotate(-20deg)}}70%{{transform:scale(1.15)}}100%{{transform:scale(1)}}}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-18px)}}}}
@keyframes up{{from{{opacity:0;transform:translateY(40px)}}to{{opacity:1;transform:none}}}}
@keyframes press{{0%,100%{{transform:scale(1)}}50%{{transform:scale(.9)}}}}
@keyframes turn{{to{{background:#555;}}}}
@keyframes ring{{0%,100%{{transform:rotate(0)}}20%{{transform:rotate(18deg)}}40%{{transform:rotate(-16deg)}}60%{{transform:rotate(10deg)}}80%{{transform:rotate(-6deg)}}}}
@keyframes cursor{{0%{{transform:translate(260px,220px);opacity:0}}15%{{opacity:1}}45%{{transform:translate(0,0)}}100%{{transform:translate(0,0)}}}}
@keyframes slide{{from{{transform:translateX(-100%)}}to{{transform:translateX(0)}}}}
.m{{width:300px;height:300px;border-radius:44px;animation:pop .8s ease-out both,bob 2.4s ease-in-out 1s infinite}}
.btn{{display:inline-block;background:#c63d1f;color:#fff;font-size:64px;font-weight:800;padding:26px 70px;border-radius:18px;animation:up .6s .8s both,press .3s 3.1s,turn .1s 3.25s forwards}}
.bell{{display:inline-block;font-size:80px;animation:up .6s 1.2s both,ring 1s 3.8s 2}}
</style></head><body>
<div style="position:absolute;left:0;right:0;top:0;height:10px;background:#f2b90f;animation:slide 1s both"></div>
<div style="position:absolute;left:110px;top:150px;width:860px;text-align:center">
 <img class="m" src="{MASCOT}">
 <div style="font-size:58px;font-weight:800;margin:34px 0 10px;animation:up .6s .5s both">{t['brand']}</div>
 <div style="font-size:40px;opacity:.85;margin-bottom:40px;animation:up .6s .7s both">{t['line']}</div>
 <div style="display:flex;align-items:center;justify-content:center;gap:40px;position:relative">
  <div class="btn">{t['sub']}</div><div class="bell">🔔</div>
  <div style="position:absolute;left:470px;top:70px;font-size:70px;animation:cursor 3.2s .2s both">👆</div>
 </div>
 <div style="font-size:36px;opacity:.8;margin-top:30px;animation:up .6s 1.5s both">{t['bell']}</div>
 <div style="display:inline-block;margin-top:40px;background:#f2b90f;color:#1b1a17;font-size:34px;font-weight:700;padding:12px 34px;border-radius:40px;animation:up .6s 1.8s both">{t['tag']}</div>
</div>
<div style="position:absolute;right:110px;top:190px;width:700px;animation:up .8s 1s both">
 <div style="font-size:44px;font-weight:700;margin-bottom:26px;color:#f2b90f">{t['nxt']} →</div>
 <div style="height:300px;border:4px dashed rgba(245,239,227,.35);border-radius:24px;margin-bottom:34px"></div>
 <div style="height:300px;border:4px dashed rgba(245,239,227,.35);border-radius:24px"></div>
</div>
</body></html>"""

def build(lang, out, secs=20):
    tmp = os.path.join(B, "tmp_outro_" + lang)
    shutil.rmtree(tmp, ignore_errors=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1920, "height": 1080}, record_video_dir=tmp, record_video_size={"width": 1920, "height": 1080})
        pg = ctx.new_page()
        pg.set_content(html(TXT[lang]))
        pg.wait_for_timeout(int((secs + 1.5) * 1000))
        ctx.close(); b.close()
    webm = glob.glob(tmp + "/*.webm")[0]
    subprocess.run(f'ffmpeg -v error -y -ss 0.6 -i "{webm}" -t {secs} -vf "fps=30,format=yuv420p" -an -c:v libx264 -preset veryfast -crf 20 "{out}"', shell=True, check=True)
    shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    for lang in ("te", "en"):
        build(lang, os.path.join(B, "assets", f"outro_{lang}.mp4"))
        print("outro", lang)
