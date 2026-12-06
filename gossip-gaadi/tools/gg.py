"""Gossip Gaadi video builder: cards + voice + music -> long (16:9) and short (9:16) videos, thumbnails."""
import json, os, subprocess, base64, sys, math, html
import numpy as np, soundfile as sf

B = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(B)
ASSETS = os.path.join(B, "assets")
MUSIC = os.path.join(ASSETS, "music.mp3")
MASCOT = "data:image/png;base64," + base64.b64encode(open(os.path.join(ASSETS, "mascot_sq.png"), "rb").read()).decode()
GAP = 0.35
SR = 24000

def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(cmd + "\n" + r.stderr[-2000:])
    return r.stdout

# ---------------- voice ----------------
_k = None
def en_voice(lines, outdir):
    """Kokoro: Indian male B softened with British (0.6 hm_psi + 0.4 bm_fable)."""
    global _k
    from kokoro_onnx import Kokoro
    if _k is None:
        _k = Kokoro(os.path.join(S, "models/kokoro.onnx"), os.path.join(S, "models/voices.bin"))
    st = 0.6 * _k.get_voice_style("hm_psi") + 0.4 * _k.get_voice_style("bm_fable")
    os.makedirs(outdir, exist_ok=True)
    durs = []
    for i, l in enumerate(lines):
        a, sr = _k.create(l["say"], voice=st, speed=1.0, lang="en-gb")
        a = resample(a.astype(np.float32), sr)
        sf.write(f"{outdir}/l{i:02d}.wav", a, SR)
        durs.append(len(a) / SR)
    return durs

def resample(a, sr):
    if sr == SR:
        return a
    x = np.linspace(0, len(a), int(len(a) * SR / sr), endpoint=False)
    return np.interp(x, np.arange(len(a)), a).astype(np.float32)

def te_voice_from_job(job_json, outdir):
    """Telugu lines from a vidIQ voiceover job result (scriptLines) -> per-line wavs."""
    r = json.load(open(job_json))
    r = r.get("result", r)
    os.makedirs(outdir, exist_ok=True)
    durs = []
    if "joined" in r:
        full = f"{outdir}/joined.mp3"
        if not os.path.exists(full):
            sh(f'curl -sS --max-time 180 -o "{full}" "{r['joined']}"')
        sh(f'ffmpeg -v error -y -i "{full}" -ac 1 -ar {SR} "{outdir}/joined.wav"')
        a, _ = sf.read(f"{outdir}/joined.wav", dtype="float32")
        st = r["starts"] + [len(a) / SR]
        for i in range(len(r["starts"])):
            seg = a[int(st[i] * SR):int(st[i + 1] * SR)]
            sf.write(f"{outdir}/l{i:02d}.wav", seg, SR); durs.append(len(seg) / SR)
        return durs
    for ln in sorted(r["lines"], key=lambda x: x["index"]):
        i = ln["index"]
        mp3 = f"{outdir}/l{i:02d}.mp3"
        if not os.path.exists(mp3):
            sh(f'curl -sS --max-time 120 -o "{mp3}" "{ln["audioUrl"]}"')
        sh(f'ffmpeg -v error -y -i "{mp3}" -ac 1 -ar {SR} "{outdir}/l{i:02d}.wav"')
        a, _ = sf.read(f"{outdir}/l{i:02d}.wav", dtype="float32")
        # trim trailing silence a little for tighter pacing
        durs.append(len(a) / SR)
    return durs

def join_voice(outdir, n, out_wav, start=0):
    parts = []
    gap = np.zeros(int(SR * GAP), np.float32)
    for i in range(start, start + n):
        a, _ = sf.read(f"{outdir}/l{i:02d}.wav", dtype="float32")
        parts += [a, gap]
    sf.write(out_wav, np.concatenate(parts), SR)

