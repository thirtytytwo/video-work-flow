"""Decode the actual deliverables. Check every video timestamp, image luminance and audio timing."""
import hashlib,json,re,subprocess,sys
from fractions import Fraction
from pathlib import Path
import av,imageio_ffmpeg,numpy as np
from PIL import Image,ImageDraw
from scipy.io import wavfile
from scipy.signal import correlate,resample_poly

here=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve(); name=sys.argv[2]
evidence=here/'证据';ff=imageio_ffmpeg.get_ffmpeg_exe()
with av.open(str(src)) as c:
    v=c.streams.video[0];v.thread_type='AUTO'; audio=c.streams.audio[0]
    vinfo=dict(codec=v.codec_context.name,width=v.width,height=v.height,timebase=str(v.time_base),fps=str(v.average_rate),bitrate=v.codec_context.bit_rate,pixel_format=v.codec_context.format.name)
    ainfo=dict(codec=audio.codec_context.name,sample_rate=audio.codec_context.sample_rate,channels=audio.codec_context.channels,bitrate=audio.codec_context.bit_rate)
    pts=[];dark=[];still=[];picked={};old=None;run=0;longest=0
    targets=[0,120,437,438,667,708,748,923,924,1240,1331,1332,1500,1661,1662,1872,2074,2075,2260,2399]
    for i,f in enumerate(c.decode(v)):
        pts.append(Fraction(f.pts)*f.time_base)
        small=f.reformat(width=96,height=54,format='rgb24').to_ndarray()
        if small.max()<20:dark.append(i)
        if old is not None and np.array_equal(small,old):run+=1
        else: longest=max(longest,run);run=0
        old=small
        if i in targets:picked[i]=f.reformat(width=448,height=252,format='rgb24').to_image()
    longest=max(longest,run)
    duration=float(pts[-1]+1/v.average_rate)
    increments={str(j-i) for i,j in zip(pts,pts[1:])}
assert len(pts)==2400 and increments=={'1/60'} and pts[0]==0 and not dark
assert vinfo['codec']=='h264' and ainfo['codec']=='aac'
board=Image.new('RGB',(448*4,280*((len(picked)+3)//4)), '#203e38');draw=ImageDraw.Draw(board)
for k,(i,im) in enumerate(picked.items()):
    x=k%4*448;y=k//4*280
    board.paste(im,(x,y));draw.text((x+9,y+255),f'{i/60:06.3f} s  |  frame {i}',fill='#fff4da')
board.save(evidence/(name+'-frames.jpg'),quality=92)
def audiofile(path):
    data=subprocess.check_output([ff,'-v','error','-i',str(path),'-vn','-ac','1','-ar','16000','-f','f32le','-'])
    return np.frombuffer(data,dtype='<f4')
samples=audiofile(src);narr=audiofile(here/'配音/v2/旁白.wav')
align=[]
for t in (1,5,11,18,24,31,36):
    lo=int((t-.3)*16000); a=samples[lo:int((t+2.3)*16000)]
    b=narr[t*16000:(t+2)*16000];cc=correlate(a,b,mode='valid',method='fft')
    best=int(np.argmax(cc));piece=a[best:best+len(b)]
    align.append(dict(at=t,offset_ms=round((lo+best-t*16000)/16,2),correlation=round(float(np.corrcoef(piece,b)[0,1]),3)))
vol=subprocess.run([ff,'-hide_banner','-nostats','-i',str(src),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True).stderr.decode(errors='replace')
summary=vol.rsplit('Summary:',1)[-1]
result=dict(file=src.name,bytes=src.stat().st_size,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),video=vinfo,audio=ainfo,duration=duration,frames=len(pts),pts_increments=sorted(increments),black_frames=dark,max_equal_downsampled_frames=longest,voice_alignment=align,loudness=summary.strip(),audio_duration_s=round(len(samples)/16000,3))
(evidence/(name+'-qc.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
print(json.dumps(result,ensure_ascii=False),flush=True)
