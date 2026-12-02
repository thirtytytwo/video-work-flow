import React from 'react';
import {AbsoluteFill,Composition,registerRoot,useCurrentFrame,useVideoConfig} from 'remotion';

// The frame is a 1600 by 900 print. All illustrations scale with the final composition.
const ink='#233e38', paper='#f8efd9', clay='#cc583d', sand='#edcca1', sage='#93ad91';
const palettes=[
  [paper,'#e7d8af','#a6b697',clay],
  ['#f2e3bd','#e1ba88','#91a48a',clay],
  ['#e2ead8','#b9c9a9','#789c89','#ce5c40'],
  ['#253f3a','#577267','#89a393','#dc7857'],
  ['#f5dfb6','#dfa275','#a6b396',clay],
  [paper,'#e5d1a5','#9eb395',clay],
];
const gate=(t,a,b)=>{const x=Math.max(0,Math.min(1,(t-a)/(b-a)));return x*x*(3-2*x)};
function Cup({x,y,size=1,angle=0,ceramic=paper,t=0,mirror=1,steam=true}) {
  return <g transform={`translate(${x} ${y}) rotate(${angle}) scale(${size})`}>
    <ellipse cx="17" cy="21" rx="137" ry="111" fill={ink} opacity=".14"/>
    <ellipse rx="138" ry="111" fill={ceramic} stroke={ink} strokeWidth="3"/>
    <ellipse rx="123" ry="98" fill="none" stroke={ink} opacity=".62" strokeWidth="2"/>
    <path d="M-108 46Q-68 98 15 95" fill="none" stroke={ink} opacity=".45" strokeWidth="4"/>
    <g transform={`scale(${mirror} 1)`}>
      <path d="M73 -25C148 -61 153 22 87 36L83 17C119 13 125 -24 87 -9Z" fill={ceramic} stroke={ink} strokeWidth="5"/>
      <ellipse cx="6" cy="14" rx="86" ry="70" fill={ink} opacity=".25"/>
      <ellipse cy="-5" rx="90" ry="73" fill={ceramic} stroke={ink} strokeWidth="4"/>
      <ellipse cy="-8" rx="75" ry="59" fill="#a55236" stroke={ink} strokeWidth="3"/>
      <path d="M-66 -19C-44 -69 30 -76 61 -35C32 -53 -23 -56 -54 -12Z" fill="#683a2b"/>
      <path d="M-45 22Q-21 45 13 39" fill="none" stroke="#edbc78" strokeWidth="4" strokeLinecap="round"/>
      <ellipse cx="39" cy="-31" rx="8" ry="4" fill="#f3c88d"/>
    </g>
    {steam && [0,1].map(i=><path key={i} d={`M${-21+i*27} -31 q${-18+5*Math.sin(t*1.3+i)} -25 0 -48 t2 -42`} stroke={paper} fill="none" strokeWidth={4-i} strokeLinecap="round" opacity={.52+.13*Math.sin(t+i)}/>)}
  </g>;
}
function Phone({x,y,t,turn}) {
  const flip=gate(t,turn,turn+.62);
  return <g transform={`translate(${x+flip*32} ${y+flip*19}) rotate(${-21+flip*7})`}>
    <rect x="-51" y="-81" width="114" height="205" rx="16" fill={ink} opacity=".18"/>
    <g transform={`scale(${Math.max(.05,Math.abs(Math.cos(flip*Math.PI)))} 1)`}>
      <rect x="-57" y="-96" width="114" height="205" rx="16" fill={flip>.5?clay:ink} stroke={ink} strokeWidth="4"/>
      {flip<.5?<><rect x="-46" y="-78" width="92" height="161" rx="6" fill="#d4dec5"/>
        <path d="M-33 -42h66v28h-47l-13 11v-11h-6Z" fill={clay}/><path d="M-20 0h51M-20 12h34" stroke={ink} strokeWidth="4" opacity=".5"/>
        <path d="M-21 96h42" stroke={paper} strokeWidth="3" strokeLinecap="round"/></>:<><rect x="-45" y="-82" width="29" height="45" rx="10" fill={ink}/><circle cx="-30" cy="-69" r="6" fill={sage}/><circle cx="-30" cy="-52" r="6" fill={sage}/></>}
    </g>
  </g>;
}
function Hand({x,y,angle=0,scale=1}) {
  return <g transform={`translate(${x} ${y}) rotate(${angle}) scale(${scale})`}>
    <path d="M232 47L160 34Q128 20 116 5L56 -36Q40 -47 34 -35Q31 -27 43 -19L73 9L13 -12Q-2 -17 -4 -6Q-5 1 5 6L58 34L6 16Q-5 14 -8 22Q-10 29 3 36L58 61L17 50Q6 46 4 54Q1 62 15 69L73 91Q110 108 153 95L221 113Z" fill="#daa07c" stroke={ink} strokeWidth="3.7" strokeLinejoin="round"/>
    <path d="M82 27q17 21 39 20M51 -18l10 6M12 -5l12 4" fill="none" stroke="#98674f" strokeWidth="3" strokeLinecap="round"/>
    <path d="M172 27L275 35 277 145 154 103Z" fill={ink} stroke={ink} strokeWidth="4"/>
    <path d="M172 33l-17 67m27 -65 -17 68" stroke={paper} fill="none" strokeWidth="3"/>
  </g>;
}
function Bubble({x,y,size=1,quiet=false,opacity=1}) {
  return <g opacity={opacity} transform={`translate(${x} ${y}) scale(${size})`}>
    <path d="M-85 -46Q-108 -45 -109 -21L-112 23Q-112 44 -85 43L-40 42 -55 69 -9 43 73 45Q100 44 101 21L104 -19Q105 -48 75 -49Z" fill={quiet?ink:paper} stroke={ink} strokeWidth="3"/>
    {[-31,0,31].map((n,i)=><circle key={i} cx={n} cy="-1" r={quiet?5:8} fill={quiet?paper:clay}/>)}
  </g>;
}
function Table({scene,t,action=2.5}) {
  const [base,wall,cloth,bright]=palettes[scene];
  const enter=gate(t,-.4,.8);
  const ease=gate(t,action,action+1.02);
  const dark=scene===3;
  return <svg width="100%" height="100%" viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <pattern id="print" width="11" height="13" patternUnits="userSpaceOnUse"><circle cx="2" cy="3" r=".8" fill={ink} opacity=".24"/><circle cx="9" cy="9" r=".6" fill={ink} opacity=".15"/></pattern>
      <pattern id="plaid" width="43" height="43" patternUnits="userSpaceOnUse" patternTransform="rotate(-22)"><path d="M0 0V43M0 0H43" stroke={paper} opacity=".38" strokeWidth="4"/><path d="M7 0V43M0 7H43" stroke={paper} opacity=".2" strokeWidth="1.5"/></pattern>
      <pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><path d="M0 0v8" stroke={ink} strokeWidth="2" opacity=".26"/></pattern>
      <clipPath id="arch"><path d="M718 717V402C718 190 891 81 1100 81S1487 200 1487 403V717Z"/></clipPath>
    </defs>
    <rect width="1600" height="900" fill={base}/><rect width="1600" height="900" fill="url(#print)" opacity=".42"/>
    <g clipPath="url(#arch)">
      <rect x="700" y="65" width="810" height="665" fill={wall}/>
      <circle cx="1288" cy="175" r="109" fill={bright} opacity={dark?.76:.92}/>
      <path d="M691 397L1530 276 1540 768 680 768Z" fill={cloth}/>
      <path d="M672 544L1370 205 1514 371 829 735 655 735Z" fill={paper} opacity=".42"/>
      <path d="M764 771L1306 451 1562 539 1225 771Z" fill={bright}/>
      <path d="M764 771L1306 451 1562 539 1225 771Z" fill="url(#plaid)"/>
      <g transform={`translate(0 ${(1-enter)*12})`}>
        {(scene===0||scene===5)&&<>
          <Cup x={973+5*Math.sin(t*.6)} y={348} size={1.02} angle={-18} ceramic={paper} mirror={-1} t={t}/>
          <Cup x={1250-13*enter} y={551} size={1.20} angle={11} ceramic="#f0c878" t={t+.8}/>
          <path d="M862 582Q941 588 970 539" fill="none" stroke={ink} strokeWidth="2.5" strokeDasharray="5 10" opacity=".62"/>
        </>}
        {scene===1&&<>
          <Cup x={1244} y={353} size={.99} angle={14} ceramic="#f4d395" t={t}/>
          <Phone x={1001} y={510} t={t} turn={action}/>
          <Hand x={1053+146*(1-gate(t,action-.55,action)) +155*gate(t,action+.45,action+1.25)} y={551} angle={10} scale={.83}/>
        </>}
        {scene===2&&<>
          <Cup x={935} y={510} size={.83} angle={-12} ceramic={paper} mirror={-1} t={t}/>
          <Cup x={1274} y={468} size={1.04} angle={14} ceramic="#f0cb85" t={t}/>
          <Bubble x={996} y={299} size={.87*gate(t,-.3,.5)} />
          <Bubble x={1250} y={270+12*(1-ease)} size={.68*ease} quiet/>
        </>}
        {scene===3&&<>
          <Cup x={1108} y={493} size={1.45} angle={1} ceramic={paper} t={t*.6}/>
          <Bubble x={1030} y={259-19*ease} size={.6-.15*ease} opacity={1-ease} quiet/>
        </>}
        {scene===4&&<>
          <Cup x={925+218*ease} y={545-86*ease} size={1.13} angle={-12+12*ease} ceramic={paper} t={t}/>
          <Hand x={791+217*ease-230*gate(t,action+1.3,action+2.1)} y={583-86*ease} angle={171} scale={.87}/>
        </>}
      </g>
      <rect x="700" y="65" width="810" height="665" fill="url(#print)" opacity=".6"/>
    </g>
    <path d="M718 717V402C718 190 891 81 1100 81S1487 200 1487 403V717Z" fill="none" stroke={dark?cloth:ink} strokeWidth="3"/>
    <path d="M112 252h92" stroke={dark?'#f1ac82':clay} strokeWidth="7" />
    <path d="M112 615h430" stroke={dark?sage:ink} opacity=".34" strokeWidth="1.6"/>
  </svg>;
}
const plates=[
  ['Opening',438,2.5],['Care',486,3.12],['Listen',408,4.60],
  ['Respect',330,2.15],['Respond',413,2.65],['Close',325,0],
];
function Plate({scene,action}){const f=useCurrentFrame(),{fps}=useVideoConfig();return <AbsoluteFill><Table scene={scene} t={f/fps} action={action}/></AbsoluteFill>}
export {Table,plates};
registerRoot(()=> <>{plates.map(([id,n,action],scene)=><Composition key={id} id={id} component={Plate} defaultProps={{scene,action}} width={3840} height={2160} fps={60} durationInFrames={n}/>)}</>);
