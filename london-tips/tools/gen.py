#!/usr/bin/env python3
"""Generate the HyperFrames composition for the London taxi-tips short.

Inputs  : tools/edl.json (shot list), tools/cap_words.json (caption words, film time)
Outputs : index.html, compositions/titles.html, compositions/captions.html
Re-run after editing timings:  python3 tools/gen.py
"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DUR = 60.5
W, H = 1080, 1920

edl = json.load(open(os.path.join(HERE, "edl.json")))
words = json.load(open(os.path.join(HERE, "cap_words.json")))

# ---------------------------------------------------------------- SFX cues
# (time, file, volume)
SFX_DUR = {"sparkle": 1.8, "whoosh": 0.57, "whoosh-cinematic": 5.54, "chime": 2.54, "error": 1.62, "impact-bass-1": 2.12, "notification": 2.46, "click-soft": 0.37, "pop": 0.72, "click": 0.37, "impact-bass-2": 2.59, "whoosh-short": 0.57, "riser": 10.03, "ping": 1.32}
SFX = [
    (0.00, "impact-bass-1", 0.55), (0.02, "whoosh", 0.35),
    (1.65, "whoosh-short", 0.28), (2.58, "whoosh-short", 0.28),
    (4.30, "pop", 0.35), (5.52, "whoosh", 0.30),
    (7.86, "impact-bass-1", 0.45),
    (9.16, "pop", 0.32), (10.00, "pop", 0.32), (10.58, "pop", 0.34),
    (11.36, "error", 0.22), (12.84, "ping", 0.30),
    (14.04, "whoosh-short", 0.30),
    (17.32, "whoosh", 0.28), (17.60, "sparkle", 0.22),
    (21.10, "impact-bass-2", 0.40),
    (23.28, "whoosh", 0.28),
    (27.00, "pop", 0.30), (27.56, "pop", 0.30), (28.90, "pop", 0.30),
    (29.82, "whoosh-short", 0.30), (31.10, "impact-bass-1", 0.40),
    (32.54, "click", 0.35), (33.82, "click", 0.35),
    (34.60, "whoosh", 0.28), (34.70, "chime", 0.25),
    (36.70, "whoosh-short", 0.30), (38.46, "ping", 0.28),
    (41.56, "notification", 0.25),
    (45.76, "click", 0.40), (46.32, "click", 0.40),
    (46.84, "error", 0.22),
    (48.82, "whoosh", 0.28),
    (50.95, "whoosh-short", 0.30), (51.66, "pop", 0.30),
    (52.60, "pop", 0.30), (53.40, "pop", 0.30),
    (54.70, "sparkle", 0.25),
    (58.26, "chime", 0.28),
]

# Ken Burns direction per shot: (scale_from, scale_to, x_from, x_to) in px
def kb(i):
    pats = [(1.0, 1.09, 0, 0), (1.09, 1.0, 0, 0), (1.06, 1.06, -30, 30), (1.06, 1.06, 30, -30)]
    return pats[i % len(pats)]

# Punch-in shots (scale pop on the cut) for energy on key beats
PUNCH = {"s01", "s05", "s06", "s09", "s14", "s20", "s23", "s27", "s30", "s33"}


def video_tags():
    out, js = [], []
    for i, e in enumerate(edl):
        d = round(e["t1"] - e["t0"], 3)
        vid = f"v-{e['id']}"
        out.append(
            f'      <video id="{vid}" class="clip broll" src="assets/video/{e["id"]}.mp4" '
            f'data-start="{e["t0"]}" data-duration="{d}" data-track-index="0" '
            f'muted playsinline></video>'
        )
        s0, s1, x0, x1 = kb(i)
        if e["id"] in PUNCH:
            js.append(f'tl.fromTo("#{vid}", {{scale: {s0+0.14:.2f}, x: {x0}}}, {{scale: {s0:.2f}, duration: 0.28, ease: "power3.out"}}, {e["t0"]});')
            js.append(f'tl.to("#{vid}", {{scale: {s1:.2f}, x: {x1}, duration: {max(0.1, d-0.28):.2f}, ease: "none"}}, {e["t0"]+0.28:.2f});')
        else:
            js.append(f'tl.fromTo("#{vid}", {{scale: {s0:.2f}, x: {x0}}}, {{scale: {s1:.2f}, x: {x1}, duration: {d}, ease: "none"}}, {e["t0"]});')
    return "\n".join(out), "\n      ".join(js)


def sfx_tags():
    out = []
    for k, (t, f, v) in enumerate(SFX):
        out.append(
            f'      <audio id="sfx-{k:02d}" class="clip" src="assets/sfx/{f}.mp3" data-start="{t}" data-duration="{round(min(SFX_DUR[f], 2.5, DUR - t), 2)}" '
            f'data-track-index="{7 + k % 3}" data-volume="{v}"></audio>'
        )
    return "\n".join(out)


def index_html():
    vids, kbjs = video_tags()
    return f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      .broll {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      /* soft cinematic letterbox gradient to seat text (not a grade) */
      #shade {{ position: absolute; inset: 0; z-index: 5; pointer-events: none;
        background: linear-gradient(180deg, rgba(0,0,0,0.38) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 48%, rgba(0,0,0,0.55) 78%, rgba(0,0,0,0.7) 100%); }}
      #titles, #captions {{ position: absolute; inset: 0; }}
      #titles {{ z-index: 10; }}
      #captions {{ z-index: 20; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <!-- B-roll (pre-cut 9:16 shots, see tools/edl.json) -->
{vids}
      <div id="shade" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1"></div>

      <!-- Title / motion-graphics overlays -->
      <div id="titles" data-composition-id="titles" data-composition-src="compositions/titles.html"
        data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="graphics"
        data-width="{W}" data-height="{H}"></div>

      <!-- Burned-in karaoke captions -->
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
        data-start="0" data-duration="{DUR}" data-track-index="3" data-track-kind="captions"
        data-width="{W}" data-height="{H}"></div>

      <!-- Audio: podcast-processed voiceover, ducked music bed, SFX -->
      <audio id="voice" class="clip" src="assets/audio/voice.wav" data-start="0" data-track-index="5" data-volume="1"></audio>
      <audio id="music" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="{DUR}" data-track-index="6" data-volume="0.55"></audio>
{sfx_tags()}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {kbjs}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


# ---------------------------------------------------------------- titles
# Each title: id, start, end, html, and animation js (relative builder)
TITLES = []

def T(id_, t0, t1, inner, cls="", style=""):
    TITLES.append((id_, t0, t1, inner, cls, style))


def float_js(sel, t0, t1, amp=12, period=1.6):
    """Deterministic floating bob: finite yoyo repeats inside the clip window."""
    span = max(0.0, (t1 - 0.3) - (t0 + 0.75))
    reps = max(0, int(span / (period / 2)) - 1)
    if reps <= 0:
        return ""
    return (f'tl.to("{sel}", {{y: -{amp}, duration: {period/2}, ease: "sine.inOut", '
            f'yoyo: true, repeat: {reps}}}, {t0 + 0.75});')


JS = []

def enter(sel, t, kind="rise", dur=0.5):
    if kind == "rise":
        JS.append(f'tl.fromTo("{sel}", {{opacity: 0, y: 60, scale: 0.92, filter: "blur(10px)"}}, {{opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: {dur}, ease: "expo.out"}}, {t});')
    elif kind == "slam":
        JS.append(f'tl.fromTo("{sel}", {{opacity: 0, scale: 1.8}}, {{opacity: 1, scale: 1, duration: 0.32, ease: "back.out(2.2)"}}, {t});')
    elif kind == "pop":
        JS.append(f'tl.fromTo("{sel}", {{opacity: 0, scale: 0.4}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.6)"}}, {t});')
    elif kind == "left":
        JS.append(f'tl.fromTo("{sel}", {{opacity: 0, x: -120}}, {{opacity: 1, x: 0, duration: 0.45, ease: "expo.out"}}, {t});')
    elif kind == "right":
        JS.append(f'tl.fromTo("{sel}", {{opacity: 0, x: 140, rotation: 8}}, {{opacity: 1, x: 0, rotation: -6, duration: 0.55, ease: "expo.out"}}, {t});')


def leave(sel, t1):
    JS.append(f'tl.to("{sel}", {{opacity: 0, y: -30, filter: "blur(8px)", duration: 0.22, ease: "power2.in"}}, {t1 - 0.24});')


# --- HOOK (frame 0 already has text)
T("t-hook", 0.0, 2.55, """
  <div class="pill red">TIPS LONDON</div>
  <div class="hook-l1">JANGAN NAIK</div>
  <div class="hook-l2">TEKSI NI!<span class="xmark"></span></div>
