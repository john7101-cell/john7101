import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, spring, interpolate, Sequence, Easing} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Montserrat';
import {loadFont as loadSerif} from '@remotion/google-fonts/PlayfairDisplay';
const {fontFamily: sans} = loadFont('normal', {weights: ['600','800','900']});
const {fontFamily: serif} = loadSerif('italic', {weights: ['700']});
const GOLD = '#FFC94A';
const ROSE = '#FF7FA8';
const KEY = new Set(['dios','dios.','dios,','altar','altar,','altar.','identidad','identidad,','voluntad','voluntad.','propósito','gracias','ídolos','señor,','señor.','corazón.','abundancia,','paz','2027,','2027.','grande','corazones','propósito','sabias','seguras','libres','solidaria','link','10','mil','pesos','2027','ti.','gratis','grupal','meses','terapéutico.','fortaleza.','secreto','pagar']);
type Wd = [number, number, string];
const mkGroups = (W: Wd[]) => {const groups: Wd[][] = []; let g: Wd[] = []; for (const w of W) {g.push(w); if (g.length === 3 || /[.,!?]$/.test(w[2])) {groups.push(g); g = [];}} if (g.length) groups.push(g); return groups;};

const Captions: React.FC<{words: Wd[]}> = ({words}) => {
  const groups = React.useMemo(() => mkGroups(words), [words]);
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  const gi = groups.findIndex((g, i) => t >= g[0][0] - 0.05 && t < Math.min((groups[i+1]?.[0][0] ?? 999), g[g.length-1][1] + 0.7));
  if (gi < 0) return null;
  const g = groups[gi];
  const inF = (t - g[0][0] + 0.05) * fps;
  const pop = spring({frame: inF, fps, config: {damping: 12, stiffness: 180}});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 150}}>
      <div style={{display: 'flex', gap: 18, rowGap: 8, flexWrap: 'wrap', justifyContent: 'center', maxWidth: 640,
        transform: `translateY(${(1-pop)*40}px) scale(${0.85+0.15*pop})`, opacity: pop}}>
        {g.map((w, i) => {
          const active = t >= w[0] && t < (g[i+1]?.[0] ?? 999);
          const past = t >= w[0];
          const key = KEY.has(w[2].toLowerCase());
          const s = spring({frame: (t - w[0]) * fps, fps, config: {damping: 9, stiffness: 220}});
          const sc = active ? 1 + 0.1 * s : 1;
          return (
            <span key={i} style={{fontFamily: sans, fontWeight: 900, fontSize: 50, textTransform: 'uppercase', letterSpacing: -1,
              color: past ? (key ? GOLD : '#fff') : 'rgba(255,255,255,0.75)',
              transform: `scale(${sc}) rotate(${active ? (1-s)*-6 : 0}deg)`, display: 'inline-block',
              padding: '2px 12px', borderRadius: 14,
              background: active ? (key ? 'rgba(255,127,168,0.9)' : 'rgba(0,0,0,0.55)') : 'transparent',
              textShadow: '0 4px 14px rgba(0,0,0,0.9), 0 0 2px #000', WebkitTextStroke: '1.5px rgba(0,0,0,0.6)'}}>
              {w[2].replace(/[.,]$/, '')}
            </span>);
        })}
      </div>
    </AbsoluteFill>);
};

// 3D title card
const Card3D: React.FC<{title: React.ReactNode; sub?: React.ReactNode; dur: number; y?: number; size?: number; color?: string}> = ({title, sub, dur, y = 690, size = 64, color = '#fff'}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const inS = spring({frame: f, fps, config: {damping: 14, stiffness: 110}});
  const out = interpolate(f, [dur - 12, dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic)});
  const subS = spring({frame: f - 8, fps, config: {damping: 16}});
  const float = Math.sin(f / 18) * 4;
  const shine = interpolate(f % 75, [0, 40], [-120, 220], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{perspective: 900, alignItems: 'center', paddingTop: y}}>
      <div style={{transformStyle: 'preserve-3d',
        transform: `translateY(${float}px) rotateX(${(1-inS)*70 + out*-80}deg) rotateY(${(1-inS)*-35 + Math.sin(f/30)*5}deg) translateZ(${(1-inS)*-300}px)`,
        opacity: Math.min(inS*1.4, 1) * (1 - out), textAlign: 'center',
        padding: '18px 34px', borderRadius: 26,
        background: 'linear-gradient(135deg, rgba(40,10,30,0.72), rgba(20,10,40,0.55))',
        border: '2px solid rgba(255,201,74,0.6)', boxShadow: '0 25px 60px rgba(0,0,0,0.55), 0 0 40px rgba(255,127,168,0.35)',
        backdropFilter: 'blur(6px)', maxWidth: 650, position: 'relative', overflow: 'hidden'}}>
        <div style={{fontFamily: sans, fontWeight: 900, fontSize: size, lineHeight: 1.05, color, letterSpacing: 1,
          textShadow: '0 6px 20px rgba(0,0,0,0.6)', transform: 'translateZ(40px)'}}>{title}</div>
        {sub && <div style={{fontFamily: serif, fontStyle: 'italic', fontWeight: 700, fontSize: 30, color: GOLD, marginTop: 10,
          opacity: subS, transform: `translateY(${(1-subS)*20}px)`}}>{sub}</div>}
        <div style={{position: 'absolute', top: 0, bottom: 0, width: 80, left: `${shine}%`, transform: 'skewX(-20deg)',
          background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.35), transparent)'}}/>
      </div>
    </AbsoluteFill>);
};

