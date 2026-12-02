from pathlib import Path
from fractions import Fraction
import json,hashlib,subprocess
import numpy as np,av,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
root=here.parents[1];ev=here.parent/'证据';out=here.parent/'交付'
v2=root/'第二轮/交付/爱的艺术是什么-第二轮.mp4';v3=out/'爱的艺术是什么-第三轮.mp4'
read=lambda p:json.loads(p.read_text('utf8'))
def frame(container,num):
    v=container.streams.video[0];container.seek(int(Fraction(num,60)/v.time_base),stream=v)
    return next(img for img in container.decode(v) if round(img.pts*img.time_base*60)>=num)
def tracklist(d):
    return {t['name']:[s['target_timerange'] for s in t['segments']] for t in d['tracks'] if t['type']!='video'}
old=read(root/'第二轮/制作/草稿/窗边听雨-第二轮-校字定稿/draft_content.json')
new=read(here/'草稿/金线-第三轮-定稿/draft_content.json')
assert tracklist(old)==tracklist(new)
cuts=lambda d:[s['target_timerange'] for t in d['tracks'] if t['type']=='video' for s in t['segments']]
assert cuts(old)==cuts(new)
a=(root/'第二轮/交付/窗边的雨.srt').read_bytes();b=(out/'爱的艺术是什么-第三轮.srt').read_bytes();assert a==b
def pcm(p):
    return np.frombuffer(subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-i',str(p),'-vn','-ac','2','-ar','44100','-f','s16le','-']),dtype='<i2')
aa,bb=pcm(v2),pcm(v3);assert len(aa)==len(bb)
corr=float(np.corrcoef(aa,bb)[0,1])
cues=read(root/'第二轮/制作/配音/take1/时间表.json')['captions'];counts=[]
with av.open(str(v3)) as c:
    for st,en,txt in cues:
        f=frame(c,round((st+en)*30)).reformat(width=960,height=540,format='rgb24').to_ndarray()[440:530,120:840].astype('int16')
        r,g,b=f[:,:,0],f[:,:,1],f[:,:,2]
        gold=(r>120)&(r-b>52)&(r-g>13)
        cream=(r>147)&(r-b<45)&(r-b>0)
        counts.append([txt,int(gold.sum()),int(cream.sum())])
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
board=Image.new('RGB',(1320,3*285),'#191713');dr=ImageDraw.Draw(board)
targets=[(3.1,'建议将出口'),(14.2,'摇头'),(28.9,'续茶')]
with av.open(str(v2)) as left,av.open(str(v3)) as right:
    for i,(t,label) in enumerate(targets):
        for j,c in enumerate([left,right]):
            im=frame(c,round(t*60)).reformat(width=600,height=338,format='rgb24').to_image().resize((480,270))
            board.paste(im,(325+j*485,i*285))
        dr.text((20,i*285+85),label,font=font,fill='#ece4d4')
        dr.text((20,i*285+119),f'{t:.1f} s   /   第二轮 → 第三轮',font=font,fill='#c9a35b')
board.save(ev/'同声同帧对照.jpg',quality=91)
data=dict(srt_sha256=hashlib.sha256(a).hexdigest(),cuts=len(cuts(new)),unmodified_track_names=list(tracklist(new)),decoded_audio_corr=corr,audio_pcm_equal=bool(np.array_equal(aa,bb)),subtitle_pixels=counts)
(ev/'两轮对照测量.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
print('音轨相关系数',corr,'金色字像素最少',min(x[1] for x in counts),'米白字像素最少',min(x[2] for x in counts))
