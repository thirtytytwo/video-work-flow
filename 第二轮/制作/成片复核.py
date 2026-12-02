"""Measure the exported subtitle ink against the unlettered plate and align its mix."""
from pathlib import Path
from fractions import Fraction
import json,hashlib,subprocess,re
import numpy as np,av,imageio_ffmpeg
from PIL import Image,ImageDraw
from scipy.signal import correlate
base=Path(__file__).resolve().parent
dst=base.parent/'证据';src=base.parent/'交付/爱的艺术是什么-第二轮.mp4'
plate=base/'窗边-画面.mp4';vox=base/'配音/take1'
timing=json.loads((vox/'时间表.json').read_text('utf8'))
cues=timing['captions']
def parse_stamp(st):
    h,m,s,ms=map(int,re.split('[:,]',st))
    return round((h*3600+m*60+s+ms/1000)*60)
blocks=(base.parent/'交付/窗边的雨.srt').read_text('utf-8-sig').strip().split('\n\n')
parsed=[]
for i,block in enumerate(blocks,1):
    idx,times,caption=block.splitlines();assert int(idx)==i
    a,b=times.split(' --> ');parsed.append([parse_stamp(a),parse_stamp(b),caption])
assert parsed==[[round(a*60),round(b*60),s] for a,b,s in cues]
ff=imageio_ffmpeg.get_ffmpeg_exe()
def raw(p):
    return subprocess.Popen([ff,'-v','error','-threads','5','-i',str(p),'-map','0:v:0','-an','-vf','scale=640:360:flags=area','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
def samples(p):
    return np.frombuffer(subprocess.check_output([ff,'-v','error','-i',str(p),'-vn','-ac','1','-ar','16000','-f','f32le','-']),'<f4').astype(float)
def readf(pipe):
    b=pipe.stdout.read(640*360)
    return np.frombuffer(b,np.uint8).reshape(360,640) if b else None
with av.open(str(src)) as c:
    v=c.streams.video[0];a=c.streams.audio[0]
    codec=dict(video=v.codec_context.name,w=v.width,h=v.height,fps=str(v.average_rate),audio=a.codec_context.name,bitrate=v.codec_context.bit_rate)
    pts=sorted(Fraction(p.pts)*p.time_base for p in c.demux(v) if p.pts is not None)
assert pts==[Fraction(i,60) for i in range(2400)]
pr,fi=raw(plate),raw(src)
insert=None
replacement={693:('问句切回',810),2110:('茶杯收束',2400)}
masks=[];black=[];labs=[]
for i in range(2400):
    a,b=readf(pr),readf(fi)
    if i in replacement:
        name,end=replacement[i];insert=raw(base/(name+'.mp4'))
    if insert is not None:
        a=readf(insert)
        if i+1==end:
            assert readf(insert) is None and insert.wait()==0
            insert=None
    if a is None or b is None:raise RuntimeError('short render at '+str(i))
    if np.max(b)<25:black.append(i)
    delta=a[290:355,60:580].astype('int16')-b[290:355,60:580].astype('int16')
    masks.append(np.packbits(delta>38,axis=None))
assert readf(pr) is None and readf(fi) is None and pr.wait()==0 and fi.wait()==0
mask=np.array(masks);lut=np.array([int(i).bit_count() for i in range(256)])
protos=[mask[(round(a*60)+round(b*60))//2] for a,b,_ in cues]
counts=lut[mask].sum(1)
scores=np.stack([lut[mask&p].sum(1)/np.maximum(1,lut[mask|p].sum(1)) for p in protos],axis=1)
label=scores.argmax(axis=1)+1
label[counts<35]=0
expected=np.zeros(2400,int);results=[]
for j,(a,b,s) in enumerate(cues,1):
    lo,hi=round(a*60),round(b*60)
    expected[lo:hi]=j
    hits=np.flatnonzero(label==j)
    results.append(dict(text=s,expected=[lo,hi],observed=[int(hits[0]),int(hits[-1])+1] if len(hits) else [],median_ink_pixels=int(np.median(counts[lo:hi])),min_iou=round(float(np.min(scores[lo:hi,j-1])),3)))
errors=np.flatnonzero(label!=expected).tolist()
sr=16000
y=samples(src);narr=samples(vox/'旁白.wav');rain=samples(vox/'窗外的雨.wav');foley=samples(vox/'桌上拟音.wav')
def align(ref,state,a,b):
    left=max(0,int((a-.14)*sr));at=int(a*sr);stop=int(b*sr)
    templ=ref[at:stop];space=state[left:min(len(state),stop+int(.14*sr))]
    pos=int(np.argmax(correlate(space,templ,mode='valid',method='fft')));actual=left+pos
    return dict(offset_ms=round((actual-at)*1000/sr,3),corr=round(float(np.corrcoef(templ,space[pos:pos+len(templ)])[0,1]),4))
voice=[dict(start=r['start'],text=r['text'],**align(narr,y,r['start'],r['start']+r['seconds'])) for r in timing['lines']]
shift=round(np.median([r['offset_ms'] for r in voice])*sr/1000)
bank=np.stack([narr,rain,foley],axis=1)
if shift<0:yp=y[:len(narr)+shift];bank=bank[-shift:-shift+len(yp)]
else:yp=y[shift:shift+len(narr)];bank=bank[:len(yp)]
gain=np.linalg.lstsq(bank[::3],yp[::3],rcond=None)[0]
resid=y.copy()
for column,arr in enumerate([narr,rain]):
    j=max(0,shift);k=max(0,-shift);ln=min(len(arr)-k,len(y)-j)
    resid[j:j+ln]-=gain[column]*arr[k:k+ln]
events=json.loads((vox/'拟音时点.json').read_text('utf8'))
for e,span in zip(events,[.19,.85,.30,1.45,.23]):
    e.update(align(foley,resid,e['seconds'],e['seconds']+span))
def rms(t0,t1):return round(float(20*np.log10(np.sqrt(np.mean(y[int(t0*sr):int(t1*sr)]**2))+1e-12)),2)
numbers=[72,184,285,484,653,733,857,937,1195,1535,1657,1739,1935,2223,2381]
board=Image.new('RGB',(1200,5*250),'#ede5d5');dr=ImageDraw.Draw(board)
with av.open(str(src)) as c:
    v=c.streams.video[0];v.thread_type='AUTO'
    for j,fnum in enumerate(numbers):
        c.seek(int((fnum/60)/float(v.time_base)),stream=v,backward=True)
        frame=next(f for f in c.decode(v) if round(f.pts*f.time_base*60)>=fnum)
        im=frame.reformat(width=400,height=225,format='rgb24').to_image()
        x=j%3*400;yy=j//3*250;board.paste(im,(x,yy));dr.text((x+9,yy+229),f'{fnum/60:05.2f} s    F{fnum:04d}',fill='#483f3a')
board.save(dst/'成片逐镜.jpg',quality=92)
report=dict(file=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),codec=codec,frames=len(pts),duration=40,step='1/60',black=black,captions=results,wrong_frames=errors,voice=voice,mix_gain=gain.tolist(),foley=events,rain_only_dbfs=rms(14.67,16.18),last_half_second_dbfs=rms(39.5,40))
(dst/'成片测量.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print(dict(frames=len(pts),cue_error_count=len(errors),first_errors=errors[:15],voice=voice[0],foley=events,black=black),flush=True)
