#!/usr/bin/env python3
"""Monta un reel inmobiliario vertical (estilo "Open House") a partir de tomas
generadas con Veo 3 (u otras), una voz en off opcional y música opcional.

Uso:  python3 montar_reel.py proyecto.json
Ver plantilla_proyecto.json para el formato.
Requiere: ffmpeg, numpy, opencv-python, Pillow; faster-whisper solo para subtítulos automáticos.
"""
import json, math, os, subprocess, sys, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FUENTES = {
    "serif": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/georgiab.ttf", "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"],
    "sans": ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"],
    "negra": ["/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/ariblk.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf"],
    "italica": ["/usr/share/fonts/opentype/inter/Inter-BoldItalic.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf", "C:/Windows/Fonts/arialbi.ttf"],
}
def fuente(tipo, size, cfg):
    rutas = ([cfg["fuentes"][tipo]] if cfg.get("fuentes", {}).get(tipo) else []) + FUENTES[tipo]
    for r in rutas:
        if os.path.exists(r): return ImageFont.truetype(r, size)
    return ImageFont.load_default(size)

def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)

def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip())

# ---------------- gráficos fijos ----------------
def caja(d, xy, r, fill, borde=None, ancho=3):
    d.rounded_rectangle(xy, r, fill=fill, outline=borde, width=ancho if borde else 0)

def texto_centrado(d, cx, y, t, f, fill, espaciado=0):
    if espaciado:
        w = sum(f.getlength(c) for c in t) + espaciado * (len(t) - 1); x = cx - w / 2
        for c in t: d.text((x, y), c, font=f, fill=fill); x += f.getlength(c) + espaciado
    else:
        d.text((cx - f.getlength(t) / 2, y), t, font=f, fill=fill)

def capa_graficos(cfg, W, H):
    s = W / 1080
    navy = hexrgb(cfg["colores"]["fondo"]) + (235,); oro = hexrgb(cfg["colores"]["acento"]); bl = (255, 255, 255)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = cfg.get("banner")
    if b:
        x0, y0, x1, y1 = int(40*s), int(40*s), int(W-40*s), int(300*s)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0+6, y0+10, x1+6, y1+10), int(14*s), fill=(0, 0, 0, 120))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12*s)))
        caja(d, (x0, y0, x1, y1), int(14*s), navy, oro + (255,), max(2, int(3*s)))
        texto_centrado(d, W/2, y0+28*s, b.get("linea1", "").upper(), fuente("sans", int(26*s), cfg), bl, espaciado=4*s)
        texto_centrado(d, W/2, y0+72*s, b.get("titulo", "").upper(), fuente("serif", int(92*s), cfg), bl)
        ph = b.get("horario")
        if ph:
            f = fuente("sans", int(30*s), cfg); pw = f.getlength(ph) + 140*s
            caja(d, (W/2-pw/2, y0+190*s, W/2+pw/2, y0+238*s), int(24*s), oro + (255,))
            texto_centrado(d, W/2, y0+197*s, ph, f, hexrgb(cfg["colores"]["fondo"]))
    p = cfg.get("inferior")
    if p:
        x0, y0, x1, y1 = int(40*s), int(H-330*s), int(W-40*s), int(H-200*s)
        caja(d, (x0, y0, x1, y1), int(12*s), navy, oro + (255,), max(2, int(2*s)))
        d.text((x0+30*s, y0+26*s), p.get("direccion", ""), font=fuente("sans", int(36*s), cfg), fill=bl)
        d.text((x0+30*s, y0+74*s), p.get("ciudad", ""), font=fuente("sans", int(24*s), cfg), fill=(210, 215, 225))
        fp = fuente("serif", int(58*s), cfg); pr = p.get("precio", "")
        d.text((x1-30*s-fp.getlength(pr), y0+30*s), pr, font=fp, fill=oro)
    return np.array(im)

# ---------------- subtítulos cinéticos ----------------
PALETA = [(244, 196, 48), (120, 220, 60), (60, 120, 230), (40, 200, 240), (255, 255, 255)]
def palabra_grande(txt, cfg, W, color):
    s = W / 1080; f = fuente("negra", int(150*s), cfg)
    while f.getlength(txt) > W*0.86 and f.size > 40: f = fuente("negra", f.size-6, cfg)
    w, h = int(f.getlength(txt)+60*s), int(f.size*1.5)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((30*s+6*s, 10*s+8*s), txt, font=f, fill=(0, 0, 0, 120))
    im = im.filter(ImageFilter.GaussianBlur(6*s)); d = ImageDraw.Draw(im)
    # degradado vertical en la cara
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).text((30*s, 10*s), txt, font=f, fill=255)
    top = np.array(color, float); bot = top*0.65
    g = np.linspace(0, 1, h)[:, None, None]; grad = (top*(1-g)+bot*g).repeat(w, 1).astype(np.uint8)
    cara = Image.fromarray(np.dstack([grad, np.array(mask)]), "RGBA")
    im.alpha_composite(cara)
    return np.array(im)

