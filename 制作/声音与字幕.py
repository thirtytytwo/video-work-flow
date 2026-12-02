"""Construct the 48 kHz score and align caption boundaries to the recorded utterances."""
import json,re
from pathlib import Path
from difflib import SequenceMatcher
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

here=Path(__file__).resolve().parent
dest=here/'配音/v2'; sr=48000
lines=json.loads((here/'台词定稿.json').read_text('utf8'))
starts=[.24,3.57,7.42,9.79,15.58,17.10,22.40,27.91,32.05,34.78]
groups=[
 ['朋友说，今天好累。','你会怎么回？'],
 ['弗洛姆在《爱的艺术》里说，','爱是可以练习的。'],
 ['比如，你们正坐在餐桌旁。'],
 ['她揉揉眼睛。','你把手机扣下来，','留意她的疲惫。这是关心。'],
 ['可她想听建议吗？'],
 ['你问，想聊聊，还是想静静？','了解，从听她的答案开始。'],
 ['她说，想静静。','你让这段安静留了一会儿。','这是尊重。'],
 ['过了一会儿，她问，还有茶吗？','你把茶递过去。'],
 ['愿意回应她的需要，就是责任。'],
 ['下次同桌时，','你也可以从放下手机开始。','那么我们下次再见。'],
]
modeldir=next((Path.home()/'.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots').iterdir())
model=WhisperModel(str(modeldir),device='cpu',compute_type='int8',cpu_threads=6)
speech=np.zeros(sr*40)
cues=[]; review=[]
def clean(text):return ''.join(ch for ch in text if '\u3400'<=ch<='\u9fff')
def ft(seconds):return round(seconds*60)/60
for i,(group,(section,line)) in enumerate(zip(groups,lines)):
    assert ''.join(group)==line
    _,pcm=wavfile.read(dest/f'{i:02}.wav')
    audio=pcm.astype('float32')/32768
    # Keep utterances consistent while preserving the speaker's internal dynamics.
    energy=np.sqrt(np.mean(audio**2))
    gain=min(.88/max(abs(audio)),.128/energy)
    audio*=gain;start=ft(starts[i]); at=round(start*sr)
    speech[at:at+len(audio)]+=audio
    segments,_=model.transcribe(resample_poly(audio,1,3).astype('float32'),language='zh',word_timestamps=True,beam_size=3,initial_prompt='弗洛姆，爱的艺术。关心、了解、尊重、责任。')
    words=[w for seg in segments for w in seg.words]
    chars=[]; times=[]
    for w in words:
        phrase=clean(w.word)
        for j,ch in enumerate(phrase):
            chars.append(ch);times.append(w.start+(w.end-w.start)*j/max(1,len(phrase)))
    orig=clean(line)
    mapping={src+j:times[dst+j] for src,dst,n in SequenceMatcher(a=orig,b=''.join(chars),autojunk=False).get_matching_blocks() for j in range(n)}
    cuts=[0.0]; pos=0
    for phrase in group[:-1]:
        pos+=len(clean(phrase))
        estimate=np.interp(pos,list(mapping),list(mapping.values())) if len(mapping)>2 else len(audio)/sr*pos/len(orig)
        # Pause before the new phrase. Limit automatic search to a local human-scale window.
        lo=max(cuts[-1]+.32,float(estimate)-.19);hi=min(len(audio)/sr-.3,float(estimate)+.10)
        options=np.arange(lo,max(lo+.01,hi),.01)
        cost=[np.mean(audio[max(0,int((t-.02)*sr)):int((t+.02)*sr)]**2)+.002*(abs(t-estimate)/.19)**2 for t in options]
        cuts.append(ft(float(options[int(np.argmin(cost))])))
    cuts.append(len(audio)/sr)
    for j,t in enumerate(group):cues.append([ft(start+cuts[j]),ft(start+cuts[j+1]),t])
    review.append(dict(section=section,text=line,asr=''.join(w.word for w in words),start=start,seconds=len(audio)/sr,gain=round(float(gain),3),boundaries=cuts))
wavfile.write(dest/'旁白.wav',sr,(np.clip(speech,-1,1)*32767).astype('<i2'))
score=np.zeros((len(speech),2))
def note(at,midi,volume,pan=.5,duration=2.4):
    n=min(int(duration*sr),len(score)-round(at*sr))
    if n<=0:return
    t=np.arange(n)/sr; hz=440*2**((midi-69)/12)
    env=(1-np.exp(-t*65))*np.exp(-t*1.9)*np.minimum(1,(n/sr-t)/.12)
    sig=volume*env*(np.sin(2*np.pi*hz*t)+.27*np.sin(2*np.pi*hz*2*t+.17)+.085*np.sin(2*np.pi*hz*3.003*t))
    j=round(at*sr)
    score[j:j+n]+=sig[:,None]*np.array([np.sqrt(1-pan),np.sqrt(pan)])
for at,chord in [(0,[50,57,64,66]),(5.2,[47,54,62,66]),(10.5,[43,55,59,62]),(15.4,[45,52,59,64]),(22.2,[47,54,62]),(27.7,[43,50,59,62]),(34.6,[50,57,62,66])]:
    for j,m in enumerate(chord):note(at+.10+.54*j,m,.047 if j==0 else .038,.3+.12*j,3.9)
    if at not in (22.2,34.6):note(at+2.94,chord[-1]+2,.028,.63,2.1)
note(37.5,62,.032,.4,2.5)
score[-sr:]*=np.linspace(1,0,sr)[:,None]
wavfile.write(dest/'同桌.wav',sr,(score*32767).astype('<i2'))
(dest/'时间表.json').write_text(json.dumps(dict(lines=review,captions=cues),ensure_ascii=False,indent=2),'utf8')
def stamp(t):
    ms=round(t*1000);return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
srt='\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}' for i,(a,b,text) in enumerate(cues,1))+'\n'
(here.parent/'交付/爱的艺术是什么.srt').write_text(srt,'utf-8-sig')
print([(r['start'],r['seconds'],r['asr']) for r in review],flush=True)