# ---------------- cards ----------------
THEMES = [("#f5efe3", "#1b1a17", "#c63d1f"), ("#1b1a17", "#f5efe3", "#f2b90f"), ("#c63d1f", "#f5efe3", "#f2b90f"),
          ("#1b1a17", "#f5efe3", "#f2b90f"), ("#f5efe3", "#1b1a17", "#c63d1f")]
FONT = "Poppins,'Noto Sans Telugu',sans-serif"

def esc(s):
    return html.escape(s or "")

def card_html(card, say, progress, theme, orient, brand):
    bg, fg, ac = theme
    bigc = ac if bg != "#f5efe3" else fg
    pillbg = ac if bg != "#c63d1f" else "#f5efe3"
    big = esc(card["big"])
    L = len(card["big"])
    if orient == "land":
        W, H = 1920, 1080
        bs = 230 if L <= 5 else 170 if L <= 9 else 130 if L <= 13 else 110
        layout = f"""
<div style="position:absolute;top:40px;left:70px;right:70px;display:flex;align-items:center;justify-content:space-between">
 <div style="display:flex;align-items:center;gap:18px;font-size:40px;font-weight:700"><img src="{MASCOT}" style="width:64px;height:64px;border-radius:14px">{brand}</div>
 <div style="font-size:30px;opacity:.65">Untold story</div></div>
<div style="position:absolute;top:128px;left:70px;right:70px;height:7px;background:rgba(128,128,128,.3)"><div style="height:7px;width:{progress}%;background:{ac}"></div></div>
<div style="position:absolute;top:200px;left:100px;right:100px;height:560px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
 <div style="font-size:50px;opacity:.72">{esc(card['small'])}</div>
 <div style="font-size:{bs}px;font-weight:800;line-height:1.2;color:{bigc};margin:6px 0 10px">{big}</div>
 <div style="font-size:60px;font-weight:600">{esc(card['sub'])}</div>
 {f'<div style="margin-top:30px;padding:12px 38px;border-radius:50px;background:{pillbg};color:#1b1a17;font-size:38px;font-weight:700">{esc(card["pill"])}</div>' if card.get('pill') else ''}
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:250px;background:rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;padding:0 140px">
 <div style="font-size:44px;line-height:1.55;text-align:center;color:#fff;font-weight:500">{esc(say)}</div></div>"""
    else:
        W, H = 1080, 1920
        bs = 220 if L <= 5 else 150 if L <= 9 else 115 if L <= 12 else 100
        layout = f"""
<div style="position:absolute;top:100px;left:60px;right:60px;display:flex;align-items:center;justify-content:space-between;background:rgba(245,239,227,.95);color:#1b1a17;border-radius:50px;padding:12px 30px">
 <div style="display:flex;align-items:center;gap:14px;font-size:36px;font-weight:700"><img src="{MASCOT}" style="width:52px;height:52px;border-radius:12px">{brand}</div>
 <div style="font-size:26px;opacity:.6">Untold story</div></div>
<div style="position:absolute;top:205px;left:60px;right:60px;height:6px;background:rgba(128,128,128,.3)"><div style="height:6px;width:{progress}%;background:{ac}"></div></div>
<div style="position:absolute;top:420px;left:60px;right:60px;height:760px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
 <div style="font-size:48px;opacity:.72">{esc(card['small'])}</div>
 <div style="font-size:{bs}px;font-weight:800;line-height:1.25;color:{bigc};margin:10px 0">{big}</div>
 <div style="font-size:58px;font-weight:600;line-height:1.4">{esc(card['sub'])}</div>
 {f'<div style="margin-top:34px;padding:14px 34px;border-radius:44px;background:{pillbg};color:#1b1a17;font-size:36px;font-weight:700">{esc(card["pill"])}</div>' if card.get('pill') else ''}
</div>
<div style="position:absolute;top:1300px;left:70px;right:70px;text-align:center;font-size:44px;line-height:1.6;font-weight:500">{esc(say)}</div>"""
    return f"""<html><head><meta charset="utf-8"></head><body style="margin:0;width:{W}px;height:{H}px;background:{bg};color:{fg};font-family:{FONT};position:relative;overflow:hidden">{layout}</body></html>"""

