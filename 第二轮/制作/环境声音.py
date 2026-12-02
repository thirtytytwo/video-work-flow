"""Synthesize continuous indoor rain and three separately placeable object sounds."""
from pathlib import Path
import json
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt

out=Path(__file__).resolve().parent/'配音'/'take1'
sr=48000
rng=np.random.default_rng(2411)
n=40*sr
def filtered(count,band):
    sig=sosfilt(butter(2,band,fs=sr,btype='bandpass',output='sos'),rng.normal(size=count))
    return sig/max(1e-6,np.sqrt(np.mean(sig*sig)))
def write(name,data):
    wavfile.write(out/(name+'.wav'),sr,(np.clip(data,-1,1)*32767).astype('<i2'))
t=np.arange(n)/sr
rain=np.stack([filtered(n,[320,2400]) for _ in range(2)],axis=1)
rain=(rain*.006+filtered(n,[140,1400])[:,None]*.008)*(1+.09*np.sin(t*.9))[:,None]
for _ in range(550):
    at=rng.integers(0,n-sr//9);length=sr//14
    tt=np.arange(length)/sr
    patter=.006*rng.uniform(.5,2)*np.exp(-tt*65)*np.sin(2*np.pi*rng.uniform(480,2200)*tt+2*tt**.5)
    rain[at:at+length,rng.integers(0,2)]+=patter
rain*=np.minimum(1,t/.28)[:,None]*np.minimum(1,(40-t)/1.35)[:,None]
write('窗外的雨',rain)
foley=np.zeros((n,2))
events=[]
def place(frame,name,sound,pan):
    a=frame*800
    foley[a:a+len(sound)]+=sound[:,None]*np.sqrt([1-pan,pan])
    events.append(dict(frame=frame,seconds=frame/60,event=name))
def impact(seconds,f0,amount):
    tt=np.arange(round(sr*seconds))/sr
    return amount*(.47*np.exp(-tt*42)*np.sin(2*np.pi*f0*tt)+.30*np.exp(-tt*24)*np.sin(2*np.pi*f0*2.37*tt)+.23*np.exp(-tt*130)*filtered(len(tt),[450,3100]))*np.minimum(1,tt/.0016)
place(674,'手机落桌',impact(.22,172,.22),.59)
tt=np.arange(54*800)/sr
place(1494,'杯底开始滑动',filtered(len(tt),[420,1800])*.026*np.sin(np.pi*tt/(len(tt)/sr))**1.4,.46)
place(1548,'空杯停住',impact(.35,720,.12),.47)
tt=np.arange((1793-1696)*800)/sr
pour=filtered(len(tt),[430,3300])*.034*(.9+.14*np.sin(tt*17))*np.minimum(1,tt/.20)*np.minimum(1,(len(tt)/sr-tt)/.24)
place(1696,'水线出现',pour,.51)
place(1872,'壶底放回',impact(.26,293,.14),.60)
write('桌上拟音',foley)
(out/'拟音时点.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),'utf8')
