"""Capa 2D (HyperFrames) sobre el fondo 3D de Blender: zoom de cámara, monigote y subtítulos. Prueba de 8 s."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "videos/01_isla"))
from rig_lib import INK, RED, YEL, Anim, rig
ROOT = Path(__file__).parent
W, H, DUR = 1080, 1920, 8.0
a = Anim()
DET = dict(shirt="#a47148", pants="#3d405b", hat="fedora")
a.face("det", 0, "o", (-24, 24), (-14, -4))
a.pose("det", 0, .01, uaR=-140, faR=-40, head=-8)
a.breathe("det", 0, DUR)
a.raw('tl.fromTo("#fondo",{scale:1},{scale:1.08,duration:8,ease:"none",transformOrigin:"50% 60%"},0);')
a.raw('tl.fromTo("#det",{attr:{transform:"translate(600 1450) scale(1.5)"}},{attr:{transform:"translate(640 1450) scale(1.5)"},duration:8,ease:"none"},0);')
a.raw('tl.from("#titulo",{scale:.4,opacity:0,transformOrigin:"50% 50%",duration:.5,ease:"back.out(2)"},.3);')
a.raw('tl.from("#pill",{opacity:0,y:30,duration:.4},.8);')
words = "LA NOCHE DEL ONCE DE JUNIO TRES PRESOS DESAPARECIERON".split()
caps = "".join(f'<span id="w{i}" class="w">{w}</span>' for i, w in enumerate(words))
for i in range(len(words)):
    a.raw(f'tl.from("#w{i}",{{scale:.4,opacity:0,y:24,duration:.18,ease:"back.out(3)"}},{0.5 + i * 0.5:.2f});')
js = "\n".join("  " + l for l in a.lines)
html = f'''<!doctype html><html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="./gsap.min.js"></script><style>
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#root{{width:100%;height:100%;position:relative;overflow:hidden;font-family:Lato,sans-serif}}
#fondo{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
svg{{position:absolute;inset:0}}
.titulo{{position:absolute;left:0;right:0;top:220px;text-align:center;font:900 150px Lato,sans-serif;color:#ffd60a;-webkit-text-stroke:14px {INK};paint-order:stroke fill}}
.pill{{position:absolute;left:50%;transform:translateX(-50%);top:420px;background:{RED};color:#fff;font:900 58px Lato,sans-serif;padding:18px 40px;border-radius:60px;border:8px solid {INK}}}
.cap{{position:absolute;left:60px;right:60px;bottom:200px;display:flex;flex-wrap:wrap;gap:0 18px;justify-content:center}}
.cap .w{{display:inline-block;font:900 86px Lato,sans-serif;color:#fff;-webkit-text-stroke:12px {INK};paint-order:stroke fill}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
<img id="fondo" src="assets/fondo_alcatraz.png"/>
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{rig("det", 600, 1450, 1.5, **DET)}</svg>
<div id="titulo" class="titulo">ALCATRAZ</div>
<div id="pill" class="pill">11 JUN 1962</div>
<div class="cap">{caps}</div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
{js}
  window.__timelines["main"] = tl;
  tl.seek(0);
</script></body></html>'''
(ROOT / "index.html").write_text(html, encoding="utf-8")
print("ok index.html")