def palabra_linea(txt, cfg, W, italica=False):
    s = W / 1080; f = fuente("italica" if italica else "sans", int(58*s if italica else 44*s), cfg)
    w, h = int(f.getlength(txt)+40*s), int(f.size*1.6)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((20*s, 8*s), txt, font=f, fill=(255, 255, 255), stroke_width=max(2, int(3*s)), stroke_fill=(0, 0, 0, 160))
    return np.array(im)

def pegar(fr, rgba, cx, cy, alpha=1.0, escala=1.0):
    if escala != 1.0:
        rgba = cv2.resize(rgba, None, fx=escala, fy=escala, interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]; x0, y0 = int(cx-w/2), int(cy-h/2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(fr.shape[1], x0+w), min(fr.shape[0], y0+h)
    if X1 <= X0 or Y1 <= Y0: return
    src = rgba[Y0-y0:Y1-y0, X0-x0:X1-x0]
    a = src[..., 3:4].astype(np.float32)/255*alpha
    roi = fr[Y0:Y1, X0:X1]
    roi[:] = (roi*(1-a) + src[..., [2, 1, 0]]*a).astype(np.uint8)

def subtitulos_auto(voz, cfg):
    from faster_whisper import WhisperModel
    import soundfile as sf
    tmp = tempfile.mktemp(suffix=".wav"); ff("-i", voz, "-ac", "1", "-ar", "16000", tmp)
    a, _ = sf.read(tmp, dtype="float32")
    m = WhisperModel(cfg.get("whisper_modelo", "small"), device="cpu", compute_type="int8")
    segs, _ = m.transcribe(a, language=cfg.get("idioma", "es"), word_timestamps=True)
    pal = [(w.start, w.end, w.word.strip()) for sg in segs for w in sg.words]
    claves = {c.lower() for c in cfg.get("palabras_clave", [])}
    grupos, cur = [], []
    for p in pal:
        cur.append(p)
        if len(cur) >= 4 or p[2][-1:] in ".,?!": grupos.append(cur); cur = []
    if cur: grupos.append(cur)
    out = []
    for gi, g in enumerate(grupos):
        limpio = lambda t: t.strip(".,?!¿¡").lower()
        idx = next((i for i, p in enumerate(g) if limpio(p[2]) in claves), max(range(len(g)), key=lambda i: len(g[i][2])))
        out.append({"inicio": g[0][0], "fin": g[-1][1] + 0.15, "linea": " ".join(p[2] for p in g[:idx]) or None,
                    "clave": g[idx][2].strip(".,?!¿¡"), "resto": " ".join(p[2] for p in g[idx+1:]) or None})
    return out

# ---------------- transiciones ----------------
def zoom_blur(fr, k):
    if k <= 0.01: return fr
    H, W = fr.shape[:2]; acc = fr.astype(np.float32); n = 7
    for i in range(1, n):
        z = 1 + k*0.35*i/n; M = cv2.getRotationMatrix2D((W/2, H/2), 0, z)
        acc += cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc/n).astype(np.uint8)
def whip_blur(fr, k, dirx=1):
    if k <= 0.01: return fr
    H, W = fr.shape[:2]; L = int(1 + k*W*0.18) | 1
    ker = np.zeros((1, L), np.float32); ker[0, :] = 1/L
    out = cv2.filter2D(fr, -1, ker)
    M = np.float32([[1, 0, dirx*k*W*0.25], [0, 1, 0]])
    return cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def spin_blur(fr, k):
    if k <= 0.01: return fr
    H, W = fr.shape[:2]; acc = np.zeros_like(fr, np.float32); n = 8
    for i in range(n):
        M = cv2.getRotationMatrix2D((W/2, H/2), k*40*(i/n-0.5) + k*60, 1 + k*0.25)
        acc += cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc/n).astype(np.uint8)
EFECTOS = {"zoom": zoom_blur, "whip": whip_blur, "spin": spin_blur}

