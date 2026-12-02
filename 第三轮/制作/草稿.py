"""Apply the selected visual style to a copy of a Jianying timeline."""
from pathlib import Path
import copy,json,shutil,sys,time,uuid
import av
here=Path(__file__).resolve().parent
root=here.parents[1]
library=Path.home()/'AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft'
old=root/'第二轮/制作/草稿'
local=here/'草稿';local.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text('utf8'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')),'utf8')
def uid():return str(uuid.uuid4()).upper()
def us(frame):return round(frame*1e6/60)
def rgb(h):return [int(h[j:j+2],16)/255 for j in [0,2,4]]
style=read(here/'风格选择.json')
timing=read(root/'第二轮/制作/配音/take1/时间表.json')
keywords=dict(zip([v[2] for v in timing['captions']],style['captionKeywords']))
def build(src,name,clip,start=0,proof=False):
    # Only project files carry state needed on a new draft; thumbnails belong to the old film.
    dest=local/name;dest.mkdir()
    v=read(src/'draft_content.json');meta=read(src/'draft_meta_info.json')
    v['id']=uid()
    with av.open(str(clip)) as c:
        vs=c.streams.video[0];w,h=vs.width,vs.height;assert vs.frames==2400
    mats=v['materials'];vm=copy.deepcopy(mats['videos'][0]);vm.update(id=uid(),path=clip.as_posix(),material_name=clip.name,width=w,height=h,duration=40000000)
    mats['videos']=[vm]
    tr=next(t for t in v['tracks'] if t['type']=='video');tr['name']='金线动效'
    for seg in tr['segments']:
        target=seg['target_timerange'];begin=start+round(target['start']*60/1e6)
        seg['material_id']=vm['id'];seg['source_timerange']={'start':us(begin),'duration':target['duration']}
    for m in mats['texts']:
        body=json.loads(m['content']);line=body['text'];word=keywords[line];a=line.index(word);b=a+len(word)
        font='C:/Windows/Fonts/NotoSerifSC-VF.ttf';m.update(font_path=font,font_name='Noto Serif SC')
        source=body['styles'][0];runs=[]
        for lo,hi,gold in [(0,a,False),(a,b,True),(b,len(line),False)]:
            if lo==hi:continue
            s=copy.deepcopy(source);s.update(range=[lo,hi],size=6.45 if proof else 6.85,bold=False,font={'path':font,'id':''},strokes=[])
            s['fill']['content']['solid']['color']=rgb('c9a35b' if gold and proof else 'eccc8c' if gold else 'ece4d4')
            runs.append(s)
        body['styles']=runs;m['content']=json.dumps(body,ensure_ascii=False)
    meta.update(draft_id=uid(),draft_name=name,draft_fold_path=(library/name).as_posix(),tm_duration=v['duration'],tm_draft_create=int(time.time()*1e6),tm_draft_modified=int(time.time()*1e6))
    write(dest/'draft_content.json',v);write(dest/'draft_meta_info.json',meta)
    shutil.copytree(dest,library/name)
def base(name):return library/name if (library/name/'draft_content.json').exists() else old/name
if __name__=='__main__':
    if sys.argv[1]=='proof':
        build(base('窗边听雨-第二轮-校字定稿'),'金线-第三轮-样片',here/'初剪底片.mp4',proof=True)
    if sys.argv[1]=='final':
        clip=here/'金线底片.mp4'
        for i,start in enumerate([0,385,810,1410,1810],1):
            parent=f'窗边听雨-段{i:02}'+('-校字' if i==4 else '')
            build(base(parent),f'金线-第三轮-段{i:02}',clip,start)
        build(library/'金线-第三轮-样片','金线-第三轮-定稿',clip)