""", "stack center", "top: 300px;")
JS.append('tl.fromTo("#t-hook .hook-l1", {scale: 1.25}, {scale: 1, duration: 0.35, ease: "expo.out"}, 0);')
JS.append('tl.fromTo("#t-hook .hook-l2", {scale: 1.35, opacity: 0.0}, {scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2)"}, 0.12);')
JS.append('tl.fromTo("#t-hook .xmark", {scale: 0, rotation: -30}, {scale: 1, rotation: 0, duration: 0.3, ease: "back.out(3)"}, 0.55);')
JS.append(float_js("#t-hook", 0.0, 2.55, 10))
leave("#t-hook", 2.55)

T("t-tip1", 4.25, 5.5, '<div class="pill gold big">1 TIP PENTING</div>', "stack center", "top: 420px;")
enter("#t-tip1", 4.25, "pop"); leave("#t-tip1", 5.5)

T("t-cab", 7.80, 11.25, """
  <div class="kicker">INI DIA</div>
  <div class="title-xl">BLACK CAB</div>
  <div class="sub">Teksi ikonik London</div>
  <div class="chips"><span class="chip" id="c-k1">KLASIK</span><span class="chip" id="c-k2">KEMAS</span><span class="chip" id="c-k3">EKSKLUSIF</span></div>