const Hearts: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, 15, dur - 15, dur], [0, 1, 1, 0], {extrapolateRight: 'clamp'});
  return (<AbsoluteFill style={{opacity: op, pointerEvents: 'none'}}>
    {Array.from({length: 14}).map((_, i) => {
      const x = (i * 97) % 700; const sp = 1.2 + (i % 4) * 0.5; const yy = 1300 - ((f * sp + i * 140) % 1500);
      return <div key={i} style={{position: 'absolute', left: x, top: yy, fontSize: 26 + (i % 3) * 14, opacity: 0.55,
        transform: `rotate(${Math.sin((f + i*20)/20)*20}deg)`, filter: 'blur(0.5px)', color: ROSE}}>♥</div>;
    })}
  </AbsoluteFill>);
};

const Flip2027: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const flip = spring({frame: f - 75, fps, config: {damping: 12}});
  return (<Card3D dur={dur} title={<span style={{display: 'inline-block', transform: `rotateX(${flip*360}deg)`}}>
    {flip < 0.5 ? 'ADIÓS 2026' : <span style={{color: GOLD}}>HOLA 2027 ✦</span>}</span>} sub="cerramos con propósito"/>);
};

const Price: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [5, 45], [0, 10000], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}));
  return <Card3D dur={dur} size={84} color={GOLD} title={`$${n.toLocaleString('es-CO')}`} sub="aporta desde solamente"/>;
};

const CTA: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 10}});
  const pulse = 1 + Math.sin(f / 5) * 0.05;
  const op = interpolate(f, [dur - 10, dur], [1, 0], {extrapolateLeft: 'clamp'});
  return (<AbsoluteFill style={{alignItems: 'center', paddingTop: 140, opacity: op, perspective: 800}}>
    <div style={{transform: `scale(${s * pulse}) rotateY(${(1-s)*90}deg)`, fontFamily: sans, fontWeight: 900, fontSize: 52, color: '#2a0a1a',
      background: `linear-gradient(90deg, ${GOLD}, ${ROSE})`, padding: '22px 44px', borderRadius: 999,
      boxShadow: `0 0 ${30 + Math.sin(f/5)*15}px ${ROSE}, 0 20px 40px rgba(0,0,0,0.5)`}}>ACCEDE AL LINK</div>
    <div style={{fontSize: 70, color: '#fff', marginTop: 10, transform: `translateY(${Math.abs(Math.sin(f/6))*-18}px)`, textShadow: '0 4px 12px #000'}}>⬇</div>
    <div style={{fontFamily: serif, fontStyle: 'italic', fontWeight: 700, fontSize: 30, color: '#fff', textShadow: '0 3px 10px #000'}}>Venta Solidaria · Mujer de Fortaleza</div>
  </AbsoluteFill>);
};

const Confetti: React.FC = () => {
  const f = useCurrentFrame();
  return (<AbsoluteFill>{Array.from({length: 60}).map((_, i) => {
    const x = (i * 53) % 720; const yy = -50 + f * (6 + (i % 5) * 2) - (i % 7) * 60;
    const c = [GOLD, ROSE, '#fff', '#9BE7FF'][i % 4];
    return <div key={i} style={{position: 'absolute', left: x + Math.sin((f + i) / 8) * 20, top: yy, width: 12, height: 20, background: c,
      transform: `rotate(${f * (5 + i % 6)}deg) rotateY(${f * 9}deg)`, borderRadius: 3}}/>;
  })}</AbsoluteFill>);
};

