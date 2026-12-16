"""Compositor del reel 'Open House' (versión creativa).
Entrada: base.mp4 (tomas concatenadas 1080x1920@30), voz16.wav.json (palabras).
Salida: video sin audio (argv[1])."""
import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
TOTAL = 37.5
NF = int(TOTAL * FPS)
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F_ITAL = "/usr/share/fonts/opentype/inter/Inter-BoldItalic.otf"
F_SERIF = "/usr/share/fonts/opentype/ebgaramond/EBGaramond12-Bold.otf"
NAVY = (18, 30, 56); GOLD = (232, 193, 112); GOLD2 = (196, 146, 62); WHITE = (255, 255, 255)
TEAL = (94, 224, 210)
CUTS = [6.0, 13.5, 21.5, 29.5]
JUMP = 0.967
SEGS = [(0, 6.0), (6.0, 13.5), (13.5, 21.5), (21.5, 29.5), (29.5, 37.5)]
END = 34.2

def F(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def pegar(fr, rgba, cx, cy, alpha=1.0, escala=1.0, rot=0.0):
    if alpha <= 0.003: return
    if escala != 1.0 or rot != 0.0:
        h, w = rgba.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, escala)
        nw, nh = int(w * escala * 1.15 + 4), int(h * escala * 1.15 + 4)
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        rgba = cv2.warpAffine(rgba, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    h, w = rgba.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    src = rgba[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    a = src[..., 3:4].astype(np.float32) / 255 * alpha
    roi = fr[Y0:Y1, X0:X1].astype(np.float32)
    fr[Y0:Y1, X0:X1] = (roi * (1 - a) + src[..., [2, 1, 0]].astype(np.float32) * a).astype(np.uint8)

def pegar_tl(fr, rgba, x, y, alpha=1.0):
    h, w = rgba.shape[:2]; pegar(fr, rgba, x + w / 2, y + h / 2, alpha)

# ------------------------------------------------------------ texto 3D
def texto3d(txt, size, top, bot, depth=None, font=F_BLACK, side=(40, 28, 10), glow=None, track=0):
    f = F(font, size)
    def ancho(s): return sum(f.getlength(c) for c in s) + track * (len(s) - 1) if track else f.getlength(s)
    tw = ancho(txt); D = depth if depth is not None else max(6, int(size * 0.09)); pad = int(size * 0.45)
    w, h = int(tw + 2 * pad + D), int(size * 1.3 + 2 * pad + D)
    def dibuja(d, x, y, fill, **kw):
        if track:
            for c in txt: d.text((x, y), c, font=f, fill=fill, **kw); x += f.getlength(c) + track
        else: d.text((x, y), txt, font=f, fill=fill, **kw)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dibuja(ImageDraw.Draw(sh), pad + D * 0.8, pad + D * 1.6, (0, 0, 0, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.10)))
    if glow:
        gl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dibuja(ImageDraw.Draw(gl), pad, pad, glow + (170,))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(size * 0.22)))
    d = ImageDraw.Draw(im)
    for k in range(D, 0, -1):
        fct = 0.45 + 0.55 * (1 - k / D)
        dibuja(d, pad + k * 0.5, pad + k, tuple(int(v * fct) for v in side) + (255,))
    mask = Image.new("L", (w, h), 0); dibuja(ImageDraw.Draw(mask), pad, pad, 255)
    g = np.linspace(0, 1, h)[:, None, None]
    grad = (np.array(top, float) * (1 - g) + np.array(bot, float) * g).repeat(w, 1)
    # brillo especular en la parte alta
    hl = np.clip(1 - np.abs(np.linspace(0, 1, h) - 0.38) * 6, 0, 1)[:, None, None] * 40
    grad = np.clip(grad + hl, 0, 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(np.dstack([grad, np.array(mask)]), "RGBA"))
    edge = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dibuja(ImageDraw.Draw(edge), pad, pad, (0, 0, 0, 0), stroke_width=max(2, size // 40), stroke_fill=(20, 14, 6, 140))
    im.alpha_composite(edge)
    return np.array(im)

def texto_plano(txt, size, color=WHITE, font=F_BOLD, sombra=True, track=0, stroke=0):
    f = F(font, size)
    tw = (sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)) if track else f.getlength(txt)
    pad = int(size * 0.5); w, h = int(tw + 2 * pad), int(size * 1.35 + 2 * pad)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    def dib(d, x, y, fill, **kw):
        if track:
            for c in txt: d.text((x, y), c, font=f, fill=fill, **kw); x += f.getlength(c) + track
        else: d.text((x, y), txt, font=f, fill=fill, **kw)
    if sombra:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dib(ImageDraw.Draw(sh), pad + 2, pad + 4, (0, 0, 0, 200))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.12)))
    d = ImageDraw.Draw(im)
    kw = dict(stroke_width=stroke, stroke_fill=(0, 0, 0, 160)) if stroke else {}
    dib(d, pad, pad, color + (255,), **kw)
    return np.array(im)