""", "stack center glass", "top: 360px;")
enter("#t-cab", 7.80, "slam")
enter("#c-k1", 9.16, "pop"); enter("#c-k2", 10.00, "pop"); enter("#c-k3", 10.58, "pop")
JS.append(float_js("#t-cab", 7.8, 11.25, 12))
leave("#t-cab", 11.25)

T("t-warn", 11.32, 13.95, """
  <div class="warn-badge">AWAS!</div>
  <div class="title-l">TAMBANG<br/>SANGAT MAHAL</div>
  <div class="pounds"><span id="p1">£</span><span id="p2">£</span><span id="p3">£</span></div>
""", "stack center", "top: 380px;")
enter("#t-warn .warn-badge", 11.32, "slam")
enter("#t-warn .title-l", 11.5, "rise")
enter("#p1", 12.46, "pop"); enter("#p2", 12.70, "pop"); enter("#p3", 12.94, "pop")
JS.append('tl.fromTo("#t-warn .warn-badge", {rotation: -4}, {rotation: 4, duration: 0.12, yoyo: true, repeat: 5, ease: "sine.inOut"}, 11.65);')
leave("#t-warn", 13.95)

T("t-why", 14.04, 15.6, '<div class="title-l">KENAPA<br/><span class="gold-t">MAHAL?</span></div>', "stack center", "top: 420px;")
enter("#t-why", 14.04, "slam"); leave("#t-why", 15.6)

T("t-streets", 17.40, 20.40, """
  <svg class="map" viewBox="0 0 600 360" width="600" height="360">
    <g stroke="#FFC83D" stroke-width="5" fill="none" stroke-linecap="round">
      <path id="m1" d="M20 300 L180 220 L260 260 L420 120 L580 80" pathLength="1" />
      <path id="m2" d="M40 60 L160 140 L300 120 L360 220 L560 300" pathLength="1" />
      <path id="m3" d="M120 340 L200 40" pathLength="1" />
      <path id="m4" d="M460 20 L380 340" pathLength="1" />
    </g>
    <circle id="mpin" cx="300" cy="180" r="14" fill="#E63946" stroke="#fff" stroke-width="4"/>
  </svg>
  <div class="title-l">HAFAL <span class="gold-t" id="cnt">±25,000</span><br/>JALAN</div>
  <div class="sub">dalam radius 6 batu dari Charing Cross</div>
