import json,re,hashlib
from pathlib import Path
import av,numpy as np
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent
e=here/'证据'; output=here.parent/'交付'; master=output/'爱的艺术是什么-4K60.mp4'
def load(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def timeline(p):return load(p/'draft_content.json')
def span(t):return [(s['target_timerange']['start'],s['target_timerange']['duration']) for s in t['segments']]
def video(t):return next(tr for tr in t['tracks'] if tr['type']=='video')
def as_ms(txt):
    h,m,s,ms=map(int,re.split('[:,]',txt));return (h*3600+m*60+s)*1000+ms
draft=timeline(here/'剪映保存件/爱艺-同桌-v2')
native=next(tr for tr in draft['tracks'] if tr['name']=='口播字幕')
texts={m['id']:json.loads(m['content'])['text'] for m in draft['materials']['texts']}
srt=(output/'爱的艺术是什么.srt').read_text('utf-8-sig').strip().split('\n\n')
assert len(srt)==len(native['segments'])==20
errors=[]
for block,seg in zip(srt,native['segments']):
    _,period,caption=block.splitlines(); a,b=(as_ms(t) for t in period.split(' --> ')); r=seg['target_timerange']
    errors.extend([abs(a-r['start']/1000),abs(b-(r['start']+r['duration'])/1000)])
    assert caption==texts[seg['material_id']]
assert max(errors)<.51
source=timeline(here/'剪映保存件/爱艺实验-P15-v1'); copy=timeline(here/'剪映保存件/爱艺实验-P15-v2')
assert span(video(source))==span(video(copy))==[(0,6550000),(6550000,8000000)]
def media(t):
    mats={m['id']:Path(m['path']).name for m in t['materials']['videos']}
    return [mats[s['material_id']] for s in video(t)['segments']]
assert media(source)==['A.mp4','B.mp4'] and media(copy)==['A.mp4','B2.mp4']
assert all(tr['attribute']==0 for tr in draft['tracks'])
assert sha(master)==sha(output/'平台上传/B站-横屏4K60.mp4')
assert sha(master)==sha(Path.home()/'Videos/爱艺-同桌-v2.mp4')
tracks=[(tr['name'],len(tr['segments'])) for tr in draft['tracks']]
board=Image.new('RGB',(288*3,185*2),'#233e38');draw=ImageDraw.Draw(board)
scene_data=[]
assembly=[]
native_library=Path.home()/'AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft'
def items(data,name):
    track=next(t for t in data['tracks'] if t['name']==name)
    if track['type']=='text':
        labels={m['id']:json.loads(m['content'])['text'] for m in data['materials']['texts']}
    else:
        key='videos' if track['type']=='video' else 'audios'
        labels={m['id']:Path(m['path']).name for m in data['materials'][key]}
    return [(round(s['target_timerange']['start']*60/1e6),round(s['target_timerange']['duration']*60/1e6),labels[s['material_id']]) for s in track['segments']]
offset=0
for i in range(1,7):
    tr=timeline(here/f'草稿/爱艺-S{i:02}-v2'); measurements=load(e/f'scene-{i:02}.json')
    assert tr['duration']>0 and measurements['peak']>.01 and measurements['frames']>=15
    sheet=Image.open(e/f'scene-{i:02}.jpg');j=2;x=i-1
    board.paste(sheet.crop((288*j,0,288*(j+1),162)),(288*(x%3),185*(x//3)))
    draw.text((288*(x%3)+8,185*(x//3)+165),f'S{i:02} | {tr["duration"]/1e6:.3f} s',fill='white')
    scene_data.append([i,tr['duration']/1e6,measurements['frames'],round(measurements['peak'],3)])
    actual=timeline(native_library/f'爱艺-S{i:02}-v2')
    n=round(actual['duration']*60/1e6)
    for track in ('餐桌动效','标题','题注','口播字幕'):
        expected=[(s-offset,d,asset) for s,d,asset in items(draft,track) if offset<=s<offset+n]
        assert expected==items(actual,track),(i,track,expected,items(actual,track))
    for track in ('中文口播','原创配乐'):
        seg=next(t for t in actual['tracks'] if t['name']==track)['segments'][0]
        assert round(seg['source_timerange']['start']*60/1e6)==offset
        assert items(actual,track)==[(0,n,items(draft,track)[0][2])]
    assembly.append([i,offset,n]);offset+=n
assert offset==2400
board.save(e/'段落独立回放.jpg',quality=92)
with av.open(str(master)) as c:
    v=c.streams.video[0];c.seek(2260,stream=v)
    frame=next(f for f in c.decode(v) if f.pts>=2260)
    small=frame.reformat(width=1600,height=900,format='rgb24').to_ndarray()
    ink=small[300:470,:700];y,x=np.where((ink[:,:,0]<100)&(ink[:,:,1]<130)&(ink[:,:,2]<120))
    margin=round(x.min()/1600*100,2)
result=dict(native_tracks=tracks,final_video_assets=media(draft),subtitle_count=len(srt),max_srt_rounding_ms=round(max(errors),3),
    pilot_cut_us=6550000,pilot_versions=[media(source),media(copy)],master_equals_jianying_export=True,
    bilibili_equals_master=True,ending_title_left_margin_pct=margin,scene_reviews=scene_data,approved_native_scene_assembly=assembly)
(e/'交付核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print(result)
