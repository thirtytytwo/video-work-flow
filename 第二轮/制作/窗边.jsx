import React from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame} from 'remotion';

// All coordinates use a 1600 by 900 drawing board. Time is measured in master frames.
const ink='#483f3a', thin='#766956', wall='#e7dbc4', paper='#f3e8d0', rust='#b76e54', blue='#637f85', skin='#deb493';
const clamp=n=>Math.max(0,Math.min(1,n));
const smooth=n=>{n=clamp(n);return n*n*(3-2*n)};
const move=(f,a,b)=>smooth((f-a)/(b-a));
const mix=(a,b,t)=>a+(b-a)*t;
const cut=[0,207,385,620,693,810,980,1410,1600,1810,2110,2400];
function Path({d,fill='none',stroke=ink,w=3,...p}){return <path d={d} fill={fill} stroke={stroke} strokeWidth={w} strokeLinejoin="round" strokeLinecap="round" {...p}/>;}
function Room({f}){
 const t=f/60;
 return <>
 <rect width="1600" height="900" fill={wall}/>
 <path d="M0 0H430L265 615H0Z" fill="#dfcfb3"/>
 <rect x="181" y="-60" width="1195" height="633" fill="#a19178"/>
 <rect x="196" y="-35" width="1162" height="585" fill="#d8dfd2"/>
 <g clipPath="url(#pane)">
 <path d="M140 266Q379 189 534 228T913 191Q1116 176 1397 205V581H140Z" fill="#c1cbbd"/>
 <path d="M146 337Q341 230 559 303T946 266Q1156 212 1381 262V559H146Z" fill="#adbdb0"/>
 <path d="M200 445Q413 366 670 404T1235 358L1381 338V559H146Z" fill="#93a89e"/>
 <g stroke="#7f9187" fill="none" strokeWidth="3" opacity=".76">
 <path d="M269 572Q374 344 393 40 M354 330Q309 244 271 215 M377 229Q443 166 485 135 M371 257Q340 158 330 133 M1207 535Q1211 321 1304 142 M1244 303Q1178 258 1149 206 M1275 209L1353 158"/>
 </g>
 {Array.from({length:48},(_,i)=>{let x=170+(i*97)%1200,y=-44+((i*89+t*(53+11*(i%4)))%615);return <path key={i} d={`M${x} ${y}l-5 17`} stroke="#f0efe0" opacity={.32+(i%3)*.11} strokeWidth={i%4===0?2:1.1}/>})}
 <path d="M717 -40L561 551H684L853 -40ZM797 552H820L985 -40H960Z" fill="#fbf3d7" opacity=".17"/>
 </g>
 <g fill="#b3a58c" stroke="#796e5c" strokeWidth="2"><path d="M608 -10h15v561h-15zM1044 -10h13v561h-13zM195 142h1165v11H195z"/></g>
 <path d="M164 545h1227l-4 18H162z" fill="#ad9a7d" stroke="#81725d" strokeWidth="3"/>
 <path d="M160 565h1227v9H160z" fill="#d5c3a3"/>
 <path d="M-15 -9H240Q235 85 217 184Q197 318 197 460Q153 452 119 465Q99 461 84 456Q48 468 -15 465Z" fill="#e9dec5" stroke="#a6997e" strokeWidth="3"/>
 {[41,80,123,170,210].map((x,i)=><Path key={x} d={`M${x+15} -6Q${x+10} 105 ${x-7} 211T${x-10} 455`} stroke={i%2?'#c0b399':'#d0c2a7'} w={i%2?2:5}/>)}
 <path d="M1410 0h190v597l-192-15z" fill="#e4d6b9"/>
 <path d="M1410 0l-5 579" stroke="#d0bfa1" strokeWidth="4"/>
 <g stroke="#9f9279" fill="none" opacity=".72"><path d="M1472 568q12-66 5-128m-1 72q-20-39-48-49m52 27q21-34 39-45" strokeWidth="3"/>
 <path d="M1477 487q-16-27-8-46 15 16 8 46Zm11-10q14-27 34-30-4 18-34 30Zm-31 16q-28-9-31-29 17 2 31 29Z" fill="#a4ab91"/></g>
 <path d="M1446 531h61l-9 44h-43z" fill="#c28e6d" stroke="#8e775e" strokeWidth="2"/>
 </>;
}
function Chair({x}){
 return <g transform={`translate(${x} 0)`}><Path d="M-136 656l-26-141q-6-32 22-39q50-12 132 5l28 155" fill="#af8e6b" stroke="#766552" w={4}/><Path d="M-146 498q39-10 107 2" stroke="#c8ad86" w={4}/></g>
}
function Face({f,left,drop,shake,smile}){
 const blink=(phase)=>{let a=((f+phase)%221);return a<10?Math.sin(Math.PI*a/10):0};
 const eye=blink(left?19:86);
 const tilt=left?2+7*drop-3*smile: -2+2*Math.sin(f/124);
 const nod=left?shake:0;
 const talk=left&&f>29&&f<96?Math.abs(Math.sin(f*.25))*2.7:!left&&f>=735&&f<779?Math.abs(Math.sin(f*.2))*3.9:0;
 return <g transform={`translate(${nod*6} ${left?drop*4:0}) rotate(${tilt+nod*2} -7 -4)`}>
 {left?<><Path d="M-64-24Q-125-34-103-94Q-120-137-81-163Q-53-205-3-183Q43-199 71-151Q100-120 61-60L34 1Z" fill="#514840"/>
 <Path d="M-94-81q-48 15-44-27q-23-30 7-49q5-24 30-18q22-12 37 11" fill="#514840"/>
 <Path d="M-132-118q3-25 24-31m-17 46q-12-22 4-34m35-9q20-26 60-26" stroke="#80705d" w={2.7}/></>:<Path d="M-82-12q-36-47-21-95q-2-39 32-61q29-28 62-21q60-8 89 30q22 20 11 43l-34 53-47 36z" fill="#4c4b45"/>}
 <Path d="M-57-51Q-50-38-48-3L-60 18Q-33 55 13 25L18-20Z" fill={skin}/>
 <Path d="M-38-30q20 18 52 14l-1 14q-31 0-51-28" fill="#bc9175" stroke="none"/>
 <Path d="M-69-104q9-51 59-49q53-5 71 24q8 15 5 42l12 20q7 9-6 12l-8 1q-1 13-4 23Q52-11 30-13Q-9-16-33-48Q-47-35-60-50Q-74-60-69-75Z" fill={skin}/>
 <Path d={left?"M-74-57q-19-53 4-84q38-49 99-30q26 4 43 34q-29 0-46-14q-12 22-37 30q-11 38-40 52q-3-24-22-17z":"M-79-64q-19-56 16-89q44-39 109-14l30 8q15 10 11 29q-35 10-67-7q-13 19-44 20q-5 30-32 47q-9-22-22-13z"} fill={left?'#514840':'#4c4b45'}/>
 <Path d="M-65-70q6-10 17 0q5 4 4 12m-14-8q6-2 7 5" stroke="#a17b66" w={2.1}/>
 <Path d={left?`M24 ${-97+drop*5}q14 -3 25 2`:"M24-96q12-7 25-4"} stroke="#695444" w={3.7}/>
 <g transform={`translate(0 ${left?drop*5:0})`}><Path d={`M25-83q11 ${-4+eye*7} 25 -1`} w={2.65}/>
 {eye<.68&&<ellipse cx={left?41:42} cy={-81+(left?2.4*drop:0)} rx="3.1" ry={3.9-eye*3.5} fill={ink}/>}
 {left&&<Path d="M26-72q9 3 18 1" stroke="#bb9075" w={1.8}/>}</g>
 <Path d="M57-62l4 2" stroke="#a27b65" w={1.8}/>
 <Path d={`M43 ${-40-smile*2}q9 ${1+talk+smile*3} 18 1`} w={2.15}/>
 {talk>1&&<Path d="M50-37q5 3 10-1" w={1.45} stroke="#976e5f"/>}
 {left&&<><circle cx="-54" cy="-44" r="4.5" fill="#ba995c" stroke={ink} strokeWidth="1.6"/><Path d="M-77-131q16-29 49-34m-58 52q9-29 32-42m27 28q15-9 24-20" stroke="#817061" w={2}/></>}
 {!left&&<><Path d="M-65-136q23-29 64-28m-36 28q33-10 44-19m13 9q24 12 46 6" stroke="#747164" w={2}/>
 <Path d="M-50-86l67 4q4-5 16-6h17q8 0 9 6l-1 10q-2 8-16 8h-7q-13 0-15-11l-2-6m41 1l8-1" stroke="#675f51" w={2.6}/></>}
 </g>
}
function Person({f,left,drop,shake,smile}){
 const x=left?508:1100,y=left?406:397,k=left?1:-1;
 return <g transform={`translate(${x} ${y}) scale(${k} 1)`}>
 <Path d="M-60 4q-30 5-72 34q-33 31-42 103l-11 110q66 30 211 16l37-17q1-57-6-102q9-70-19-107l-26-24q-39 24-72-13z" fill={left?rust:blue} w={3.4}/>
 <Path d="M-60 5q18 43 76 23l6-12q-39 22-73-15z" fill={left?'#a65c49':'#4d6b73'} stroke="#59534a" w={2}/>
 <Path d="M-116 43q39 22 42 72m-66 68q24-11 40-9m-65 51q33-18 81-14m68-141q25 21 26 46m-80 33q-1 30-12 60" stroke={left?'#965943':'#4b6970'} w={3}/>
 {left?<g stroke="#ce8d70" strokeWidth="2" opacity=".7">{[0,1,2,3,4,5,6].map(i=><path key={i} d={`M${-160+i*6} 195l3 -12m-6 21 3-7`}/>)}</g>:<Path d="M-43 69l52-1 2 42q-24 17-49-1z" stroke="#4f6c71" w={2}/>}
 <Face {...{f,left,drop,shake,smile}}/>
 </g>
}
function Arm({side,wx,wy,gesture=0}){
 const left=side==='left', x=left?420:1185, y=left?493:481, sign=left?1:-1;
 const endx=(wx-x)*sign,endy=wy-y;
 return <g transform={`translate(${x} ${y}) scale(${sign} 1)`}>
 <Path d={`M-21 0q-24 7-20 37q5 64 22 101q10 24 43 22Q${endx-78} ${endy+24} ${endx-23} ${endy+16}l6-28Q${endx-74} ${endy-15} 37 104L26 31Q15 1-5 0`} fill={left?rust:blue} w={3.3}/>
 <Path d={`M${endx-36} ${endy-10}l19-3 4 28-20 4z`} fill={left?'#bc795d':'#799097'} w={2}/>
 <g transform={`translate(${endx-15} ${endy}) rotate(${gesture})`}>
 <Path d="M-2-9q12-1 25-9q10-7 20-1l13 7q4 4 0 6q-3 2-11 0l-12-4q21 7 31 14q3 4-1 6q-8 0-16-4q9 7 5 9q-5 2-17-4q9 7 2 8q-12-3-21-9L-1 12Z" fill={skin} w={2.4}/>
 <Path d="M26 0q9 2 20 8m-22-2q8 4 13 6" stroke="#9f7964" w={1.65}/>
 </g></g>
}
function Cup({x,y,scale=1,fill=paper,tea=.12}){
 return <g transform={`translate(${x} ${y}) scale(${scale})`}>
 <ellipse cx="5" cy="31" rx="48" ry="7" fill="#ab957b" opacity=".33"/>
 <Path d="M27-13q24-11 27 6q2 21-27 23l-1-7q20-1 20-13q-1-8-16-2z" fill={fill} w={2.4}/>
 <Path d="M-31-16q1 22 9 38q6 12 25 12q20 0 25-12q6-18 6-39z" fill={fill} w={2.6}/>
 <ellipse cx="1" cy="-16" rx="32.5" ry="9" fill="#c5ad90" stroke={ink} strokeWidth="2.45"/>
 <ellipse cx="1" cy={-14+2*(1-tea)} rx={19+9*tea} ry={3.7+tea*1.3} fill={tea>.15?'#a86f40':'#d7c0a0'}/>
 <Path d="M-21-5q2 15 7 22m4 8q11 4 20 0" stroke="#c3ac8a" w={1.8}/>
 </g>
}
function Film(){
 const f=useCurrentFrame();let t=f/60;
 const down=move(f,236,292)*(1-move(f,1370,1550)*.78);
 const shake=(Math.sin((f-831)*.116)*Math.sin(Math.PI*clamp((f-831)/55)))*(f>831&&f<886?1:0);
 const push=move(f,1494,1548), pick=move(f,1630,1672), pour=move(f,1680,1716)*(1-move(f,1775,1807)),set=move(f,1816,1872);
 const cupx=655+push*120, cx=1068-188*pick+188*set, cy=626-55*pick+55*set, pa=-26*pour;
 const px=898,phoneTurn=move(f,639,674), phoneY=629-15*Math.sin(Math.PI*phoneTurn);
 const comfort=move(f,1860,2180),raise=move(f,143,190)*(1-move(f,225,283)),offer=move(f,619,650)*(1-move(f,678,725));
 const grasp=move(f,1575,1626)*(1-move(f,1876,1930));
 const freeHand=1014-66*offer-45*raise;
 const handX=mix(freeHand,cx+80,grasp);
 const handY=mix(620-64*raise-10*offer,cy-11,grasp);
 const potTip=(ax,ay)=>[cx+ax*Math.cos(pa*Math.PI/180)-ay*Math.sin(pa*Math.PI/180),cy+ax*Math.sin(pa*Math.PI/180)+ay*Math.cos(pa*Math.PI/180)];
 const [tipX,tipY]=potTip(-89,-41);const serve=move(f,1696,1716)*(1-move(f,1772,1793));
 const cams=[
 [800,428,1.015,1.05],[508,354,1.82,1.91],[812,410,1.08,1.12],[952,574,1.78,1.75],
 [1000,365,1.53,1.56],[510,355,1.72,1.68],[790,410,1.045,1.02],[684,564,1.55,1.64],[827,563,1.72,1.78],
 [792,453,1.22,1.16],[795,643,2.43,2.68]];
 let j=cut.findIndex((a,i)=>f>=a&&f<cut[i+1]);if(j<0)j=10;
 const [camx,camy,z0,z1]=cams[j], frac=move(f,cut[j],cut[j+1]), z=mix(z0,z1,frac);
 // Clamp at the outer edges so pushes never expose the drawing boundary.
 const offsetX=Math.max(1600-1600*z,Math.min(0,800-camx*z)),offsetY=Math.max(900-900*z,Math.min(0,450-camy*z));
 return <AbsoluteFill style={{backgroundColor:wall}}><svg width="100%" height="100%" viewBox="0 0 1600 900"><defs>
 <clipPath id="pane"><rect x="196" y="0" width="1163" height="546"/></clipPath>
 <pattern id="linen" width="16" height="13" patternUnits="userSpaceOnUse"><path d="M0 1h16m-4 5h4M4 10h6" stroke="#978c74" opacity=".12" strokeWidth=".85"/></pattern>
 <pattern id="grain" width="157" height="131" patternUnits="userSpaceOnUse">{Array.from({length:89},(_,i)=><circle key={i} cx={(i*53+i*i*3)%157} cy={(i*79+i*i)%131} r={i%3===0?.78:.44} fill="#594631" opacity={i%4===0?.13:.07}/>)}</pattern>
 </defs>
 <g transform={`translate(${offsetX} ${offsetY}) scale(${z})`}>
 <Room f={f}/><Chair x={432}/><Chair x={1220}/>
 <Person f={f} left drop={down} shake={shake} smile={comfort}/><Person f={f} left={false} drop={0} shake={0} smile={.3+comfort*.6}/>
 <Path d="M-12 625Q501 609 806 616Q1172 622 1612 609V913H-12Z" fill="#d4c1a2" stroke="#867460" w={3}/>
 <path d="M0 635q574-19 877-8q490 8 723-6v279H0Z" fill="url(#linen)"/>
 <path d="M0 809q414-66 653-166q75-24 134-23q-313 171-559 280H0Z" fill="#f3dfb8" opacity=".43"/>
 <path d="M0 848q326-50 596-178M1120 768q256-23 480-90" fill="none" stroke="#c0ac8d" strokeWidth="2.1"/>
 <g transform="translate(207 640) rotate(-4)"><Path d="M-56-1l89-4 20 22-91 6z" fill="#a69478" w={1.6}/><Path d="M-58-6l91-5 18 22-91 6z" fill="#829187" stroke="#665f50" w={2}/><Path d="M-46-5l17 20" stroke="#b8b49b" w={2}/></g>
 <ellipse cx={px+4} cy="641" rx="52" ry="6" fill="#a89177" opacity=".35"/>
 <g transform={`translate(${px} ${phoneY}) scale(1 ${.13+Math.abs(Math.cos(Math.PI*phoneTurn))*.87})`}><Path d="M-44-6l65-3 22 13q4 4-4 6l-67 3-20-13z" fill={phoneTurn<.5?'#3f4e4d':'#9d856e'} w={2.1}/>{phoneTurn<.5&&<Path d="M-34-5l50-2 14 8-52 3z" fill="#a6b6b0" stroke="none"/>}</g>
 <Arm side="left" wx={mix(587,cupx-38,move(f,1450,1493))-(38*move(f,1574,1630))} wy={628-3*Math.sin(t)} gesture={-3-4*push}/>
 <Arm side="right" wx={handX} wy={handY} gesture={raise*22+offer*8+grasp*12}/>
 <Cup x={cupx} y={632} tea={move(f,1696,1780)}/>
 <g transform={`translate(${cx} ${cy}) rotate(${pa})`}>
 <Path d="M31-30q49-21 53 10q6 33-47 34l-1-9q39-3 38-23q-1-19-38-4z" fill="#829a93" w={3}/>
 <Path d="M-35-10q-29-1-41-25l-13-6 3-8 18 4q11 22 40 18z" fill="#91aaa1" w={2.7}/>
 <Path d="M-30-32q-29 14-22 40q3 24 48 27q47 2 54-21q9-31-23-45Z" fill="#91aaa1" w={3}/>
 <Path d="M-34-32q4-9 28-10q27-1 38 8q-29 11-66 2z" fill="#a9b8a7" w={2.5}/><ellipse cx="-1" cy="-44" rx="7" ry="5" fill="#789086" stroke={ink} strokeWidth="2"/>
 <Path d="M-40-2q-2 17 16 22m35 6q16-2 23-9" stroke="#c5cdba" w={3}/>
 </g>
 {serve>.005&&<path d={`M${tipX} ${tipY}Q${tipX-19} ${tipY+5} ${cupx+1} ${tipY+(615-tipY)*serve}`} fill="none" stroke="#aa7549" strokeWidth={1.5+serve*3.6} strokeLinecap="round"/>}
 {[0,1].map(i=><Path key={i} d={`M${cupx-7+i*13} 609q${-7+3*Math.sin(t*1.8+i)}-10 -1-19t1-16`} stroke="#f6ead8" opacity={.62*move(f,1700,1830)} w={2.4}/>)}
 <Cup x={1196} y={635} scale={.76} fill="#c09475" tea={1}/>
 <rect width="1600" height="900" fill="url(#grain)" pointerEvents="none"/>
 </g></svg></AbsoluteFill>
}
const Root=()=> <Composition id="Rain" component={Film} width={3840} height={2160} fps={60} durationInFrames={2400}/>;
registerRoot(Root);