""", "stack center glass", "top: 330px;")
enter("#t-streets", 17.40, "rise")
for k, p in enumerate(["m1", "m2", "m3", "m4"]):
    JS.append(f'tl.fromTo("#{p}", {{strokeDasharray: 1, strokeDashoffset: 1}}, {{strokeDashoffset: 0, duration: 0.9, ease: "power2.inOut"}}, {17.5 + k*0.25});')
JS.append('tl.fromTo("#mpin", {scale: 0, transformOrigin: "50% 50%"}, {scale: 1, duration: 0.35, ease: "back.out(3)"}, 18.6);')
JS.append(float_js("#t-streets", 17.4, 20.4, 10))
leave("#t-streets", 20.40)

T("t-know", 21.10, 23.20, """
  <div class="kicker">UJIAN WAJIB PEMANDU</div>
  <div class="title-xl serif">The Knowledge</div>
  <div class="rule"></div>
""", "stack center", "top: 430px;")
enter("#t-know", 21.10, "rise", 0.7)
JS.append('tl.fromTo("#t-know .rule", {scaleX: 0}, {scaleX: 1, duration: 0.6, ease: "expo.out"}, 21.4);')
JS.append(float_js("#t-know", 21.1, 23.2, 14))
leave("#t-know", 23.20)

for k, (lid, t0, t1, txt) in enumerate([("t-loc1", 27.0, 27.55, "BIG BEN"), ("t-loc2", 27.56, 28.68, "TOWER BRIDGE"), ("t-loc3", 28.90, 29.80, "OXFORD STREET")]):
    T(lid, t0, t1, f'<div class="loc"><span class="pin"></span>{txt}</div>', "stack center", "top: 470px;")
    enter(f"#{lid}", t0, "pop")

T("t-tube", 30.30, 34.50, """
  <div class="kicker">PILIHAN BIJAK</div>
  <div class="title-l">LONDON<br/><span class="gold-t">UNDERGROUND</span></div>
  <div class="checks"><div class="check" id="ck1"><span class="tick"></span>Praktikal</div><div class="check" id="ck2"><span class="tick"></span>Lebih jimat</div></div>
""", "stack center glass", "top: 340px;")
enter("#t-tube", 30.30, "slam")
enter("#ck1", 32.54, "left"); enter("#ck2", 33.82, "left")
JS.append(float_js("#t-tube", 30.3, 34.5, 12))
leave("#t-tube", 34.50)

T("t-tip2", 34.60, 36.60, '<div class="pill gold big">TIP #2</div><div class="title-m">Cara bayar naik Tube</div>', "stack center", "top: 420px;")
enter("#t-tip2", 34.60, "pop"); leave("#t-tip2", 36.60)

T("t-card", 36.70, 39.72, """
  <div class="card" id="card">
    <div class="card-chip"></div>
    <div class="card-wave"><span></span><span></span><span></span></div>
    <div class="card-num">•••• •••• •••• 2026</div>
    <div class="card-lbl">KAD KREDIT / DEBIT</div>
  </div>
  <div class="pill gold" id="cl-pill">CONTACTLESS</div>
""", "stack center", "top: 380px;")
enter("#card", 36.70, "right")
JS.append('tl.fromTo("#card .card-wave span", {opacity: 0.15, scale: 0.6}, {opacity: 1, scale: 1, duration: 0.25, stagger: 0.12, ease: "power2.out"}, 38.46);')
enter("#cl-pill", 38.46, "pop")
JS.append(float_js("#card", 36.7, 39.72, 12))
leave("#t-card", 39.72)

T("t-pay", 39.80, 42.70, """
  <div class="phone" id="phone">
    <div class="phone-notch"></div>
    <div class="phone-screen"><div class="pay-ring"></div><div class="pay-txt">Apple Pay</div><div class="pay-sub">Tap untuk bayar</div></div>
  </div>
  <div class="title-m">Tak perlu kad fizikal</div>