def endcard_html(lang, orient, kind):
    """kind: 'tomorrow' (short -> long next morning) or 'follow' (global short)."""
    if lang == "te":
        t1, t2, t3 = "పూర్తి కథ", "రేపు ఉదయం", "మా YouTube ఛానల్‌లో 🎥"
        f = "@gossip_gaadi ని ఫాలో అవ్వండి"
    else:
        t1, t2, t3 = "Full story", "tomorrow morning", "on our YouTube channel 🎥"
        f = "Follow @gossip_gaadi_english"
    if kind == "follow":
        t1, t2, t3 = ("One untold story", "every day", "Facts only, no rumours")
    W, H = (1080, 1920) if orient == "port" else (1920, 1080)
    return f"""<html><head><meta charset="utf-8"></head><body style="margin:0;width:{W}px;height:{H}px;background:#c63d1f;color:#f5efe3;font-family:{FONT};display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
<img src="{MASCOT}" style="width:300px;height:300px;border-radius:40px">
<div style="font-size:70px;font-weight:700;margin-top:50px">{t1}</div>
<div style="font-size:120px;font-weight:800;color:#f2b90f;line-height:1.2">{t2}</div>
<div style="font-size:56px;font-weight:600">{t3}</div>
<div style="margin-top:60px;background:#f5efe3;color:#1b1a17;font-size:44px;font-weight:700;padding:18px 44px;border-radius:60px">{f}</div>
</body></html>"""

_pw = None
def page(W, H):
    global _pw
    from playwright.sync_api import sync_playwright
    if _pw is None:
        p = sync_playwright().start()
        _pw = (p, p.chromium.launch())
    return _pw[1].new_page(viewport={"width": W, "height": H})

def render_cards(lines, durs, orient, brand, outdir, prefix):
    os.makedirs(outdir, exist_ok=True)
    W, H = (1920, 1080) if orient == "land" else (1080, 1920)
    pg = page(W, H)
    total = sum(durs) + GAP * len(durs)
    t = 0; files = []
    for i, (l, d) in enumerate(zip(lines, durs)):
        t += d + GAP
        pg.set_content(card_html(l["card"], l["say"], round(100 * t / total), THEMES[i % len(THEMES)], orient, brand))
        pg.wait_for_timeout(120)
        f = f"{outdir}/{prefix}{i:02d}.png"; pg.screenshot(path=f); files.append(f)
    pg.close()
    return files

def render_html(htm, W, H, out):
    pg = page(W, H); pg.set_content(htm); pg.wait_for_timeout(200); pg.screenshot(path=out); pg.close()

# ---------------- assembly ----------------
def music_bed(total, out, quiet_until=None, quiet=0.10, loud=0.38):
    """Loop music to `total` s; quiet under narration, louder after `quiet_until` (outro/end card)."""
    q = total if quiet_until is None else quiet_until
    vol = f"if(lt(t,{q:.2f}),{quiet},{loud})"
    sh(f'ffmpeg -v error -y -stream_loop -1 -i "{MUSIC}" -t {total:.2f} -af "volume=\'{vol}\':eval=frame,afade=t=out:st={max(total-2.5,0):.2f}:d=2.5" -ar {SR} -ac 1 "{out}"')