# ---------------- principal ----------------
def main(ruta):
    cfg = json.load(open(ruta, encoding="utf-8")); base = os.path.dirname(os.path.abspath(ruta))
    P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    W, H = cfg.get("resolucion", [1080, 1920]); FPS = cfg.get("fps", 30)
    tmpd = tempfile.mkdtemp(prefix="reel_")
    tomas = cfg["tomas"]; t0 = 0; tl = []
    for i, tm in enumerate(tomas):
        src = P(tm["archivo"]); ini = tm.get("inicio", 0); vel = tm.get("velocidad", 1.0)
        d_src = min(tm.get("duracion", 1e9), dur(src) - ini)  # segundos de la toma original
        dout = d_src / vel
        vf = (f"trim={ini}:{ini+d_src},setpts=(PTS-STARTPTS)/{vel},scale={W}:{H}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H},fps={FPS},eq=contrast={cfg.get('contraste',1.05)}:saturation={cfg.get('saturacion',1.12)},"
              f"tpad=stop_mode=clone:stop_duration=1,trim=0:{dout}")
        ff("-i", src, "-vf", vf, "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", f"{tmpd}/v{i}.mp4")
        if tm.get("audio"):
            ff("-i", src, "-af", f"atrim={ini}:{ini+d_src},asetpts=PTS-STARTPTS,atempo={vel}" if vel != 1 else f"atrim={ini}:{ini+d_src},asetpts=PTS-STARTPTS",
               "-ar", "48000", "-ac", "2", f"{tmpd}/a{i}.wav")
        tl.append((t0, t0+dout)); t0 += dout
    total = t0
    print(f"Duración total: {total:.2f}s")
    # subtítulos
    subs = cfg.get("subtitulos", [])
    if subs == "auto":
        subs = subtitulos_auto(P(cfg["voz"]), cfg) if cfg.get("voz") else []
    cache = {}
    def img(clave, fn):
        if clave not in cache: cache[clave] = fn()
        return cache[clave]
    graf = capa_graficos(cfg, W, H)
    ycap = cfg.get("altura_subtitulos", 0.52) * H
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", f"{tmpd}/video.mp4"], stdin=subprocess.PIPE)
    TR = cfg.get("duracion_transicion", 0.22)
    for i, tm in enumerate(tomas):
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{tmpd}/v{i}.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        a, b = tl[i]; n = int(round(b*FPS)) - int(round(a*FPS))
        efe_in = tomas[i-1].get("transicion", "corte") if i > 0 else "corte"
        efe_out = tm.get("transicion", "corte") if i < len(tomas)-1 else "corte"
        for k in range(n):
            raw = dec.stdout.read(W*H*3)
            if len(raw) < W*H*3: break
            fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy(); t = a + k/FPS
            if efe_out in EFECTOS and b - t < TR: fr = EFECTOS[efe_out](fr, (1 - (b-t)/TR))
            if efe_in in EFECTOS and t - a < TR: fr = EFECTOS[efe_in](fr, (1 - (t-a)/TR))
            for si, sb in enumerate(subs):
                if sb["inicio"] <= t < sb["fin"]:
                    u = min(1, (t - sb["inicio"])/0.18); v = min(1, (sb["fin"]-t)/0.12)
                    color = PALETA[si % 4]
                    big = img(("g", si), lambda: palabra_grande(sb["clave"], cfg, W, color))
                    pegar(fr, big, W/2, ycap, alpha=u*v, escala=0.85+0.15*u)
                    if sb.get("linea"):
                        ln = img(("l", si), lambda: palabra_linea(sb["linea"], cfg, W))
                        pegar(fr, ln, W/2, ycap - big.shape[0]*0.55, alpha=u*v)
                    if sb.get("resto"):
                        rs = img(("r", si), lambda: palabra_linea(sb["resto"], cfg, W, italica=True))
                        pegar(fr, rs, W/2, ycap + big.shape[0]*0.55, alpha=u*v)
            pegar(fr, graf, W/2, H/2)
            enc.stdin.write(fr.tobytes())
        dec.stdout.close(); dec.wait()
    enc.stdin.close(); enc.wait()
    # audio
    ins, filtros, mix = [], [], []
    for i, tm in enumerate(tomas):
        if tm.get("audio"):
            ins += ["-i", f"{tmpd}/a{i}.wav"]; j = len(ins)//2 - 1
            filtros.append(f"[{j}:a]volume={tm.get('volumen',1.0)},adelay={int(tl[i][0]*1000)}:all=1[c{j}]"); mix.append(f"[c{j}]")
    if cfg.get("voz"):
        ins += ["-i", P(cfg["voz"])]; j = len(ins)//2 - 1
        filtros.append(f"[{j}:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:makeup=2,adelay={int(cfg.get('voz_inicio',0)*1000)}:all=1,asplit=2[vz{j}][sc]"); mix.append(f"[vz{j}]")
    if cfg.get("musica"):
        ins += ["-stream_loop", "-1", "-i", P(cfg["musica"])]; j = sum(1 for x in ins if x == "-i") - 1
        vol = cfg.get("musica_volumen", 0.35)
        if cfg.get("voz"):
            filtros.append(f"[{j}:a]volume={vol}[mu0];[mu0][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[mu]")
        else:
            filtros.append(f"[{j}:a]volume={vol}[mu]")
        mix.append("[mu]")
    elif cfg.get("voz"):
        filtros.append("[sc]anullsink")
    salida = P(cfg.get("salida", "reel.mp4"))
    if mix:
        fc = ";".join(filtros + [f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,atrim=0:{total},afade=t=out:st={max(0,total-1)}:d=1,loudnorm=I=-14:TP=-1.5[aout]"])
        ff("-i", f"{tmpd}/video.mp4", *ins, "-filter_complex", _shift(fc), "-map", "0:v", "-map", "[aout]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(total), "-movflags", "+faststart", salida)
    else:
        ff("-i", f"{tmpd}/video.mp4", "-c", "copy", "-movflags", "+faststart", salida)
    print("Listo:", salida)

def _shift(fc):
    # las entradas de audio empiezan en el índice 1 (el 0 es el video)
    import re
    return re.sub(r"\[(\d+):a\]", lambda m: f"[{int(m.group(1))+1}:a]", fc)

if __name__ == "__main__":
    main(sys.argv[1])