""", "stack center", "top: 340px;")
enter("#t-pay", 39.80, "rise")
JS.append('tl.fromTo("#t-pay .pay-ring", {scale: 0.5, opacity: 0}, {scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2)"}, 41.56);')
JS.append('tl.fromTo("#t-pay .pay-txt", {opacity: 0, y: 20}, {opacity: 1, y: 0, duration: 0.3, ease: "expo.out"}, 41.6);')
JS.append(float_js("#phone", 39.8, 42.7, 12))
leave("#t-pay", 42.70)

T("t-tap", 43.0, 46.78, """
  <div class="kicker">INGAT!</div>
  <div class="taps"><div class="tap in" id="tap-in">TAP IN</div><div class="arrow"></div><div class="tap out" id="tap-out">TAP OUT</div></div>
  <div class="sub">Guna kad / telefon yang <b>sama</b></div>
""", "stack center glass", "top: 400px;")
enter("#t-tap", 43.0, "rise")
JS.append('tl.fromTo("#tap-in", {scale: 1}, {scale: 1.18, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out"}, 45.76);')
JS.append('tl.fromTo("#tap-in", {backgroundColor: "rgba(255,255,255,0.12)"}, {backgroundColor: "#2EC27E", duration: 0.15}, 45.76);')
JS.append('tl.fromTo("#tap-out", {scale: 1}, {scale: 1.18, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out"}, 46.32);')
JS.append('tl.fromTo("#tap-out", {backgroundColor: "rgba(255,255,255,0.12)"}, {backgroundColor: "#2EC27E", duration: 0.15}, 46.32);')
leave("#t-tap", 46.78)

T("t-fare", 46.84, 48.80, """
  <div class="warn-badge">LUPA TAP OUT?</div>
  <div class="title-m">Boleh kena caj tambang maksimum</div>
""", "stack center", "top: 430px;")
enter("#t-fare .warn-badge", 46.84, "slam"); enter("#t-fare .title-m", 47.0, "rise")
leave("#t-fare", 48.80)

T("t-nocab", 50.95, 52.50, '<div class="title-l">JANGAN BAZIR<br/><span class="red-t">DI TEKSI</span></div>', "stack center", "top: 420px;")
enter("#t-nocab", 50.95, "slam"); leave("#t-nocab", 52.50)

T("t-save", 52.52, 54.65, """
  <div class="kicker">SIMPAN UNTUK</div>
  <div class="chips"><span class="chip big" id="sv1">SHOPPING</span><span class="chip big" id="sv2">MAKAN</span></div>
""", "stack center", "top: 440px;")
enter("#t-save .kicker", 52.52, "rise"); enter("#sv1", 52.60, "pop"); enter("#sv2", 53.40, "pop")
leave("#t-save", 54.65)

T("t-jimat", 54.72, 58.15, """
  <div class="kicker">INSYAALLAH</div>
  <div class="title-xl gold-t">TRAVEL<br/>LEBIH JIMAT</div>
""", "stack center", "top: 400px;")
enter("#t-jimat", 54.72, "rise", 0.7)
JS.append(float_js("#t-jimat", 54.72, 58.15, 14))
leave("#t-jimat", 58.15)

T("t-end", 58.26, DUR, """
  <div class="title-l serif">Assalamualaikum</div>
  <div class="rule"></div>
  <div class="sub">Save video ni untuk trip London anda</div>
