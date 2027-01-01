import json,sys,subprocess
from cfg import CFG
i=int(sys.argv[1]);c=CFG[i];d=f'h{i}'
W=json.load(open(f'{d}/w.json'))
W=[w for w in W if w[0]<c['end']]
# keep intervals: speech with pads; shrink long gaps
G=c.get('gap',0.28)
keep=[[max(0,W[0][0]-0.25),None]]
for k in range(len(W)-1):
    gap=W[k+1][0]-W[k][1]
    if gap>G:
        keep[-1][1]=W[k][1]+G/2; keep.append([W[k+1][0]-G/2,None])
keep[-1][1]=min(c['end']+0.35,W[-1][1]+0.5)
# ensure max length by tightening gap if needed
tot=sum(b-a for a,b in keep)
print(i,'len',round(tot,2))
def remap(t):
    acc=0
    for a,b in keep:
        if t<a: return acc
        if t<=b: return acc+t-a
        acc+=b-a
    return acc
fix=c['fix']
words=[[round(remap(a),3),round(remap(b),3),fix.get(t,t)] for a,b,t in W]
cards=[]
for cd in c['cards']:
    a,b,typ,ti,sub,size=cd
    if typ=='steps': sub=[[round(remap(x),3),y] for x,y in sub]
    cards.append(dict(a=round(remap(a),3),b=round(remap(b),3),type=typ,title=ti,sub=sub,size=size))
fx=[remap(c['fx'][0]),remap(c['fx'][1])]
props=dict(words=words,cards=cards,fx=fx,dur=round(tot,3),tail=c.get('tail'),confetti=remap(c['confetti']) if 'confetti' in c else None)
json.dump(props,open(f'{d}/props.json','w'),ensure_ascii=False)
sel='+'.join(f'between(t,{a:.3f},{b:.3f})' for a,b in keep)
A,B=fx
Gx=f"min(max((t-{A}+0.3)/0.3,0),1)*min(max(({B}+0.3-t)/0.3,0),1)"
EN=f"enable='between(t,{A:.2f},{B:.2f})'"
segs=[(0,3.5,1.10),(A,B,1.35)]+[(x['a'],x['b'],1.16) for x in cards[1::2] if x['b']-x['a']>3 and not (x['a']<B and x['b']>A)]
z="1.04+0.0005*t"+''.join(f"+if(between(t,{a:.2f},{b:.2f}),({p}-1)*min(min((t-{a:.2f})/0.5,1),min(({b:.2f}-t)/0.5,1)),0)" for a,b,p in segs)
fc=(f"[0:v]select='{sel}',setpts=N/30/TB,fps=30,scale=w='trunc(720*({z})/2)*2':h='trunc(1280*({z})/2)*2':eval=frame:flags=bicubic,"
 f"crop=720:1280:x='(iw-720)/2+4*sin(t*0.7)':y='(ih-1280)*0.03',eq=contrast=1.04:saturation=1.05,"
 f"eq=brightness=-0.07:gamma=0.78:saturation=0.9:contrast=1.08:{EN},colorbalance=rs=0.04:bs=-0.03:rh=0.03:bh=-0.05:{EN},"
 f"curves=all='0/0 0.3/0.2 0.7/0.58 1/0.9':{EN},vignette=angle=PI/3.2:{EN},noise=alls=6:allf=t:{EN},format=yuv420p[v];"
 f"[0:a]aselect='{sel}',asetpts=N/SR/TB,highpass=f=80,acompressor=threshold=-20dB:ratio=3:makeup=2,asplit[d][w];"
 f"[w]aecho=0.85:0.8:70|140:0.32|0.18,volume='{Gx}':eval=frame[we];[d]volume='1-{Gx}':eval=frame[de];"
 f"[de][we]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
open(f'{d}/fc.txt','w').write(fc)
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{d}/src.mp4','-filter_complex_script',f'{d}/fc.txt','-map','[v]','-map','[a]','-t',str(tot),'-c:v','libx264','-preset','fast','-crf','17','-c:a','aac','-b:a','192k',f'{d}/base.mp4'],check=True)
print('ok',i)