# ------------------------------------------------------------ banner superior
def banner():
    bw, bh = 960, 236; pad = 40
    im = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad + 6, pad + 14, pad + bw + 6, pad + bh + 14), 22, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    card = np.zeros((bh, bw, 4), np.uint8)
    g = np.linspace(0, 1, bh)[:, None]
    for c, (a, b) in enumerate(zip((28, 44, 78), (12, 20, 40))):
        card[..., c] = (a * (1 - g) + b * g).astype(np.uint8)
    card[..., 3] = 236
    cm = Image.new("L", (bw, bh), 0); ImageDraw.Draw(cm).rounded_rectangle((0, 0, bw - 1, bh - 1), 22, fill=255)
    card[..., 3] = np.minimum(card[..., 3], np.array(cm))
    im.alpha_composite(Image.fromarray(card, "RGBA"), (pad, pad))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + bw, pad + bh), 22, outline=GOLD + (255,), width=3)
    d.rounded_rectangle((pad + 10, pad + 10, pad + bw - 10, pad + bh - 10), 16, outline=GOLD + (90,), width=1)
    f1 = F(F_SEMI, 25); t1 = "VISITA  EXCLUSIVA"; tr = 7
    w1 = sum(f1.getlength(c) for c in t1) + tr * (len(t1) - 1); x = pad + bw / 2 - w1 / 2
    for c in t1: d.text((x, pad + 26), c, font=f1, fill=(225, 228, 236)); x += f1.getlength(c) + tr
    d.line((pad + bw / 2 - w1 / 2 - 70, pad + 42, pad + bw / 2 - w1 / 2 - 18, pad + 42), fill=GOLD, width=2)
    d.line((pad + bw / 2 + w1 / 2 + 18, pad + 42, pad + bw / 2 + w1 / 2 + 70, pad + 42), fill=GOLD, width=2)
    f2 = F(F_SERIF, 104); t2 = "OPEN HOUSE"; tr2 = 6
    w2 = sum(f2.getlength(c) for c in t2) + tr2 * (len(t2) - 1); x = pad + bw / 2 - w2 / 2
    for c in t2: d.text((x, pad + 50), c, font=f2, fill=WHITE); x += f2.getlength(c) + tr2
    f3 = F(F_BLACK, 27); t3 = "AGENDA HOY TU RECORRIDO"; pw = f3.getlength(t3) + 90
    d.rounded_rectangle((pad + bw / 2 - pw / 2, pad + 172, pad + bw / 2 + pw / 2, pad + 214), 21, fill=GOLD)
    d.text((pad + bw / 2 - f3.getlength(t3) / 2, pad + 178), t3, font=f3, fill=NAVY)
    arr = np.array(im)
    # máscara del área de texto para el brillo
    return arr, (pad, pad, bw, bh)
