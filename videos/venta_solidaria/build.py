import json
W=json.load(open('w.json'))
def ts(t):
    t=max(0,t);h=int(t//3600);m=int(t%3600//60);s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"
KEY={'solidaria','gratis','10.000','Dios','link','desatadas','ayuda','corazones','propósito','costo','libres','sabias','seguras','2027','faltó'}
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DejaVu Sans,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,4,3,2,40,40,260,1
Style: Title,DejaVu Serif,64,&H00FFFFFF,&H00FFFFFF,&H00202020,&H80000000,1,0,0,0,100,100,2,0,1,3,4,5,20,20,0,1
Style: Small,DejaVu Sans,34,&H0060D8FF,&H0060D8FF,&H00000000,&H80000000,1,0,0,0,100,100,4,0,1,2,2,5,20,20,0,1
Style: Box,DejaVu Sans,10,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
E=[]
def ev(a,b,txt,st='Sub',layer=0): E.append(f"Dialogue: {layer},{ts(a)},{ts(b)},{st},,0,0,0,,{txt}")
# captions: groups of 3 words, active word highlighted + pop
groups=[];g=[]
for w in W:
    g.append(w)
    if len(g)==3 or w[2][-1:] in '.,': groups.append(g);g=[]
if g: groups.append(g)
GOLD='&H0040C8FF&'
for gi,g in enumerate(groups):
    gend=groups[gi+1][0][0] if gi+1<len(groups) else g[-1][1]+0.6
    gend=min(gend,g[-1][1]+0.8)
    for i,w in enumerate(g):
        a=w[0]; b=g[i+1][0] if i+1<len(g) else gend
        parts=[]
        for j,x in enumerate(g):
            word=x[2].upper()
            key=x[2].strip('.,').lower() in {k.lower() for k in KEY}
            if j==i:
                c=GOLD if key else '&H0000F0FF&'
                parts.append(r"{\c"+c+r"\fscx80\fscy80\t(0,90,\fscx118\fscy118)\t(90,180,\fscx108\fscy108)}"+word+r"{\r}")
            elif j<i: parts.append(("{\\c"+GOLD+"}" if key else "")+word+"{\\r}")
            else: parts.append(r"{\alpha&H60&}"+word+r"{\r}")
        intro=r"{\fad(60,0)\move(360,1040,360,1020,0,120)}" if i==0 else r"{\pos(360,1020)}"
        ev(a,b,intro+" ".join(parts))
# 3D motion titles
def title3d(a,b,txt,y,st='Title',extra=''):
    ev(a,b,r"{\an5\pos(360,%d)\fry90\frx20\fscx60\fscy60\t(0,450,0.6,\fry0\frx0\fscx100\fscy100)\t(%d,%d,\fry-90\alpha&HFF&)%s}%s"%(y,int((b-a)*1000)-350,int((b-a)*1000),extra,txt),st,5)
def flash(t): ev(t,t+0.35,r"{\an7\pos(0,0)\p1\1c&HFFFFFF&\alpha&H50&\t(0,350,\alpha&HFF&)}m 0 0 l 720 0 720 1280 0 1280{\p0}",'Box',9)
# intro
title3d(0.2,4.2,r"VENTA SOLIDARIA",150)
title3d(0.5,4.2,r"MUJER DE FORTALEZA SIN FRONTERAS",225,'Small')
ev(0.2,4.2,r"{\an5\pos(360,188)\p1\1c&H40C8FF&\fscx0\t(200,700,\fscx100)\t(3600,4000,\alpha&HFF&)}m -220 0 l 220 0 220 4 -220 4{\p0}",'Box',5)
flash(0.0)
# falto algo
flash(23.6)
title3d(23.9,27.6,r"{\c&H40C8FF&}PERO ME FALTÓ ALGO...",170)
title3d(26.0,31.8,r"MUJERES SIN ACCESO A UN PROCESO TERAPÉUTICO",240,'Small')
# 2026 -> 2027
title3d(32.0,35.5,r"ADIÓS 2026",170)
title3d(35.6,40.0,r"{\c&H40C8FF&}HOLA 2027 ✦",170)
flash(35.6)
# program
title3d(43.0,52.0,r"PROGRAMA GRUPAL",160)
title3d(43.4,52.0,r"{\c&H60FF90&}100% SIN COSTO PARA ELLAS",232,'Small')
# price
flash(50.6)
title3d(50.8,60.5,r"{\c&H40C8FF&\fs90}DESDE $10.000",165)
title3d(55.8,61.5,r"+ LIBRO «DESATADAS» GRATIS",250,'Small')
# CTA
flash(70.6)
ev(70.8,76.3,r"{\an5\pos(360,175)\fry90\t(0,400,\fry0)\t(500,900,\fscx112\fscy112)\t(900,1300,\fscx100\fscy100)\t(1300,1700,\fscx112\fscy112)\t(1700,2100,\fscx100\fscy100)\t(2100,2500,\fscx112\fscy112)\t(2500,2900,\fscx100\fscy100)}👉 INGRESA AL LINK",'Title',5)
ev(71.2,76.3,r"{\an5\pos(360,250)\fad(300,0)}VENTA SOLIDARIA · MUJER DE FORTALEZA",'Small',5)
open('subs.ass','w').write(H+"\n".join(E)+"\n")
# camera zoom expression: base slow push + smooth punch-ins (segments a,b,peak)
segs=[(0,4,1.12),(23.6,31.9,1.38),(35.6,40,1.15),(45.2,52.4,1.22),(52.4,60.5,1.12),(70.6,76.3,1.25)]
z="1.04+0.0006*t"
for a,b,p in segs:
    r=0.5
    e=f"if(between(t,{a},{b}),({p}-1)*min(min((t-{a})/{r},1),min(({b}-t)/{r},1)),0)"
    z+=f"+{e}"
open('z.txt','w').write(z)
