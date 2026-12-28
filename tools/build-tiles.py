"""Render Apple-style product tiles to 2x PNGs with headless Chrome.

Usage: python3 -I build.py SRC_DIR OUT_DIR
"""
import html
import subprocess
import sys
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SRC, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()

BASE_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
html { background: transparent; }
html, body { width: %(w)dpx; height: %(h)dpx; overflow: hidden; }
body { border-radius: %(radius)dpx; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Helvetica Neue", sans-serif;
  -webkit-font-smoothing: antialiased; text-align: center;
  background: var(--bg); color: var(--ink);
  display: flex; flex-direction: column; align-items: center;
  padding-top: %(top)dpx; position: relative;
}
.light { --bg: #f5f5f7; --ink: #1d1d1f; --sub: #6e6e73; --eyebrow: #86868b; --shadow: rgba(0,0,0,.18); }
.dark  { --bg: #000000; --ink: #f5f5f7; --sub: #a1a1a6; --eyebrow: #86868b; --shadow: rgba(0,0,0,.6); }
.dark.metal { background: radial-gradient(120%% 80%% at 50%% 0%%, #1c1c1e 0%%, #000 60%%); }
.light.metal { background: linear-gradient(#fbfbfd, #ececf0); }
.icon { width: %(icon)dpx; height: %(icon)dpx; border-radius: 22%%; margin-bottom: 22px;
        filter: drop-shadow(0 10px 22px var(--shadow)); }
.eyebrow { font-size: 17px; font-weight: 600; letter-spacing: .2px; color: var(--eyebrow); margin-bottom: 6px; }
.name { font-size: %(name)dpx; font-weight: 600; letter-spacing: -.015em; line-height: 1.05; }
.head { font-size: %(head)dpx; font-weight: 600; letter-spacing: -.01em; line-height: 1.15; margin-top: 14px;
        background: var(--headfill, none); -webkit-background-clip: text; }
.sub { font-size: %(sub)dpx; font-weight: 400; color: var(--sub); line-height: 1.42; margin-top: 12px; max-width: %(subw)dpx; }
.cta { margin-top: 20px; font-size: 19px; color: #2997ff; letter-spacing: .1px; }
.light .cta { color: #0066cc; }
.cta span { margin: 0 14px; }
.shot { position: absolute; left: 50%%; transform: translateX(-50%%); bottom: %(shotbottom)dpx; width: %(shotw)dpx;
        border-radius: 14px; box-shadow: 0 30px 80px var(--shadow), 0 0 0 1px rgba(127,127,127,.18); }
.fade { position: absolute; left: 0; right: 0; bottom: 0; height: 90px;
        background: linear-gradient(to bottom, transparent, var(--bg)); }
.metal .fade { display: none; }
.dark .head.chrome { --headfill: linear-gradient(180deg, #ffffff 0%%, #c7c7cc 100%%); color: transparent; }
"""

TILES = [
    dict(file="strata", theme="light", w=1200, h=860, top=74, icon=88, name=64, head=30, sub=20, subw=640,
         shotw=900, shotbottom=-185, eyebrow="For every save",
         title="Strata", headline="Every change. Always a way back.",
         body="Version history for creative projects. Strata keeps each save, tells you what changed, and works with 367 apps.",
         icon_src="strata-icon.png", shot="strata-shot.png"),
    dict(file="flock", theme="dark metal", w=1200, h=860, top=74, icon=88, name=64, head=30, sub=20, subw=640,
         shotw=820, shotbottom=-165, eyebrow="Render together",
         title="Flock", headline="All your computers. One render.", chrome=True,
         body="Shares the frames of Blender, After Effects, Houdini and more across your Macs and PCs, and goes on where it stopped.",
         icon_src="flock-icon.png", shot="flock-shot.png"),
    dict(file="waypoint", theme="light", w=1200, h=860, top=74, icon=88, name=64, head=30, sub=20, subw=640,
         shotw=900, shotbottom=-235, eyebrow="Every VPN, one place",
         title="Waypoint", headline="One switch. The fastest road.",
         body="Finds the VPN apps on your Mac, ranks their servers, and connects through the best one, or several in a row.",
         icon_src="waypoint-icon.png", shot="waypoint-shot.png"),
    dict(file="ongoing", theme="dark metal", w=1200, h=800, top=74, icon=88, name=64, head=30, sub=20, subw=620,
         shotw=616, shotbottom=56, eyebrow="Built for long renders",
         title="Ongoing", headline="Close the lid. The render goes on.", chrome=True,
         body="Keeps your Mac awake while creative apps and render workers run.",
         icon_src="ongoing-icon.png", shot="ongoing-shot.png"),
    dict(file="batcave", theme="light metal", w=590, h=440, top=64, icon=76, name=40, head=21, sub=17, subw=420,
         eyebrow="Also from Griffin Studio", title="BatCave", headline="Comics, ready to read.",
         body="CBZ and PDF, straight to Apple Books.", icon_src="batcave-icon.png"),
    dict(file="unlimited", theme="dark metal", w=590, h=440, top=64, icon=76, name=40, head=21, sub=17, subw=420,
         eyebrow="Also from Griffin Studio", title="Unlimited Claude", headline="Your own AI studio.", chrome=True,
         body="Self-hosted chat with vision, images and video.", icon_src="unlimited-icon.svg"),
]


def page(t):
    css = BASE_CSS % {**t, "radius": 30 if t["w"] > 800 else 24, "shotw": t.get("shotw", 0), "shotbottom": t.get("shotbottom", 0)}
    e = html.escape
    shot = (f'<img class="shot" src="{(SRC / t["shot"]).as_uri()}"><div class="fade"></div>'
            if t.get("shot") else "")
    head_cls = "head chrome" if t.get("chrome") else "head"
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head>
<body class="{t['theme']}">
  <img class="icon" src="{(SRC / t['icon_src']).as_uri()}">
  <div class="eyebrow">{e(t['eyebrow'])}</div>
  <div class="name">{e(t['title'])}</div>
  <div class="{head_cls}">{e(t['headline'])}</div>
  <div class="sub">{e(t['body'])}</div>
  {shot}
</body></html>"""


OUT.mkdir(parents=True, exist_ok=True)
work = OUT / "html"
work.mkdir(exist_ok=True)
for t in TILES:
    src = work / f"{t['file']}.html"
    src.write_text(page(t), encoding="utf-8")
    png = OUT / f"{t['file']}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    "--allow-file-access-from-files", "--force-device-scale-factor=2",
                    "--default-background-color=00000000",
                    f"--window-size={t['w']},{t['h']}", "--virtual-time-budget=4000",
                    f"--screenshot={png}", src.as_uri()],
                   check=True, capture_output=True, timeout=90)
    print(png.name, png.stat().st_size)