def make_video(images, durs, voice_wav, out, extra=None):
    """images[i] shown for durs[i]+GAP; extra=(image_or_video, seconds, kind) appended silent (music only)."""
    d = os.path.dirname(out); base = os.path.splitext(out)[0]
    lst = base + "_list.txt"
    with open(lst, "w") as f:
        for im, du in zip(images, durs):
            f.write(f"file '{im}'\nduration {du + GAP:.3f}\n")
        f.write(f"file '{images[-1]}'\n")
    narr = sum(durs) + GAP * len(durs)
    body = base + "_body.mp4"
    W, H = sh(f'ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x "{images[0]}"').strip().split("x")
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i "{lst}" -vf "fps=30,scale={W}:{H},format=yuv420p" -c:v libx264 -preset veryfast -tune stillimage -crf 22 -t {narr:.3f} "{body}"')
    total = narr
    parts = [body]
    if extra:
        src, secs, kind = extra
        tail = base + "_tail.mp4"
        if kind == "image":
            sh(f'ffmpeg -v error -y -loop 1 -i "{src}" -t {secs} -vf "fps=30,scale={W}:{H},format=yuv420p" -c:v libx264 -preset veryfast -tune stillimage -crf 22 "{tail}"')
        else:
            sh(f'ffmpeg -v error -y -i "{src}" -t {secs} -vf "fps=30,scale={W}:{H},format=yuv420p" -an -c:v libx264 -preset veryfast -crf 22 "{tail}"')
        parts.append(tail); total += secs
    vlist = base + "_vlist.txt"
    open(vlist, "w").write("".join(f"file '{p}'\n" for p in parts))
    video = base + "_v.mp4"
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i "{vlist}" -c copy "{video}"')
    bed = base + "_bed.wav"
    music_bed(total, bed, quiet_until=narr)
    sh(f'ffmpeg -v error -y -i "{video}" -i "{voice_wav}" -i "{bed}" -filter_complex "[1:a]apad=whole_dur={total:.2f}[v];[v][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -movflags +faststart -t {total:.3f} "{out}"')
    for p in [lst, body, vlist, video, bed] + parts[1:]:
        try: os.remove(p)
        except OSError: pass
    return total

def chapters(lines, durs, lang):
    t = 0; out = []
    for l, d in zip(lines, durs):
        if l.get("chapter"):
            m, s = divmod(int(t), 60); out.append(f"{m}:{s:02d} {l['chapter']}")
        t += d + GAP
    m, s = divmod(int(t), 60)
    out.append(f"{m}:{s:02d} " + ("సబ్‌స్క్రైబ్" if lang == "te" else "Subscribe"))
    return out

# ---------------- thumbnail ----------------
def thumb(th, lang, out):
    tag = "" if lang == "te" else " English"
    htm = f"""<html><head><meta charset="utf-8"></head><body style="margin:0;width:1280px;height:720px;background:#1b1a17;font-family:{FONT};position:relative;overflow:hidden">
<div style="position:absolute;left:0;top:0;width:430px;height:720px;background:#c63d1f"></div>
<div style="position:absolute;left:30px;top:120px;width:370px;color:#f5efe3;text-align:center">
 <div style="font-size:54px;font-weight:700;opacity:.92">{esc(th['a'])}</div>
 <div style="font-size:{150 if len(th['b'])<=2 else 120}px;font-weight:800;line-height:1.1;margin-top:10px;color:#f2b90f">{esc(th['b'])}</div>
 <div style="font-size:40px;font-weight:600;opacity:.88;margin-top:18px">{esc(th['c'])}</div></div>
<div style="position:absolute;left:480px;right:50px;top:100px;color:#f5efe3">
 <div style="font-size:{104 if max(len(th['q1']),len(th['q2']))<=12 else 88}px;font-weight:800;line-height:1.25">{esc(th['q1'])}<br><span style="color:#f2b90f">{esc(th['q2'])}</span></div>
 <div style="margin-top:44px;display:inline-block;background:#f2b90f;color:#1b1a17;font-size:38px;font-weight:700;padding:16px 34px;border-radius:50px">{esc(th['p'])}</div></div>
<div style="position:absolute;right:46px;bottom:36px;display:flex;align-items:center;gap:14px;color:#f5efe3;font-size:34px;font-weight:700"><img src="{MASCOT}" style="width:56px;height:56px;border-radius:12px">Gossip Gaadi{tag}</div>
</body></html>"""
    render_html(htm, 1280, 720, out)
