import json,os,shutil,sys,time,uuid
from pathlib import Path
import pyJianYingDraft as d
here=Path(__file__).resolve().parent
root=here.parents[1]
local=here/'草稿'
local.mkdir(exist_ok=True)
library=Path.home()/'AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft'
voice=here/'配音/take1'
timing=json.loads((voice/'时间表.json').read_text('utf8'))
initial=[0,207,385,620,810,980,1410,1600,1810,2110,2400]
final=[0,207,385,620,693,810,980,1410,1600,1810,2110,2400]
def us(f):return round(f*1000000/60)
def span(a,b):return d.Timerange(us(a),us(b)-us(a))
def read(p):return json.loads(p.read_text('utf8'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),'utf8')
def uid():return str(uuid.uuid4()).upper()
def draft(name,clip,bounds,start,end,subsize):
    s=d.DraftFolder(str(local)).create_draft(name,3840,2160,60)
    vt=s.append_track(d.TrackSpec(d.TrackType.video,'窗边手绘分镜'))
    for a,b in zip(bounds,bounds[1:]):
        if a<start or b>end:continue
        s.add_segment(d.VideoSegment(str(clip),span(a-start,b-start),source_timerange=span(a,b)),vt)
    for namewav in ['旁白','窗外的雨','桌上拟音']:
        at=s.append_track(d.TrackSpec(d.TrackType.audio,namewav))
        s.add_segment(d.AudioSegment(str(voice/(namewav+'.wav')),span(0,end-start),source_timerange=span(start,end)),at)
    st=s.append_track(d.TrackSpec(d.TrackType.text,'口播字幕'))
    for a,b,line in timing['captions']:
        a=max(start,round(a*60));b=min(end,round(b*60))
        if a>=b:continue
        edge=d.TextBorder(color=(.974,.932,.835),width=24,alpha=.95) if subsize>6 else None
        s.add_segment(d.TextSegment(line,span(a-start,b-start),style=d.TextStyle(size=subsize,color=(.19,.155,.133),align=1),border=edge,clip_settings=d.ClipSettings(transform_y=-.79)),st)
    s.save()
    return local/name
def install(path):
    meta=path/'draft_meta_info.json'
    obj=read(meta);obj.update(draft_name=path.name,draft_id=uid(),draft_fold_path=str(library/path.name).replace('\\','/'),tm_draft_modified=int(time.time()*1e6),tm_duration=read(path/'draft_content.json')['duration'])
    dump(meta,obj)
    shutil.copytree(path,library/path.name,ignore=shutil.ignore_patterns('.locked'))
def main():
    mode=sys.argv[1]
    if mode=='v1':
        install(draft('窗边听雨-第二轮-初剪',root/'.lab/round2/初版画面.mp4',initial,0,2400,5.15));return
    clip=here/'窗边-画面.mp4'
    for index,(a,b) in enumerate([(0,385),(385,810),(810,1410),(1410,1810),(1810,2400)],1):
        draft(f'窗边听雨-段{index:02}',clip,final,a,b,6.35)
    name='窗边听雨-第二轮-定稿'
    new=draft(name,clip,final,0,2400,6.35)
    # Preserve the latest application save as parent; replace precisely the revised cuts,
    # corresponding material dictionary and subtitle size. Retain untouched audio tracks.
    old=library/'窗边听雨-第二轮-初剪'/'draft_content.json'
    source=read(old); target=read(new/'draft_content.json')
    for i,track in enumerate(source['tracks']):
        if track['type'] in ('video','text'):
            source['tracks'][i]=next(v for v in target['tracks'] if v['type']==track['type'])
    preserve=set()
    for tr in source['tracks']:
        if tr['type']=='audio':
            for seg in tr['segments']:preserve.update([seg['material_id'],*seg['extra_material_refs']])
    for k,entries in target['materials'].items():
        if not isinstance(entries,list):continue
        kept=[v for v in source['materials'].get(k,[]) if isinstance(v,dict) and v.get('id') in preserve]
        needed={a for tr in target['tracks'] if tr['type']!='audio' for seg in tr['segments'] for a in [seg['material_id'],*seg['extra_material_refs']]}
        source['materials'][k]=kept+[v for v in entries if isinstance(v,dict) and v.get('id') in needed]
    source['id']=uid()
    dump(new/'draft_content.json',source)
    install(new)
if __name__=='__main__':main()