BAN, BAN_BOX = banner()
BAN_Y = 52 + BAN.shape[0] / 2 - 40

def brillo(rgba, prog, box):
    """Banda diagonal brillante que barre la tarjeta (prog 0..1)."""
    out = rgba.copy(); h, w = out.shape[:2]
    x0, y0, bw, bh = box
    xx, yy = np.meshgrid(np.arange(w), np.arange(h))
    pos = x0 - 200 + prog * (bw + 400)
    band = np.clip(1 - np.abs((xx - pos) + (yy - y0) * 0.6) / 60, 0, 1) ** 2
    inside = (xx > x0) & (xx < x0 + bw) & (yy > y0) & (yy < y0 + bh)
    band *= inside
    out[..., :3] = np.clip(out[..., :3] + band[..., None] * 90, 0, 255).astype(np.uint8)
    return out

# ------------------------------------------------------------ ficha inferior
def ficha(m2=False):
    bw, bh = 960, 150
    im = Image.new("RGBA", (bw + 60, bh + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((34, 42, 30 + bw + 4, 30 + bh + 12), 18, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, 30 + bw, 30 + bh), 18, fill=(16, 26, 50, 232), outline=GOLD + (200,), width=2)
    d.rectangle((30, 52, 38, 30 + bh - 22), fill=GOLD)
    d.text((66, 50), "CASA FAMILIAR" + ("  ·  200 m²" if m2 else ""), font=F(F_BLACK, 44), fill=WHITE)
    d.text((66, 112), "Cocina abierta  ·  Luz natural  ·  Zona exclusiva", font=F(F_SEMI, 25), fill=(200, 206, 220))
    d.line((30 + bw - 300, 56, 30 + bw - 300, 30 + bh - 26), fill=GOLD + (120,), width=1)
    fp = F(F_SEMI, 22); d.text((30 + bw - 272, 58), "P R E C I O", font=fp, fill=GOLD)
    d.text((30 + bw - 272, 84), "A consultar", font=F(F_SERIF, 54), fill=GOLD)
    return np.array(im)
FICHA = ficha(False); FICHA_M2 = ficha(True)
FICHA_Y = H - 150 - FICHA.shape[0] / 2 + 20

# ------------------------------------------------------------ subtítulos cinéticos
WORDS = []
for s in json.load(open("voz16.wav.json")):
    for a, b, w in s["w"]:
        WORDS.append([a, b, w.strip()])
def idx(word, desde=0):
    for i in range(desde, len(WORDS)):
        if WORDS[i][2].lower().strip(".,?¿!…") == word.lower(): return i
    raise KeyError(word)
# (palabras antes, clave, después, paleta)
PAL = {"oro": ((255, 226, 150), (214, 150, 50), (60, 38, 10), (255, 190, 90)),
       "blanco": ((255, 255, 255), (200, 214, 235), (30, 40, 70), (150, 190, 255)),
       "teal": ((170, 255, 240), (40, 190, 175), (8, 50, 48), (90, 240, 220))}
GRUPOS_TXT = [
    ([], ["Vivir"], [], "oro"),
    (["no", "se", "trata", "de"], ["dónde"], ["vives,"], "blanco"),
    (["sino", "de", "todo", "lo", "que"], ["tienes"], [], "teal"),
    (["a", "tu"], ["alrededor."], [], "oro"),
    (["A", "minutos", "de"], ["centros", "comerciales,"], [], "blanco"),
    ([], ["restaurantes,"], [], "teal"),
    (["en", "una", "de", "las", "zonas"], ["más", "buscadas…"], [], "oro"),
    (["Empieza", "tus"], ["mañanas"], [], "oro"),
    (["en", "una", "casa", "con", "más", "de"], ["200"], [], "contador"),
    (["llena", "de"], ["luz", "natural."], [], "oro"),
    ([], ["Cocina", "abierta,"], [], "blanco"),
    ([], ["habitaciones"], [], "teal"),
    (["y", "espacio", "de"], ["sobra"], [], "oro"),
    (["para", "recibir", "a"], ["los", "tuyos."], [], "blanco"),
    ([], ["Oportunidades"], ["como", "esta", "no", "esperan."], "oro"),
    ([], ["Contáctame"], ["hoy"], "teal"),
    (["y", "agenda", "tu"], ["visita."], [], "oro"),
]
GRUPOS = []; pos = 0
for antes, clave, despues, pal in GRUPOS_TXT:
    toks = antes + clave + despues; i0 = idx(toks[0].strip(".,…"), pos)
    ws = WORDS[i0:i0 + len(toks)]; pos = i0 + len(toks)
    GRUPOS.append(dict(antes=ws[:len(antes)], clave=ws[len(antes):len(antes) + len(clave)],
                       despues=ws[len(antes) + len(clave):], pal=pal,
                       ini=ws[0][0] - 0.06))
for k, g in enumerate(GRUPOS):
    fin_nat = g["clave"][-1][1] if not g["despues"] else g["despues"][-1][1]
    nxt = GRUPOS[k + 1]["ini"] if k + 1 < len(GRUPOS) else END
    g["fin"] = min(fin_nat + 0.55, nxt - 0.02)
    if g["fin"] > END - 0.05: g["fin"] = END - 0.05
    if any(g["ini"] < c < g["fin"] for c in CUTS):  # no cruzar cortes
        g["fin"] = min(c for c in CUTS if g["ini"] < c < g["fin"]) - 0.02
cache = {}
def cached(k, fn):
    if k not in cache: cache[k] = fn()
    return cache[k]
def limpiar(s): return s.strip(",.…").replace("contactame", "contáctame")

def subtitulos(fr, t):
    for gi, g in enumerate(GRUPOS):
        if not (g["ini"] <= t < g["fin"] + 0.15): continue
        salida = clamp((t - g["fin"]) / 0.15)  # 0..1 durante la salida
        aout = 1 - salida
        cy = 1180 if not (6.0 <= t < 13.5) else 860
        # palabras pequeñas antes de la clave (aparecen una a una)
        if g["antes"]:
            txt_full = " ".join(limpiar(w[2]) for w in g["antes"]).upper()
            f = F(F_BOLD, 50); tr = 3
            total_w = sum(f.getlength(c) for c in txt_full) + tr * (len(txt_full) - 1)
            x = W / 2 - total_w / 2
            for wi, w in enumerate(g["antes"]):
                s = limpiar(w[2]).upper()
                ww = sum(f.getlength(c) for c in s) + tr * (len(s) - 1)
                u = ease_out((t - w[0] + 0.03) / 0.16)
                img = cached(("p", s), lambda s=s: texto_plano(s, 50, WHITE, F_BOLD, track=3))
                pegar(fr, img, x + ww / 2, cy - (190 if g["pal"] == "contador" else 150) + (1 - u) * 26, alpha=u * aout)
                x += ww + f.getlength(" ") + tr
        # palabra clave
        kt = g["clave"][0][0]
        if t >= kt - 0.04:
            u = clamp((t - kt + 0.04) / 0.26)
            esc = (0.35 + 0.65 * back(u)) * (1 + 0.12 * salida)
            rot = (1 - ease_out(u)) * (-7 if gi % 2 else 7)
            if g["pal"] == "contador":
                prog = ease_out((t - kt) / 0.75)
                n = int(round(200 * prog))
                img = cached(("n", n), lambda n=n: texto3d(f"{n} m²", 210, *PAL["oro"][:2], side=PAL["oro"][2], glow=PAL["oro"][3]))
            else:
                txt = " ".join(limpiar(w[2]) for w in g["clave"]).upper()
                top, bot, side, glow = PAL[g["pal"]]
                size = 150 if len(txt) <= 9 else (118 if len(txt) <= 13 else 92)
                img = cached(("k", gi), lambda txt=txt, size=size, top=top, bot=bot, side=side, glow=glow: texto3d(txt, size, top, bot, side=side, glow=glow))
                if img.shape[1] > W * 0.98:
                    esc *= W * 0.96 / img.shape[1]
            pegar(fr, img, W / 2, cy, alpha=min(1, u * 3) * aout, escala=esc, rot=rot)
            # destello al aparecer
            if u < 1 and g["pal"] != "contador":
                pass
        # palabras después (itálica, debajo)
        if g["despues"]:
            s = " ".join(limpiar(w[2]) for w in g["despues"])
            u = ease_out((t - g["despues"][0][0] + 0.03) / 0.2)
            img = cached(("d", gi), lambda s=s: texto_plano(s, 56, WHITE, F_ITAL))
            pegar(fr, img, W / 2, cy + 150 - (1 - u) * 20, alpha=u * aout)

# ------------------------------------------------------------ fichas de la zona (S2)
def icono(tipo, r=34):
    s = 4; S = r * 2 * s
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S - 1, S - 1), fill=GOLD + (255,))
    c = NAVY + (255,); L = S
    if tipo == "lago":
        for k in range(3):
            y = L * (0.36 + 0.14 * k)
            pts = [(L * 0.2 + i * L * 0.6 / 20, y + math.sin(i / 20 * 2 * math.pi * 1.5) * L * 0.04) for i in range(21)]
            d.line(pts, fill=c, width=int(L * 0.05))
    elif tipo == "golf":
        d.line((L * 0.42, L * 0.22, L * 0.42, L * 0.78), fill=c, width=int(L * 0.05))
        d.polygon([(L * 0.44, L * 0.22), (L * 0.74, L * 0.32), (L * 0.44, L * 0.44)], fill=c)
        d.ellipse((L * 0.28, L * 0.72, L * 0.6, L * 0.82), fill=c)
    elif tipo == "compras":
        d.rounded_rectangle((L * 0.27, L * 0.38, L * 0.73, L * 0.78), int(L * 0.04), fill=c)
        d.arc((L * 0.36, L * 0.22, L * 0.64, L * 0.52), 180, 360, fill=c, width=int(L * 0.05))
    elif tipo == "restaurante":
        d.line((L * 0.38, L * 0.22, L * 0.38, L * 0.78), fill=c, width=int(L * 0.05))
        for dx in (-0.07, 0, 0.07): d.line((L * (0.38 + dx), L * 0.22, L * (0.38 + dx), L * 0.4), fill=c, width=int(L * 0.03))
        d.ellipse((L * 0.56, L * 0.22, L * 0.7, L * 0.5), fill=c)
        d.line((L * 0.63, L * 0.45, L * 0.63, L * 0.78), fill=c, width=int(L * 0.05))
    return np.array(im.resize((r * 2, r * 2), Image.LANCZOS))

