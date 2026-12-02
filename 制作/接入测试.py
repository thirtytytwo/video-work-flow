from pathlib import Path
import subprocess
import json
import uuid
import numpy as np
from scipy.io import wavfile
import pyJianYingDraft as d
import imageio_ffmpeg

root=Path(__file__).resolve().parents[1]
assets=root/".lab/pilot"
drafts=root/"制作/草稿"
drafts.mkdir(exist_ok=True)
ff=imageio_ffmpeg.get_ffmpeg_exe()
for n,bg,fg in [('A','243c37','f4b777'),('B','c5563c','fff0cb'),('B2','366b69','fff0cb')]:
    path=assets/(n+'.mp4')
    if path.exists(): continue
    # A moving grid and a 150 ms flash at local second 3 calibrate playback.
    filt=f"drawgrid=w=80:h=80:t=2:c=white@0.12,drawbox=x=0:y=0:w=iw:h=ih:c=white:t=fill:enable='between(t,3,3.15)'"
    subprocess.run([ff,'-loglevel','error','-f','lavfi','-i',f'color=c=0x{bg}:s=1280x720:r=60:d=9','-f','lavfi','-i',f'color=c=0x{fg}:s=100x100:r=60:d=9','-filter_complex',f"[0:v]{filt}[bg];[bg][1:v]overlay=x='80+110*t':y=310",'-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',str(path)],check=True)
sr=48000
x=np.zeros(sr*15)
for t in (3,10):
    a=np.arange(5760)/sr
    x[t*sr:t*sr+len(a)]=0.37*np.sin(2*np.pi*1200*a)*np.hanning(len(a))
wavfile.write(assets/'pulse.wav',sr,(x*32767).astype('int16'))
def track(s,kind,name): return s.append_track(d.TrackSpec(kind,name))
def r(start,duration): return d.Timerange(round(start*1e6),round(duration*1e6))
name='爱艺实验-P15-v1'
s=d.DraftFolder(str(drafts)).create_draft(name,3840,2160,60)
v=track(s,d.TrackType.video,'双镜头')
a=track(s,d.TrackType.audio,'校准音')
vo=track(s,d.TrackType.audio,'试读')
sub=track(s,d.TrackType.text,'独立字幕')
for n,start,length in [('A',0,7),('B',7,8)]:
    s.add_segment(d.VideoSegment(str(assets/(n+'.mp4')),r(start,length),source_timerange=r(0,length)),v)
s.add_segment(d.AudioSegment(str(assets/'pulse.wav'),r(0,15)),a)
speech=root/'制作/配音/v+0/00.wav'
_,samples=wavfile.read(speech)
dur=len(samples)/sr
s.add_segment(d.AudioSegment(str(speech),r(4,dur)),vo)
s.add_segment(d.TextSegment('朋友说，今天好累。你会怎么回？',r(4,dur),style=d.TextStyle(size=6,align=1),clip_settings=d.ClipSettings(transform_y=-0.72)),sub)
s.save()
meta=drafts/name/'draft_meta_info.json'
obj=json.loads(meta.read_text('utf8'))
obj.update(draft_name=name,draft_id=str(uuid.uuid4()).upper(),tm_duration=15000000)
meta.write_text(json.dumps(obj,ensure_ascii=False),'utf8')
print(name,len(s.tracks))