""", "stack center glass", "top: 520px;")
enter("#t-end", 58.26, "rise", 0.7)
JS.append('tl.fromTo("#t-end .rule", {scaleX: 0}, {scaleX: 1, duration: 0.6, ease: "expo.out"}, 58.6);')
JS.append(float_js("#t-end", 58.26, DUR, 10))


TITLES_CSS = """
    #root { position: absolute; inset: 0; font-family: 'Montserrat', sans-serif; color: #fff; }
    .ttl::before { content: ""; position: absolute; left: 90px; right: 90px; top: -60px; bottom: -60px; z-index: -1; background: radial-gradient(ellipse at center, rgba(5,8,18,0.55) 0%, rgba(5,8,18,0.25) 50%, rgba(5,8,18,0) 72%); }
    .ttl { position: absolute; left: 0; width: 1080px; isolation: isolate; display: flex; flex-direction: column; align-items: center; gap: 22px; text-align: center; }
    .ttl.glass > * { }
    .glass-card { }
    .pill { display: inline-block; padding: 14px 34px; border-radius: 999px; font-weight: 800; font-size: 34px; letter-spacing: 0.12em; background: rgba(255,255,255,0.14); border: 2px solid rgba(255,255,255,0.35); box-shadow: 0 10px 40px rgba(0,0,0,0.35); }
    .pill.red { background: #E63946; border-color: #ff8a92; }
    .pill.gold { background: #FFC83D; color: #111; border-color: #ffe39b; }
    .pill.big { font-size: 54px; padding: 18px 46px; }
    .hook-l1, .hook-l2 { font-family: 'Archivo Black', sans-serif; font-size: 128px; line-height: 0.95; letter-spacing: -0.01em; text-shadow: 0 8px 30px rgba(0,0,0,0.6); }
    .hook-l2 { color: #FFC83D; position: relative; }
    .xmark { position: absolute; right: -96px; top: 6px; width: 92px; height: 92px; border-radius: 50%; background: #E63946; box-shadow: 0 6px 24px rgba(230,57,70,0.6); }
    .xmark::before, .xmark::after { content: ""; position: absolute; left: 20px; top: 41px; width: 52px; height: 10px; border-radius: 5px; background: #fff; transform: rotate(45deg); }
    .xmark::after { transform: rotate(-45deg); }
    .kicker { font-weight: 700; font-size: 34px; letter-spacing: 0.3em; color: #FFC83D; text-shadow: 0 4px 16px rgba(0,0,0,0.6); }
    .title-xl { font-family: 'Archivo Black', sans-serif; font-size: 112px; line-height: 0.98; text-shadow: 0 10px 40px rgba(0,0,0,0.55); }
    .title-l { font-family: 'Archivo Black', sans-serif; font-size: 100px; line-height: 1.02; text-shadow: 0 10px 36px rgba(0,0,0,0.55); }
    .title-m { font-weight: 800; font-size: 52px; line-height: 1.15; text-shadow: 0 6px 24px rgba(0,0,0,0.6); max-width: 860px; }
    .serif { font-family: 'Playfair Display', serif; font-weight: 700; font-style: italic; letter-spacing: 0; }
    .sub { font-weight: 600; font-size: 38px; color: rgba(255,255,255,0.92); text-shadow: 0 4px 18px rgba(0,0,0,0.7); max-width: 860px; }
    .gold-t { color: #FFC83D; }
    .red-t { color: #FF4D5A; }
    .rule { width: 360px; height: 6px; border-radius: 3px; background: linear-gradient(90deg, rgba(255,200,61,0), #FFC83D, rgba(255,200,61,0)); }
    .chips { display: flex; gap: 18px; justify-content: center; flex-wrap: wrap; }
    .chip { padding: 14px 28px; border-radius: 18px; font-weight: 800; font-size: 40px; letter-spacing: 0.06em; background: rgba(10,14,30,0.55); border: 2px solid rgba(255,200,61,0.8); box-shadow: 0 10px 30px rgba(0,0,0,0.35); }
    .chip.big { font-size: 58px; padding: 18px 40px; background: #FFC83D; color: #111; }
    .warn-badge { display: inline-block; font-family: 'Archivo Black', sans-serif; font-size: 72px; padding: 10px 40px; border-radius: 20px; background: #E63946; box-shadow: 0 12px 40px rgba(230,57,70,0.55); }
    .pounds { display: flex; gap: 14px; font-family: 'Archivo Black', sans-serif; font-size: 120px; color: #FFC83D; text-shadow: 0 8px 30px rgba(0,0,0,0.6); }
    .map { filter: drop-shadow(0 8px 20px rgba(0,0,0,0.6)); }
    .loc { display: inline-flex; align-items: center; gap: 18px; padding: 18px 38px; border-radius: 999px; font-weight: 800; font-size: 56px; letter-spacing: 0.08em; background: rgba(10,14,30,0.6); border: 2px solid rgba(255,255,255,0.4); box-shadow: 0 12px 40px rgba(0,0,0,0.4); }
    .pin { width: 30px; height: 30px; border-radius: 50% 50% 50% 0; background: #E63946; transform: rotate(-45deg); box-shadow: 0 0 0 6px rgba(230,57,70,0.3); }
    .checks { display: flex; flex-direction: column; gap: 16px; align-items: flex-start; }
    .check { display: flex; align-items: center; gap: 20px; font-weight: 800; font-size: 54px; text-shadow: 0 6px 22px rgba(0,0,0,0.6); }
    .tick { width: 56px; height: 56px; border-radius: 50%; background: #2EC27E; position: relative; box-shadow: 0 6px 20px rgba(46,194,126,0.5); }
    .tick::after { content: ""; position: absolute; left: 19px; top: 9px; width: 14px; height: 28px; border: solid #fff; border-width: 0 7px 7px 0; transform: rotate(45deg); }
    .card { position: relative; width: 640px; height: 400px; border-radius: 36px; background: linear-gradient(135deg, #1b2a4e 0%, #23408e 45%, #0f1730 100%); box-shadow: 0 30px 80px rgba(0,0,0,0.55), inset 0 0 0 2px rgba(255,255,255,0.18); overflow: hidden; }
    .card::before { content: ""; position: absolute; inset: 0; background: linear-gradient(120deg, rgba(255,255,255,0.0) 30%, rgba(255,255,255,0.18) 45%, rgba(255,255,255,0.0) 60%); }
    .card-chip { position: absolute; left: 56px; top: 120px; width: 96px; height: 74px; border-radius: 14px; background: linear-gradient(135deg, #f7d77c, #c99a2e); }
    .card-wave { position: absolute; right: 60px; top: 110px; width: 90px; height: 100px; }
    .card-wave span { position: absolute; top: 50%; left: 0; border: 7px solid #fff; border-color: transparent #fff transparent transparent; border-radius: 50%; transform: translateY(-50%); }
    .card-wave span:nth-child(1) { width: 40px; height: 40px; left: 0; }
    .card-wave span:nth-child(2) { width: 70px; height: 70px; left: -6px; }
    .card-wave span:nth-child(3) { width: 100px; height: 100px; left: -12px; }
    .card-num { position: absolute; left: 56px; bottom: 96px; font-family: 'Space Mono', monospace; font-size: 40px; letter-spacing: 0.08em; }
    .card-lbl { position: absolute; left: 56px; bottom: 40px; font-weight: 800; font-size: 28px; letter-spacing: 0.2em; color: #FFC83D; }
    .phone { position: relative; width: 330px; height: 620px; border-radius: 56px; background: #0b0d12; box-shadow: 0 30px 80px rgba(0,0,0,0.6), inset 0 0 0 6px #2a2e38; }
    .phone-notch { position: absolute; left: 50%; top: 20px; width: 110px; height: 30px; margin-left: -55px; border-radius: 15px; background: #000; }
    .phone-screen { position: absolute; inset: 14px; border-radius: 44px; background: linear-gradient(180deg, #151a26, #0b0e16); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px; }
    .pay-ring { width: 150px; height: 150px; border-radius: 50%; border: 10px solid #2EC27E; box-shadow: 0 0 40px rgba(46,194,126,0.6); position: relative; }
    .pay-ring::after { content: ""; position: absolute; left: 44px; top: 22px; width: 34px; height: 64px; border: solid #2EC27E; border-width: 0 10px 10px 0; transform: rotate(45deg); }
    .pay-txt { font-weight: 800; font-size: 46px; }
    .pay-sub { font-weight: 600; font-size: 30px; color: rgba(255,255,255,0.7); }
    .taps { display: flex; align-items: center; gap: 26px; }
    .tap { padding: 22px 34px; border-radius: 24px; font-family: 'Archivo Black', sans-serif; font-size: 58px; background: rgba(255,255,255,0.12); border: 3px solid rgba(255,255,255,0.6); box-shadow: 0 12px 34px rgba(0,0,0,0.4); }
    .arrow { width: 70px; height: 12px; background: #FFC83D; position: relative; border-radius: 6px; }
    .arrow::after { content: ""; position: absolute; right: -14px; top: -14px; border-left: 26px solid #FFC83D; border-top: 20px solid transparent; border-bottom: 20px solid transparent; }
"""


def titles_html():
    els = []
    for id_, t0, t1, inner, cls, style in TITLES:
        d = round(t1 - t0, 3)
        els.append(f'    <div id="{id_}" class="clip ttl {cls}" data-start="{t0}" data-duration="{d}" data-track-index="{len(els)%2}" style="{style}">{inner}</div>')
    js = "\n    ".join(j for j in JS if j)
    return f"""<template>
  <style>{TITLES_CSS}
  </style>
  <div id="root" data-composition-id="titles" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{chr(10).join(els)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {js}
    window.__timelines["titles"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- captions
def cap_groups():
    # split words containing spaces into separate timed words
    ws = []
    for t, a, b in words:
        parts = t.split(" ")
        if len(parts) == 1:
            ws.append((t, a, b)); continue
        step = (b - a) / len(parts)
        for k, p in enumerate(parts):
            ws.append((p, round(a + k*step, 3), round(a + (k+1)*step, 3)))
    groups, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        end_sentence = w[0][-1] in ".,?!"
        gap = (ws[i+1][1] - w[2]) if i + 1 < len(ws) else 1
        if len(cur) >= 3 or end_sentence or gap >= 0.15:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    return groups


HILITE = {"teksi", "london", "black", "cab", "mahal", "the", "knowledge", "underground", "contactless", "apple", "pay",
          "tap", "in", "out", "jimat", "menjimatkan", "ribuan", "tube", "shopping", "makan", "awas", "big", "ben",
          "tower", "bridge", "oxford", "street", "kad", "praktikal"}


def captions_html():
    gs = cap_groups()
    els, js = [], []
    for gi, g in enumerate(gs):
        start = max(0.12, g[0][1] - 0.06)
        nxt = gs[gi+1][0][1] - 0.04 if gi + 1 < len(gs) else DUR
        end = min(max(g[-1][2] + 0.25, start + 0.5), nxt)
        gid = f"cg{gi:03d}"
        spans = []
        for wi, (t, a, b) in enumerate(g):
            key = t.strip(".,?!").lower()
            cls = "w hl" if key in HILITE else "w"
            spans.append(f'<span id="{gid}-w{wi}" class="{cls}">{html.escape(t.upper())}</span>')
            # karaoke: active word goes gold + pops
            js.append(f'tl.fromTo("#{gid}-w{wi}", {{color: "#FFFFFF", scale: 1}}, {{color: "#FFC83D", scale: 1.08, duration: 0.08, ease: "power2.out"}}, {a:.2f});')
            js.append(f'tl.to("#{gid}-w{wi}", {{scale: 1, duration: 0.15, ease: "power2.out"}}, {b:.2f});')
        d = round(end - start, 3)
        els.append(f'    <div id="{gid}" class="clip cap" data-start="{start:.2f}" data-duration="{d}" data-track-index="0">{" ".join(spans)}</div>')
        js.append(f'tl.fromTo("#{gid}", {{opacity: 0, y: 24, scale: 0.94}}, {{opacity: 1, y: 0, scale: 1, duration: 0.14, ease: "power3.out"}}, {start:.2f});')
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    .cap {{ position: absolute; left: 0; width: 1080px; top: 1100px; height: 150px; display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 0 22px;
      padding: 0 200px 0 140px; text-align: center; font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 60px; line-height: 1.08; color: #fff;
      text-shadow: 0 4px 0 rgba(0,0,0,0.85), 0 0 24px rgba(0,0,0,0.65); -webkit-text-stroke: 2px rgba(0,0,0,0.75); paint-order: stroke fill; overflow: visible; }}
    .w {{ display: inline-block; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(els)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    '+j for j in js).lstrip()}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
open(os.path.join(ROOT, "index.html"), "w").write(index_html())
open(os.path.join(ROOT, "compositions", "titles.html"), "w").write(titles_html())
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(captions_html())
print("ok: shots", len(edl), "titles", len(TITLES), "caption groups", len(cap_groups()), "sfx", len(SFX))