def chip(tipo, txt):
    ic = Image.fromarray(icono(tipo)); f = F(F_BLACK, 34)
    w = int(f.getlength(txt) + 68 + 70); h = 88
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((17, 21, w + 15, h + 19), 44, fill=(0, 0, 0, 140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((15, 15, w + 15, h + 15), 44, fill=(14, 24, 46, 225), outline=GOLD + (170,), width=2)
    im.alpha_composite(ic, (25, 25)); d.text((105, 36), txt, font=f, fill=WHITE)
    return np.array(im)
CHIPS = [(7.75, chip("compras", "CENTROS COMERCIALES")), (8.05, chip("lago", "LAGO")),
         (8.85, chip("restaurante", "RESTAURANTES")), (9.8, chip("golf", "GOLF"))]
CHIP_HDR = texto_plano("LO QUE TIENES CERCA", 28, GOLD, F_BLACK, track=6)

def zona(fr, t):
    if not (7.4 <= t < 13.6): return
    aout = 1 - clamp((t - 13.1) / 0.3)
    u = ease_out((t - 7.45) / 0.3)
    pegar_tl(fr, CHIP_HDR, 48 - (1 - u) * 60, 1170, alpha=u * aout)
    for k, (t0, img) in enumerate(CHIPS):
        u = back((t - t0) / 0.35)
        if t < t0: continue
        y = 1235 + k * 92
        pegar_tl(fr, img, 40 - (1 - u) * 400, y, alpha=clamp((t - t0) / 0.15) * aout)

# ------------------------------------------------------------ rótulos de espacios (S4)
ROOMS = [(21.55, 23.85, "01", "COCINA"), (23.95, 25.6, "02", "HABITACIÓN PRINCIPAL"),
         (25.7, 27.1, "03", "COMEDOR"), (27.2, 29.35, "04", "BAÑO PRINCIPAL")]
def rotulo(num, txt):
    im = Image.new("RGBA", (980, 170), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((12, 34), num, font=F(F_SERIF, 92), fill=(0, 0, 0, 200)); d.text((138, 50), txt, font=F(F_BLACK, 54), fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.text((10, 30), num, font=F(F_SERIF, 92), fill=GOLD)
    d.text((136, 46), txt, font=F(F_BLACK, 54), fill=WHITE)
    d.text((138, 112), "RECORRIDO INTERIOR", font=F(F_SEMI, 22), fill=(230, 230, 236))
    return np.array(im)
def espacios(fr, t):
    for a, b, num, txt in ROOMS:
        if not (a <= t < b): continue
        u = ease_out((t - a) / 0.3); v = clamp((b - t) / 0.2)
        img = cached(("room", num), lambda: rotulo(num, txt))
        # revelado por máscara (wipe de izquierda a derecha)
        rev = img.copy(); cut = int(rev.shape[1] * u); rev[:, cut:, 3] = 0
        pegar_tl(fr, rev, 46, 360, alpha=v)
        lw = int(420 * u)
        cv2.line(fr, (146, 360 + 150), (146 + lw, 360 + 150), GOLD[::-1], 3, cv2.LINE_AA)

# ------------------------------------------------------------ tarjeta final
END_A = texto3d("AGENDA", 150, (255, 255, 255), (205, 215, 235), side=(30, 40, 70))
END_B = texto3d("TU VISITA", 170, *PAL["oro"][:2], side=PAL["oro"][2], glow=PAL["oro"][3])
def boton():
    f = F(F_BLACK, 42); txt = "ESCRÍBEME HOY  →"; w = int(f.getlength(txt) + 120); h = 104
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle((40, 40, w + 40, h + 40), 52, fill=GOLD + (200,))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((40, 40, w + 40, h + 40), 52, fill=GOLD)
    d.rounded_rectangle((40, 40, w + 40, h / 2 + 40), 52, fill=(246, 214, 142))
    d.rectangle((40, h / 2 + 10, w + 40, h / 2 + 40), fill=(246, 214, 142))
    d.text((100, 40 + h / 2 - 29), txt, font=f, fill=NAVY)
    return np.array(im)
BOTON = boton()
END_SUB = texto_plano("OPEN HOUSE  ·  VISITA EXCLUSIVA", 30, (235, 235, 240), F_SEMI, track=5)
rng = np.random.default_rng(3)
PART = [(rng.uniform(0, W), rng.uniform(H * 0.35, H), rng.uniform(3, 11), rng.uniform(20, 70), rng.uniform(0, 6.28)) for _ in range(46)]
def tarjeta_final(fr, t):
    if t < END: return
    u = clamp((t - END) / 0.5)
    # degradado oscuro inferior
    g = np.clip((np.arange(H) - H * 0.38) / (H * 0.35), 0, 1)[:, None, None] * 0.82 * ease_io(u)
    fr[:] = (fr * (1 - g) + np.array(NAVY[::-1]) * 0.5 * g).astype(np.uint8)
    # partículas doradas (bokeh)
    lay = np.zeros_like(fr)
    for x, y, r, vy, ph in PART:
        yy = y - (t - END) * vy; xx = x + math.sin(t * 1.3 + ph) * 18
        a = 0.5 + 0.5 * math.sin(t * 3 + ph)
        cv2.circle(lay, (int(xx), int(yy)), int(r), tuple(int(c * a * u) for c in GOLD[::-1]), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 3)
    fr[:] = np.clip(fr.astype(np.int16) + lay, 0, 255).astype(np.uint8)
    ua = back((t - END - 0.05) / 0.45); ub = back((t - END - 0.22) / 0.45)
    pegar(fr, END_A, W / 2 - (1 - ua) * 700, 1190, alpha=clamp((t - END) / 0.2))
    pegar(fr, END_B, W / 2 + (1 - ub) * 700, 1350, alpha=clamp((t - END - 0.18) / 0.2))
    lw = int(560 * ease_out((t - END - 0.45) / 0.4))
    if lw > 0: cv2.line(fr, (W // 2 - lw // 2, 1470), (W // 2 + lw // 2, 1470), GOLD[::-1], 4, cv2.LINE_AA)
    ubt = back((t - END - 0.6) / 0.4)
    if ubt > 0:
        pulso = 1 + 0.035 * math.sin((t - END) * 6)
        pegar(fr, BOTON, W / 2, 1600, alpha=clamp((t - END - 0.6) / 0.15), escala=max(0.01, ubt) * pulso)
    pegar(fr, END_SUB, W / 2, 1730, alpha=clamp((t - END - 0.9) / 0.3))

# ------------------------------------------------------------ cámara y transiciones
def seg_de(t):
    for i, (a, b) in enumerate(SEGS):
        if a <= t < b: return i, a, b
    return 4, SEGS[4][0], SEGS[4][1]
def camara(t):
    i, a, b = seg_de(t); u = (t - a) / (b - a)
    z = 1.0 + 0.06 * ease_io(u)
    if i == 0 and t >= JUMP: z += 0.10 * (1 - ease_out((t - JUMP) / 0.5)) + 0.04
    if i == 0 and t < 0.5: z += 0.25 * (1 - ease_out(t / 0.5))
    if i in (1, 3):  # pulso al ritmo
        ph = (t % 0.5) / 0.5; z += 0.018 * math.exp(-ph * 8)
    if i == 4 and t > END: z += 0.05 * ease_io((t - END) / 3)
    return z
def zoom(fr, z, dx=0, dy=0):
    M = np.float32([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2 + dy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def zoom_blur(fr, k):
    acc = fr.astype(np.float32); n = 6
    for i in range(1, n): acc += zoom(fr, 1 + k * 0.32 * i / n)
    return (acc / n).astype(np.uint8)
def spin_blur(fr, k, sgn=1):
    acc = np.zeros_like(fr, np.float32); n = 7
    for i in range(n):
        M = cv2.getRotationMatrix2D((W / 2, H / 2), sgn * (k * 50 * (i / n - 0.5) + k * 70), 1 + k * 0.3)
        acc += cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc / n).astype(np.uint8)
def whip(fr, k, d=1):
    L = int(1 + k * W * 0.22) | 1; ker = np.ones((1, L), np.float32) / L
    out = cv2.filter2D(fr, -1, ker)
    M = np.float32([[1, 0, d * k * W * 0.3], [0, 1, 0]])
    return cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def rgb_split(fr, k):
    s = int(k * 22); out = fr.copy()
    out[..., 2] = np.roll(fr[..., 2], s, axis=1); out[..., 0] = np.roll(fr[..., 0], -s, axis=1)
    return out
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def light_leak(fr, k, seed=0):
    if k <= 0.01: return fr
    cx = W * (0.2 + 0.6 * ((seed * 0.37) % 1)); cy = H * (0.3 + 0.4 * ((seed * 0.61) % 1))
    r = np.exp(-(((XX - cx) / (W * 0.55)) ** 2 + ((YY - cy) / (H * 0.4)) ** 2))
    col = np.array([60, 150, 255], np.float32)  # BGR naranja cálido
    return np.clip(fr.astype(np.float32) + r[..., None] * col * k, 0, 255).astype(np.uint8)
VIG = (1 - 0.32 * np.clip(((XX - W / 2) / (W * 0.75)) ** 2 + ((YY - H / 2) / (H * 0.75)) ** 2, 0, 1))[..., None]
TR = 0.22
def transiciones(fr, t):
    for ci, c in enumerate(CUTS):
        d = t - c
        if -TR <= d < TR:
            k = 1 - abs(d) / TR
            if ci == 0: fr = spin_blur(fr, k, 1); fr = light_leak(fr, k * 0.9, 1)
            elif ci == 1: fr = zoom_blur(fr, k)
            elif ci == 2: fr = whip(fr, k, -1 if d < 0 else 1); fr = rgb_split(fr, k)
            else: fr = zoom_blur(fr, k); fr = light_leak(fr, k, 3)
            if abs(d) < 1 / FPS * 1.5: fr = np.clip(fr.astype(np.int16) + 70, 0, 255).astype(np.uint8)
    if t < 0.25:  # destello inicial
        fr = np.clip(fr.astype(np.float32) + 255 * (1 - t / 0.25), 0, 255).astype(np.uint8)
    if JUMP <= t < JUMP + 0.07: fr = rgb_split(fr, 0.6)
    return fr

# ------------------------------------------------------------ bucle principal
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "base.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", sys.argv[1]], stdin=subprocess.PIPE)
solo = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
grain_seed = np.random.default_rng(11)
for fi in range(NF):
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = fi / FPS
    if solo and not any(abs(t - s) < 0.5 / FPS for s in solo): continue
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    fr = zoom(fr, camara(t))
    fr = transiciones(fr, t)
    fr = (fr * VIG).astype(np.uint8)
    noise = grain_seed.integers(-6, 7, (H // 2, W // 2, 1), dtype=np.int16)
    fr = np.clip(fr.astype(np.int16) + cv2.resize(noise, (W, H))[..., None], 0, 255).astype(np.uint8)
    # gráficos
    ga = 1 - clamp((t - END) / 0.35)
    if t >= 0.25 and ga > 0:
        u = back((t - 0.25) / 0.6)
        img = BAN
        ph = ((t - 1.0) % 5.0) / 1.1
        if t > 1.0 and ph < 1: img = brillo(BAN, ph, BAN_BOX)
        pegar(fr, img, W / 2, BAN_Y - (1 - u) * 340 - (1 - ga) * 340, alpha=clamp((t - 0.25) / 0.2) * ga)
    if t >= 1.1 and ga > 0:
        u = ease_out((t - 1.1) / 0.5)
        img = FICHA_M2 if t >= 19.0 else FICHA
        pop = 1 + 0.06 * math.exp(-max(0, t - 19.0) * 8) if t >= 19.0 else 1
        rev = img.copy(); rev[:, int(rev.shape[1] * u):, 3] = 0
        pegar(fr, rev, W / 2, FICHA_Y + (1 - ga) * 300, alpha=ga, escala=pop)
    zona(fr, t); espacios(fr, t); subtitulos(fr, t); tarjeta_final(fr, t)
    # barra de progreso
    pw = int(W * t / TOTAL); cv2.rectangle(fr, (0, H - 8), (pw, H), GOLD[::-1], -1)
    if solo: cv2.imwrite(f"prev_{t:05.2f}.jpg", cv2.resize(fr, (540, 960))); continue
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait()
print("ok")
