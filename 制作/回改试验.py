"""Duplicate the last application-saved draft. Preserve native fields and the hand-trim."""
import json,shutil,uuid,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
library=Path.home()/'AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft'
src=library/'爱艺实验-P15-v1';name='爱艺实验-P15-v2'
dst=root/'制作/草稿'/name
shutil.copytree(src,dst,ignore=shutil.ignore_patterns('.locked'))
def read(p):return json.loads(p.read_text('utf8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),'utf8')
project=read(dst/'draft_content.json')
track=next(t for t in project['tracks'] if t['type']=='video')
cut=track['segments'][1]['target_timerange']['start']
assert cut!=7000000 and cut==track['segments'][0]['target_timerange']['duration']
meta=read(dst/'draft_meta_info.json');meta.update(draft_name=name,draft_id=str(uuid.uuid4()).upper(),draft_fold_path=str(library/name).replace('\\','/'))
save(dst/'draft_meta_info.json',meta)
project['id']=str(uuid.uuid4()).upper()
save(dst/'draft_content.json',project)
shutil.copytree(dst,library/name)
print('native cut retained',cut,'source sha256',hashlib.sha256((src/'draft_content.json').read_bytes()).hexdigest())