const Flash: React.FC = () => {const f = useCurrentFrame(); return <AbsoluteFill style={{background: '#fff', opacity: interpolate(f, [0, 10], [0.55, 0], {extrapolateRight: 'clamp'})}}/>;};

const S = (a: number, b: number, el: (d: number) => React.ReactNode) => {
  const from = Math.round(a * 30), d = Math.round((b - a) * 30);
  return <Sequence from={from} durationInFrames={d}>{el(d)}</Sequence>;
};

const rich = (t: string) => t.split('|').map((line, i) => (
  <div key={i}>{line.split(/(\*[^*]+\*)/).map((p, j) => p.startsWith('*') ? <span key={j} style={{color: GOLD}}>{p.slice(1, -1)}</span> : <span key={j}>{p}</span>)}</div>));

const Steps: React.FC<{dur: number; items: [number, string][]; start: number}> = ({dur, items, start}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const out = interpolate(f, [dur - 12, dur], [1, 0], {extrapolateLeft: 'clamp'});
  const n = items.filter(([tt]) => tt - start <= f / fps).length - 1;
  return (<AbsoluteFill style={{alignItems: 'center', paddingTop: 640, perspective: 900, opacity: out}}>
    {items.map(([t, label], i) => {
      const s = spring({frame: f - (t - start) * fps, fps, config: {damping: 13}});
      const active = i === n;
      return (<div key={i} style={{display: 'flex', alignItems: 'center', gap: 16, margin: '8px 0', opacity: s,
        transform: `rotateY(${(1 - s) * 80}deg) translateX(${(1 - s) * -60}px) scale(${active ? 1.06 : 0.96})`,
        background: active ? `linear-gradient(90deg, ${GOLD}, ${ROSE})` : 'rgba(30,8,24,0.72)', color: active ? '#2a0a1a' : '#fff',
        border: '2px solid rgba(255,201,74,0.6)', borderRadius: 22, padding: '12px 26px', minWidth: 470,
        boxShadow: active ? `0 0 30px ${ROSE}` : '0 10px 30px rgba(0,0,0,0.5)', fontFamily: sans, fontWeight: 900, fontSize: 36}}>
        <span style={{fontSize: 44, width: 50, textAlign: 'center'}}>{i + 1}</span>{label}</div>);
    })}
  </AbsoluteFill>);
};

const Tail: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 10}});
  return (<AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'flex-end', padding: '0 30px 120px 0'}}>
    <div style={{transform: `scale(${s}) translateX(${Math.sin(f / 5) * 8}px)`, fontFamily: sans, fontWeight: 900, fontSize: 34, color: '#2a0a1a',
      background: `linear-gradient(90deg, ${GOLD}, ${ROSE})`, padding: '14px 28px', borderRadius: 999, boxShadow: `0 0 25px ${ROSE}`}}>{text}</div>
  </AbsoluteFill>);
};

export const Main: React.FC<any> = ({words, cards, fx, tail, confetti, src}) => {
  const f = useCurrentFrame(); const {durationInFrames, fps} = useVideoConfig();
  const D = durationInFrames / fps;
  return (<AbsoluteFill style={{background: '#000'}}>
    <OffthreadVideo src={staticFile(src)}/>
    <div style={{position: 'absolute', top: 0, left: 0, height: 6, width: `${(f / durationInFrames) * 100}%`, background: `linear-gradient(90deg, ${ROSE}, ${GOLD})`}}/>
    {S(0, 0.4, () => <Flash/>)}
    {S(fx[0], fx[0] + 0.4, () => <Flash/>)}
    {S(fx[0], fx[1], (d) => <Hearts dur={d}/>)}
    {S(fx[1], fx[1] + 0.4, () => <Flash/>)}
    {cards.map((c: any, i: number) => <React.Fragment key={i}>{c.type === 'steps'
      ? S(c.a, c.b, (d) => <Steps dur={d} items={c.sub} start={c.a}/>)
      : S(c.a, c.b, (d) => <Card3D dur={d} size={c.size} title={rich(c.title)} sub={c.sub || undefined}/>)}</React.Fragment>)}
    {confetti != null && S(confetti, D, () => <Confetti/>)}
    {tail && S(D - 3, D, () => <Tail text={tail}/>)}
    <Captions words={words}/>
  </AbsoluteFill>);
};
