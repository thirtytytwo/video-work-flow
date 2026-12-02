from pathlib import Path
import copy,importlib,json,shutil
from uuid import uuid4
import av
helpers=importlib.import_module('剪映时间线')
here=helpers.here
def swap(draft,shots):
    p=draft/'draft_content.json';data=helpers.read(p)
    track=next(t for t in data['tracks'] if t['type']=='video')
    materials=data['materials']['videos']
    for i,name,frames in shots:
        seg=track['segments'][i]
        orig=next(m for m in materials if m['id']==seg['material_id'])
        video=here/(name+'.mp4')
        with av.open(str(video)) as container:assert container.streams.video[0].frames==frames
        m=copy.deepcopy(orig)
        m.update(id=str(uuid4()).upper(),path=str(video).replace('\\','/'),material_name=video.name,duration=helpers.us(frames))
        materials.append(m);seg['material_id']=m['id']
        seg['source_timerange']={'start':0,'duration':helpers.us(frames)}
    data['id']=str(uuid4()).upper()
    helpers.dump(p,data)
if __name__=='__main__':
    for i in range(1,6):
        segment=helpers.local/f'窗边听雨-段{i:02}'
        if i==2:swap(segment,[(-1,'问句切回',117)])
        if i==5:swap(segment,[(-1,'茶杯收束',290)])
        helpers.install(segment)
    dst=helpers.local/'窗边听雨-第二轮-精剪'
    shutil.copytree(helpers.library/'窗边听雨-第二轮-定稿',dst,ignore=shutil.ignore_patterns('.locked'))
    swap(dst,[(4,'问句切回',117),(-1,'茶杯收束',290)])
    helpers.install(dst)
