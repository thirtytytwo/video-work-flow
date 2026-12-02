import importlib,shutil
from pathlib import Path
h=importlib.import_module('剪映时间线')
def revise(source,name,local_start):
    dst=h.local/name
    shutil.copytree(source,dst,ignore=shutil.ignore_patterns('.locked'))
    p=dst/'draft_content.json';v=h.read(p);v['id']=h.uid()
    t=next(t for t in v['tracks'] if t['type']=='text')
    previous,following=[s for s in t['segments'] if s['target_timerange']['start'] in (h.us(1424-local_start),h.us(1477-local_start)) or abs(s['target_timerange']['start']-h.us(1477-local_start))<=1]
    a,b=previous['target_timerange'],following['target_timerange']
    new=h.us(1487-local_start);end=b['start']+b['duration']
    a['duration']=new-a['start'];b['start']=new;b['duration']=end-new
    h.dump(p,v);h.install(dst)
if __name__=='__main__':
    revise(h.library/'窗边听雨-段04','窗边听雨-段04-校字',1410)
    revise(h.library/'窗边听雨-第二轮-精剪','窗边听雨-第二轮-校字定稿',0)
