"""Construct the 48 kHz score and align caption boundaries to the recorded utterances."""
import json,re
from pathlib import Path
from difflib import SequenceMatcher
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

here=Path(__file__).resolve().parent
dest=here/'配音/take1'; sr=48000
lines=json.loads((here/'台词.json').read_text('utf8'))
starts=[.28,2.34,6.40,10.34,13.64,16.23,18.38,23.73,26.96,30.32,35.40]
groups=[
 ['她说，今天好累。'],
 ['你正想给个建议，','却看见她垂下了眼睛。'],
 ['弗洛姆在《爱的艺术》里说，','爱是可以练习的。'],
 ['你扣下手机，','问她，想聊聊吗？'],
 ['她摇摇头。'],
 ['你陪她听了一会儿雨。'],
 ['关心，是留意她的疲惫。','尊重，是让她自己选。'],
 ['过了一会儿，','她把空杯推了过来。'],
 ['你提起壶，','给她续上茶。'],
 ['肯花时间了解她，','也愿意回应她的需要。'],
 ['这份责任，','就藏在一杯茶里。'],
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
    if i==7:
        # 10 ms waveform inspection: the second clause first rises at 1.05 s.
        cuts[1]=ft(1.05)
    cuts.append(len(audio)/sr)
    for j,t in enumerate(group):cues.append([ft(start+cuts[j]),ft(start+cuts[j+1]),t])
    review.append(dict(section=section,text=line,asr=''.join(w.word for w in words),start=start,seconds=len(audio)/sr,gain=round(float(gain),3),boundaries=cuts,words=[[w.word,w.start,w.end] for w in words]))
wavfile.write(dest/'旁白.wav',sr,(np.clip(speech,-1,1)*32767).astype('<i2'))
(dest/'时间表.json').write_text(json.dumps(dict(lines=review,captions=cues),ensure_ascii=False,indent=2),'utf8')
def stamp(t):
    ms=round(t*1000);return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
srt='\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}' for i,(a,b,text) in enumerate(cues,1))+'\n'
(here.parent/'交付/窗边的雨.srt').write_text(srt,'utf-8-sig')
print([(r['start'],r['seconds'],r['asr']) for r in review],flush=True)
