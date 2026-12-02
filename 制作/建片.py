"""Create independent scene drafts and assemble their exact track data into a master."""
import copy,json,math,os,shutil,sys,uuid
from pathlib import Path
import pyJianYingDraft as d

here=Path(__file__).resolve().parent
drafts=here/'草稿'; art=here/'动效库'; voice=here/'配音/v2'
timing=json.loads((voice/'时间表.json').read_text('utf8'))
names=['Opening','Care','Listen','Respect','Respond','Close']
frames=[438,486,408,330,413,325]
titles=['爱的艺术','关心','了解','尊重','责任','下次同桌时']
details=['是什么？','看见她的疲惫','听她怎么说','让安静留一会儿','回应她的需要','从放下手机开始']
def uid():return str(uuid.uuid4()).upper()
def us(fr):return round(fr*1e6/60)
def r(a,b):return d.Timerange(us(a),us(b)-us(a))
def rgb(h):return tuple(int(h[k:k+2],16)/255 for k in (0,2,4))
def savejson(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),'utf8')
def readjson(path):return json.loads(path.read_text('utf8'))
def text(s,track,value,span,size,xy,color,bold=False):
    seg=d.TextSegment(value,span,style=d.TextStyle(size=size,bold=bold,color=rgb(color),align=1),clip_settings=d.ClipSettings(transform_x=xy[0],transform_y=xy[1]))
    s.add_segment(seg,track)
def make(name,indices):
    folder=d.DraftFolder(str(drafts)); s=folder.create_draft(name,3840,2160,60)
    def add(typ,n):return s.append_track(d.TrackSpec(typ,n))
    v=add(d.TrackType.video,'餐桌动效'); a=add(d.TrackType.audio,'中文口播'); mus=add(d.TrackType.audio,'原创配乐')
    title=add(d.TrackType.text,'标题'); detail=add(d.TrackType.text,'题注'); sub=add(d.TrackType.text,'口播字幕')
    start=sum(frames[:indices[0]]); end=sum(frames[:indices[-1]+1]);local=0
    for i in indices:
        n=frames[i]; span=r(local,local+n)
        s.add_segment(d.VideoSegment(str(art/(names[i]+'.mp4')),span,source_timerange=r(0,n)),v)
        col='f8efd9' if i==3 else '233e38'
        text(s,title,titles[i],span,15.8,(-.574,.112),col,True)
        text(s,detail,details[i],span,6.8,(-.574,-.159),col)
        local+=n
    for file,tr in [('旁白.wav',a),('同桌.wav',mus)]:
        s.add_segment(d.AudioSegment(str(voice/file),r(0,end-start),source_timerange=r(start,end)),tr)
    for a,b,cue in timing['captions']:
        left=round(a*60);right=round(b*60)
        if right<=start or left>=end:continue
        i=next(i for i in indices if left<sum(frames[:i+1]))
        text(s,sub,cue,r(max(0,left-start),min(end,right)-start),5.25,(0,-.793),'f8efd9' if i==3 else '233e38')
    s.save()
    p=drafts/name
    meta=readjson(p/'draft_meta_info.json');meta.update(draft_name=name,draft_id=uid(),tm_duration=us(end-start))
    savejson(p/'draft_meta_info.json',meta)
    return p
def revision(source,name,replace):
    output=drafts/name;shutil.copytree(source,output,ignore=shutil.ignore_patterns('.locked'))
    meta=readjson(output/'draft_meta_info.json');meta.update(draft_name=name,draft_id=uid(),draft_fold_path=str(output).replace('\\','/'))
    savejson(output/'draft_meta_info.json',meta)
    p=output/'draft_content.json';data=readjson(p);data['id']=uid()
    for item in data['materials']['videos']:
        stem=Path(item['path']).stem
        if stem in replace:
            item['path']=str(art/(stem+'-v2.mp4'));item['material_name']=stem+'-v2.mp4'
    for item in data['materials']['texts']:
        body=json.loads(item['content']);label=body['text']
        if label in titles:
            for style in body['styles']:
                style['font']={'path':'C:/Windows/Fonts/NotoSerifSC-VF.ttf','id':''}
                style['size']=11.0 if label=='下次同桌时' else 13.8
            item['font_path']='C:/Windows/Fonts/NotoSerifSC-VF.ttf'
        item['content']=json.dumps(body,ensure_ascii=False)
    savejson(p,data)
    return output
if __name__=='__main__':
    if sys.argv[1]=='v1':
        for i in range(6): make(f'爱艺-S{i+1:02}-v1',[i])
        make('爱艺-同桌-v1',list(range(6)))
    if sys.argv[1]=='v2':
        for i in range(6):revision(drafts/f'爱艺-S{i+1:02}-v1',f'爱艺-S{i+1:02}-v2',{'Care','Respond'})
        current=Path.home()/'AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft/爱艺-同桌-v1'
        revision(current,'爱艺-同桌-v2',{'Care','Respond'})
