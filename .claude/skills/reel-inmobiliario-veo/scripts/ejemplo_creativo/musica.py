# Música original procedural: pop corporativo 120 BPM, La mayor (vi-IV-I-V)
import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt
SR=44100; BPM=120; B=60/BPM; DUR=39.0
N=int(SR*DUR); t=np.arange(N)/SR
mix=np.zeros((N,2))
def add(sig,start,pan=0.0,g=1.0):
    i=int(start*SR); j=min(N,i+len(sig))
    if j<=i: return
    s=sig[:j-i]*g; l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4)
    mix[i:j,0]+=s*l*1.414; mix[i:j,1]+=s*r*1.414
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
rng=np.random.default_rng(7)
def nt(n): return 440*2**((n-69)/12)
# acordes (midi): F#m, D, A, E
CH=[[54,57,61],[50,54,57],[57,61,64],[52,56,59]]; ROOT=[42,38,45,40]
def chord_at(tt): return int(tt//(4*B))%4
# ---- instrumentos
def kick():
    d=0.45; tt=np.arange(int(SR*d))/SR; f=45+110*np.exp(-tt*28)
    ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)*np.exp(-tt*7)+0.3*np.exp(-tt*300)*rng.standard_normal(len(tt))*0.3)
def clap():
    d=0.25; n=int(SR*d); x=rng.standard_normal(n); env=np.zeros(n); tt=np.arange(n)/SR
    for o in (0,0.011,0.022): env+=np.where(tt>=o,np.exp(-(tt-o)*60),0)
    env+=np.where(tt>=0.03,np.exp(-(tt-0.03)*14),0)*0.6
    return bp(x,900,3500)*env*0.9
def hat(open_=False):
    d=0.25 if open_ else 0.06; n=int(SR*d); tt=np.arange(n)/SR
    return hp(rng.standard_normal(n),7000)*np.exp(-tt*(12 if open_ else 70))*0.5
def pluck(m,d=0.35):
    n=int(SR*d); tt=np.arange(n)/SR; f=nt(m)
    s=np.sin(2*np.pi*f*tt)+0.45*np.sin(4*np.pi*f*tt)+0.2*np.sin(6*np.pi*f*tt)
    return s*np.exp(-tt*9)*np.minimum(1,tt*400)
def saw(f,n):
    tt=np.arange(n)/SR; s=np.zeros(n)
    for h in range(1,10): s+=np.sin(2*np.pi*f*h*tt)/h
    return s
# ---- secciones
INTRO_END=6.0; END_CARD=34.2; STOP=36.5
beats=np.arange(0,STOP,B)
kick_env=np.ones(N)
for bt in beats:
    bar_beat=int(round(bt/B))%4
    full = INTRO_END<=bt<END_CARD+0.01
    if full or (bt>=2.0 and bt<INTRO_END and bar_beat in (0,2)) or (END_CARD<=bt<STOP and bar_beat in (0,2)):
        add(kick(),bt,0,0.95)
        i=int(bt*SR); m=min(N,i+int(0.35*SR)); seg=np.arange(m-i)/SR
        kick_env[i:m]=np.minimum(kick_env[i:m],1-0.65*np.exp(-seg/0.11))
    if full and bar_beat in (1,3): add(clap(),bt,0.05,0.55)
    if full:
        add(hat(),bt+B/2,0.3,0.55); add(hat(),bt+B/4,-0.3,0.25); add(hat(),bt+3*B/4,-0.3,0.25)
        if bar_beat==3: add(hat(True),bt+B/2,0.2,0.3)
# bajo (corcheas) y sub
for k in range(int(STOP/(B/2))):
    st=k*B/2
    if st<INTRO_END-2*B and st<2.0: continue
    m=ROOT[chord_at(st)]; n=int(SR*B/2*0.9); tt=np.arange(n)/SR
    s=np.tanh(1.5*(np.sin(2*np.pi*nt(m)*tt)+0.3*np.sin(4*np.pi*nt(m)*tt)))*np.exp(-tt*3)*np.minimum(1,tt*200)
    add(s,st,0,0.42 if st>=INTRO_END else 0.25)
# pad
for bar in range(int(DUR/(4*B))+1):
    st=bar*4*B
    if st>=STOP+2: break
    n=int(SR*4*B*1.05); tt=np.arange(n)/SR; s=np.zeros(n)
    for m in CH[bar%4]:
        for det in (-0.0018,0.0018): s+=saw(nt(m)*(1+det),n)
    s=lp(s,1800 if st>=INTRO_END else 900)*np.minimum(1,tt/0.3)*np.minimum(1,(n/SR-tt)/0.3)
    add(s,st,0,0.05)
# arpegio pluck en semicorcheas con eco
arp=np.zeros(N)
for k in range(int(END_CARD/(B/4))):
    st=k*B/4; c=CH[chord_at(st)]; pat=[0,1,2,1,2,0,1,2]
    m=c[pat[k%8]]+12+(12 if (k%16)>=12 else 0)
    p=pluck(m)*(0.6 if st<INTRO_END else 0.8)
    i=int(st*SR); j=min(N,i+len(p)); arp[i:j]+=p[:j-i]
d=int(0.375*SR); echo=arp.copy()
for r in range(1,4): echo[d*r:]+=arp[:-d*r]*(0.35**r)
mix[:,0]+=echo*0.13; mix[:,1]+=np.roll(echo,int(0.012*SR))*0.13
# aplicar sidechain a todo menos kick/clap: aproximación aplicando envolvente global suave
mix*=(0.55+0.45*kick_env)[:,None]
# FX: risers, impactos, whooshes
CUTS=[float(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else [6.0,13.5,21.5,29.5]
def riser(d=1.0):
    n=int(SR*d); tt=np.arange(n)/SR; x=rng.standard_normal(n); out=np.zeros(n); blk=2048
    for i in range(0,n,blk):
        f=600+6000*(i/n)**2; out[i:i+blk]=bp(x[i:i+blk],f*0.8,min(f*1.3,20000))
    return out*(tt/d)**2*0.6
def impact():
    n=int(SR*1.6); tt=np.arange(n)/SR
    return np.sin(2*np.pi*(48+30*np.exp(-tt*8))*tt)*np.exp(-tt*2.5)*0.9+lp(rng.standard_normal(n),2500)*np.exp(-tt*4)*0.25
def whoosh(d=0.5):
    n=int(SR*d); tt=np.arange(n)/SR; x=rng.standard_normal(n); out=np.zeros(n); blk=1024
    for i in range(0,n,blk):
        u=i/n; f=300+3000*np.sin(np.pi*u); out[i:i+blk]=bp(x[i:i+blk],f*0.7,f*1.4)
    return out*np.sin(np.pi*tt/d)**2*0.7
for c in CUTS:
    add(riser(0.9),c-0.9,0,0.35); add(whoosh(0.5),c-0.25,-0.2,0.5)
add(impact(),INTRO_END,0,0.7); add(impact(),END_CARD,0,0.8); add(impact(),0.0,0,0.5)
# final
fade=np.ones(N); fs=int((STOP+0.3)*SR); fade[fs:]=np.exp(-np.arange(N-fs)/SR*1.6); mix*=fade[:,None]
mix/=np.abs(mix).max()*1.05
sf.write(sys.argv[1],mix.astype(np.float32),SR)
print("ok",DUR)
