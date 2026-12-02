import React from 'react';
import {AbsoluteFill,Composition,registerRoot,useCurrentFrame} from 'remotion';
import paper from './画纸.json';

const {BG,GOLD,GOLD_L,CREAM,DIM,RED}=paper.colors;
const mid='#89764e', low='#544830', shade='#201d17';
const sat=x=>Math.min(1,Math.max(0,x));
const ease=x=>{let t=sat(x);return t*t*(3-2*t)};
const tween=(f,a,b)=>ease((f-a)/(b-a));
const wave=(f,a,b,c,d)=>tween(f,a,b)*(1-tween(f,c,d));
const range=n=>Array.from({length:n},(_,i)=>i);
const tr=(x,y,s=1)=>`translate(${x} ${y}) scale(${s})`;
function L({d,c=GOLD,w=2,o=1,fill='none',...p}){
 return <path d={d} fill={fill} stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" opacity={o} {...p}/>;
}
function E({x=0,y=0,rx,ry=rx,c=GOLD,w=2,fill='none',o=1,...p}){
 return <ellipse cx={x} cy={y} rx={rx} ry={ry} stroke={c} fill={fill} opacity={o} strokeWidth={w} {...p}/>;
}
function Spark({x,y,r=5,o=1}){
 return <g opacity={o}><circle cx={x} cy={y} r={r*6.5} fill="url(#glint)"/><circle cx={x} cy={y} r={r} fill={GOLD_L}/><circle cx={x-r*.2} cy={y-r*.2} r={r*.35} fill={CREAM}/></g>
}
function Contour({f,right=false,down=0,shake=0}){
 const col=right?CREAM:GOLD, light=right?'#a69e8b':'#9b8254';
 const answer=right?wave(f,735,740,775,779):wave(f,32,42,92,100);
 const mouth=answer*(2+3*Math.sin(f*.34));
 return <g transform={`scale(${right?-1:1} 1)`}>
 <L d="M-154 156Q-122 112-54 93Q-29 85-32 50M53 53Q43 82 65 106Q84 124 103 157" c={light} w={2.2}/>
 <g transform={`translate(${shake*8} 0) rotate(${down*8+shake*2.5} -28 75)`}>
 <L d="M-80 87Q-102 68-101 12Q-142-29-118-90Q-101-148-37-163Q26-179 67-130Q86-112 85-88Q82-70 95-50L111-30Q116-21 104-18L91-16Q88-6 93 1Q94 7 87 9Q91 17 85 21Q88 44 67 47Q45 49 29 36" c={col} w={3.2}/>
 <L d={right?"M-116-60Q-84-150-23-131Q44-112 76-135M-107-15Q-96-94-45-108Q-4-112 28-101":"M-115-24Q-92-16-83-51Q-70-76-56-87Q-12-102 12-132Q37-119 66-120"} c={light} w={2.5}/>
 {range(10).map(i=><L key={i} d={`M${-118+i*.8} ${-31-i*6}Q${-87+i} ${-145-i*1.6} ${-34+i*7} ${-150+i*.85}`} c={light} o={.34+i*.025} w={1.15}/>)}
 <L d="M-61 1Q-56-28-37-18Q-23-8-34 10Q-39 20-49 22M-50-5Q-43-13-38-6Q-37 0-44 5" c={light} w={2}/>
 {!right&&<><E x={-47} y={29} rx={4.1} fill={GOLD} w={1}/><L d="M-116-76q-47-26-48 11q-14 19 6 34q8 18 41 11M-155-58q9-12 25-8m-23 23q12-8 21-6" c={light} w={2}/></>}
 <L d={`M48 ${-71+down*3}q14 -8 29 -4`} c={col} w={2.7}/>
 <L d={`M52-56q12 ${-6+down*7} 25 -4`} c={col} w={2.6}/>
 <E x={69} y={-58+down*4} rx={2.9} ry={3.5} fill={col} c={col} w={1}/>
 <L d={`M75 3q8 ${mouth+2} 16 0M83-18l6 1`} c={col} w={2}/>
 <L d="M42 35Q59 53 70 49M-96 24Q-89 65-69 72" c={mid} w={1}/>
 </g></g>;
}
function Signal({f,x0,x1,y,amp=24,opacity=1,phase=0}){
 let pts=range(120).map(i=>{let u=i/119;let env=Math.sin(Math.PI*u)**2;return [x0+(x1-x0)*u,y+amp*env*(.72*Math.sin(u*17+phase-f*.043)+.28*Math.sin(u*34-f*.067))]});
 return <g opacity={opacity}><polyline points={pts.map(p=>p.join(',')).join(' ')} fill="none" stroke={GOLD} strokeWidth="2"/>{pts.filter((_,i)=>i%5===0).map(([x,y],i)=><circle key={i} cx={x} cy={y} r={i%3===0?2.2:1.3} fill={GOLD_L}/>)}</g>
}
function People({f}){
 const leftDown=tween(f,233,294)*(1-.72*tween(f,1030,1160));
 const shake=f>=824&&f<876?Math.sin((f-824)*.16)*Math.sin(Math.PI*(f-824)/52):0;
 const reply=wave(f,137,162,190,215);
 const q=wave(f,694,718,783,809);
 return <g>
 <g transform={tr(480,408,1.38)}><Contour f={f} down={leftDown} shake={shake}/></g>
 <g transform={tr(1125,408,1.38)}><Contour f={f} right/></g>
 <L d="M278 647Q480 641 621 642M985 642Q1103 643 1316 646" c={low} w={1.4}/>
 <Signal f={f} x0={638} x1={965} y={400} amp={14+reply*53+q*16} opacity={.84*(1-tween(f,817,875))}/>
 {reply>.01&&<Spark x={957-reply*144} y={397} r={4.2} o={reply}/>}
 {q>.01&&<Spark x={966-304*tween(f,715,785)} y={397} r={3.5} o={q}/>}
 </g>
}
function Eye({f}){
 const d=tween(f,236,295),cy=363+12*d;
 return <g transform={`translate(800 370) scale(${1+.04*tween(f,210,380)}) translate(-800 -370)`}>
 <L d="M445 292Q648 160 828 222Q992 272 1124 301" w={4} c={mid}/>
 {range(13).map(i=><L key={i} d={`M${472+i*29} ${282-47*Math.sin(i/12*Math.PI)}q30 -16 67 -15`} c={DIM} w={1.25} o={.67}/>)}
 <clipPath id="eyeSpace"><path d={`M434 392Q695 ${202+d*80} 875 ${288+d*42}Q1043 327 1161 399Q875 511 657 471Q520 446 434 392Z`}/></clipPath>
 <g clipPath="url(#eyeSpace)">
 <E x={804} y={cy} rx={105} c={GOLD_L} fill="#282317" w={3}/>
 {range(70).map(i=>{let a=i*Math.PI/35;const r=42+((i*13)%16);return <L key={i} d={`M${804+r*Math.cos(a)} ${cy+r*Math.sin(a)}L${804+(88+i%9)*Math.cos(a+.04)} ${cy+(88+i%9)*Math.sin(a+.04)}`} c={i%3?mid:GOLD} w={1.4}/>})}
 <E x={804} y={cy} rx={42} c={GOLD} fill={BG} w={1.8}/><Spark x={785} y={cy-21} r={6.5}/></g>
 <L d={`M434 392Q695 ${202+d*80} 875 ${288+d*42}Q1043 327 1161 399`} c={GOLD_L} w={4}/>
 <L d="M434 392Q520 446 657 471Q875 511 1161 399M510 460Q756 580 1014 477" w={2.2} c={mid}/>
 </g>
}
function Book({f}){
 const p=tween(f,384,503),a=wave(f,375,405,590,618);
 return <g opacity={a}>
 <g transform={`translate(805 485) scale(${.93+.14*p})`}>
 {range(17).map(i=>{let v=i/16;let h=(103+v*72)*( .84+.16*p);let w=270-v*75;return <g key={i}><L d={`M0 51Q${-86+v*12} ${-40-h} ${-w} ${-h+46}l-17 170Q-131 70 0 86`} c={i%4===0?GOLD:mid} w={i%4===0?2.15:1} fill={shade}/><L d={`M0 51Q${90+v*19} ${-h-44} ${w} ${-h+33}l18 166Q126 63 0 86`} c={i%4===0?GOLD:mid} w={1.6} fill={shade}/></g>})}
 {range(6).map(i=><L key={i} d={`M43 ${-39+i*15}q68 -72 122 -88`} c={mid} w={1.3}/>)}
 <L d="M-311 63Q-138 55 0 102Q162 48 310 60" w={4} c={GOLD_L}/></g>
 <g fontFamily="Georgia, serif"><text x="105" y="140" fill={GOLD_L} fontSize="74">1956</text><text x="110" y="182" fontFamily="Noto Serif SC,SimSun,serif" fontSize="22" fill={CREAM}>纽约 · 初版</text><path d="M108 203h83" stroke={mid}/><text textAnchor="end" x="1450" y="116" fontStyle="italic" fill={CREAM} fontSize="32">The Art of Loving</text><rect x="1467" y="93" width="23" height="26" rx="2" fill={RED}/><path d="M1472 101h13m-13 6h8m-8 5h13" fill="none" stroke="#edd2a2" strokeWidth="1.1"/></g>
 </g>
}
function Phone({f}){
 const t=tween(f,638,674),ang=t*180,sc=.115+Math.abs(Math.cos(ang*Math.PI/180))*.885,y=442-70*Math.sin(Math.PI*t);
 return <g><L d="M360 534q433-17 871 0" c={low} w={1.6}/>
 <g transform={`translate(800 ${y}) rotate(-11) scale(1 ${sc}) skewX(-12)`}>
 <rect x="-183" y="-90" width="366" height="177" rx="27" fill={shade} stroke={GOLD} strokeWidth="3.6"/>
 <rect x="-174" y="-82" width="348" height="160" rx="23" fill="none" stroke={mid} strokeWidth="1.8"/>
 {t<.5?<><L d="M-151 22Q-92 33-49-15T65-13Q112 20 148-11" c={GOLD_L} w={3}/><E x={-2} y={-66} rx={8} ry={2} fill={mid}/></>:<><rect x="-150" y="-61" width="55" height="37" rx="11" stroke={mid} fill={BG}/><E x={-135} y={-44} rx={6}/><E x={-116} y={-44} rx={6}/></>}</g>
 {f>=640&&f<684&&<L d={`M624 ${y+39}l348 -68`} c={GOLD_L} w={4.2} o={Math.sin(Math.PI*t)}/>}
 {f>=674&&<E x={800} y={518} rx={130+(f-674)*9} ry={5+(f-674)*.3} c={GOLD} o={.7*(1-tween(f,674,699))}/>}
 </g>
}
function Rain({f}){
 const quiet=tween(f,954,1060),apart=tween(f,1252,1328);return <g>
 <g transform={tr(422,412,1.05)} opacity=".68"><Contour f={f} down={.5}/></g><g transform={tr(1175,412,1.05)} opacity=".68"><Contour f={f} right/></g>
 {range(38).map(i=>{let x=615+(i*73%365),y=215+(i*67+f*(.95+i%4*.18))%279;return <L key={i} d={`M${x} ${y}l-3 11`} c={i%7===0?GOLD:mid} o={.27+.22*Math.sin((y-215)/279*Math.PI)} w={1.5}/>})}
 {[0,1,2].map(i=>{let u=(f/133+i/3)%1;return <g key={i}><E x={800-116*apart} y={557} rx={27+(157-83*apart)*u} ry={4+25*u} c={GOLD} w={2.15} o={(1-u)*(.62+.22*quiet)}/>{apart>.005&&<E x={800+116*apart} y={557} rx={27+74*u} ry={4+22*u} c={CREAM} w={1.9} o={apart*(1-u)*.76}/>}</g>})}
 {f>=1103&&f<1246&&<Spark x={1032-453*tween(f,1103,1200)} y={411+17*Math.sin(Math.PI*tween(f,1103,1200))} r={4.3} o={wave(f,1103,1125,1213,1246)}/>}
 <L d="M345 597q157-4 261 0m375 0q178-4 267 0" c={low} w={1.6}/></g>
}
function Vessel({f,liquid,steam=1}){
 return <g>
 <E y={91} rx={154} ry={17} c={mid} w={1.4}/><L d="M-144 91q147 34 286 0" c={low} w={1.4}/>
 <L d="M98-44q67-30 65 19q-2 52-74 67l-1-15q48-12 54-42q4-23-40-10z" c={GOLD} fill={shade} w={3}/>
 <L d="M-103-48Q-101 16-67 60Q-45 85-5 85Q50 86 72 57Q98 23 104-49Z" c={GOLD_L} fill="url(#cupbody)" w={3.3}/>
 {range(15).map(i=>{let q=i/14,x=-87+q*174;return <L key={i} d={`M${x} -29Q${x*.94} 20 ${x*.63} ${64+7*Math.sin(Math.PI*q)}`} c={i<4?GOLD:mid} w={1.05} o={.75-.23*Math.sin(q*Math.PI)}/>})}
 <E y={-48} rx={103} ry={27} c={GOLD_L} fill="#29231a" w={3}/><E y={-48} rx={94} ry={20} c={mid} w={1.4}/>
 <E y={-42-liquid*5} rx={55+35*liquid} ry={9+7*liquid} c={mid} fill={liquid>.08?'#8e6734':'#31291b'} o={.65+liquid*.35}/>
 {liquid>.06&&[0,1,2].map(i=>{const u=(f/91+i/3)%1;return <E key={i} x={-4} y={-47} rx={6+u*66} ry={1+u*10} c={GOLD_L} o={(1-u)*.8*liquid} w={1.45}/>})}
 {range(3).map(i=>{let drift=Math.sin(f*.024+i)*9;return <L key={i} d={`M${-28+i*24} -78q${-21+drift} -24 1 -47t${-5+drift} -47`} c={i===1?CREAM:GOLD} w={1.85} o={steam*liquid*(.38+.09*Math.sin(f*.025+i))}/>})}
 </g>
}
function Hand({x,y,flip=1,o=1}){
 return <g transform={`translate(${x} ${y}) scale(${flip} 1)`} opacity={o}><L d="M-208 60q62-3 100-30l49-36q18-12 42-15l39-2q13 0 13 6q-1 7-17 10L-4-2l-16 13q16-2 39-13q10-4 16-1q6 6-5 12Q4 26-9 31l-46 15q-37 18-63 30l-69 21" c={CREAM} fill="none" w={2.7}/><L d="M-27 16q20-3 52-16M-37 27Q-9 23 16 9M-81 35q12-8 21-20m-112 59q25-4 41-14" c={DIM} w={1.7}/></g>
}
function Pot({x,y,angle}){
 return <g transform={`translate(${x} ${y}) rotate(${angle})`}>
 <L d="M52-37q85-53 91 7q0 43-87 56l-2-12q66-12 68-40q-1-29-63 4Z" c={GOLD} fill={shade} w={3.1}/>
 <L d="M-51 0q-39-9-62-45l-37-23 5-7 46 16q27 30 65 24Z" c={GOLD_L} fill={shade} w={3.3}/>
 <L d="M-43-46q-68 33-48 86q16 42 94 41q89-1 95-44q5-56-56-83z" c={GOLD_L} fill="url(#cupbody)" w={3.6}/>
 {range(14).map(i=>{let u=i/13,x=-64+u*132;return <L key={i} d={`M${x*.66} -31Q${x*1.65} 12 ${x*.94} 60`} c={mid} w={1.2}/>})}
 <E y={-46} rx={51} ry={11} c={GOLD} fill={shade} w={3}/><L d="M-42-52q42-23 84 0" c={GOLD}/><E y={-66} rx={9} ry={6} fill={mid}/></g>
}
function Tea({f}){
 const push=tween(f,1494,1548),lift=tween(f,1630,1672),set=tween(f,1816,1872);
 const tip=tween(f,1668,1715)*(1-tween(f,1780,1810)),angle=-25*tip;
 const cup=558+push*196,px=1066-137*lift+137*set,py=479-163*lift+163*set;
 const rx=angle*Math.PI/180,x0=px-150*Math.cos(rx)+68*Math.sin(rx),y0=py-150*Math.sin(rx)-68*Math.cos(rx);
 const flow=tween(f,1696,1709)*(1-tween(f,1779,1794)),liquid=tween(f,1697,1780);
 const zoom=1+.12*tween(f,1600,1685)+.62*tween(f,2100,2240);
 const wx=800+20*tween(f,1600,1650)-65*tween(f,2100,2240),wy=432+40*tween(f,2100,2240);
 return <g transform={`translate(800 414) scale(${zoom}) translate(${-wx} ${-wy})`}>
 <L d="M274 587Q750 581 1318 587" c={low} w={1.6}/>
 <Hand x={cup-130-38*tween(f,1564,1600)+46*tween(f,2030,2160)} y={484} o={.84-.27*lift} />
 <g transform={tr(cup,491,1)}><Vessel f={f} liquid={liquid}/></g>
 <g opacity={1-.96*tween(f,2100,2230)}><Hand x={px+122} y={py-20} flip={-1} o={.69}/><Pot x={px} y={py} angle={angle}/></g>
 {flow>.003&&<><L d={`M${x0} ${y0}Q${x0-18} ${y0+4} ${cup-8} ${y0+flow*(443-y0)}`} c={GOLD_L} w={3.8+flow}/><Spark x={cup-8} y={443} r={3} o={flow}/></>}
 </g>
}
function Frame(){
 const f=useCurrentFrame();
 const scenes=[
 [1-tween(f,201,222),()=> <People f={f}/>],
 [wave(f,200,222,372,393),()=> <Eye f={f}/>],
 [wave(f,372,393,603,623),()=> <Book f={f}/>],
 [wave(f,601,621,686,705),()=> <Phone f={f}/>],
 [wave(f,685,705,967,999),()=> <People f={f}/>],
 [wave(f,966,999,1397,1424),()=> <Rain f={f}/>],
 [tween(f,1397,1424),()=> <Tea f={f}/>]];
 return <AbsoluteFill><svg width="100%" height="100%" viewBox="0 0 1600 900" style={{background:BG}}><defs>
 <linearGradient id="cupbody" x1="0" y1="0" x2="1" y2=".1" gradientUnits="objectBoundingBox"><stop stopColor="#53452c"/><stop offset=".15" stopColor="#312b1f"/><stop offset=".56" stopColor="#181713"/><stop offset=".91" stopColor="#3c3324"/><stop offset="1" stopColor="#665436"/></linearGradient>
 <radialGradient id="glint"><stop stopColor={GOLD} stopOpacity=".52"/><stop offset=".26" stopColor={GOLD} stopOpacity=".26"/><stop offset="1" stopColor={GOLD} stopOpacity="0"/></radialGradient></defs>
 <image href={paper.surface} width="1600" height="900"/>
 {scenes.map(([o,make],i)=>o>.001&&<g key={i} opacity={o}>{make()}</g>)}
 </svg></AbsoluteFill>
}
registerRoot(()=> <Composition id="Gold" component={Frame} width={3840} height={2160} fps={60} durationInFrames={2400}/>);
