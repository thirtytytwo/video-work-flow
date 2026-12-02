"""Gracefully end only our minimized, saved P15 editor before opening an isolated instance."""
import ctypes, json, shutil, time
from pathlib import Path
import win32api,win32con,win32gui,win32process
root=Path(__file__).resolve().parents[1]
review=json.loads((root/'制作/证据/pilot-v1.json').read_text('utf8'))
pid=review['pid']
project=Path.home()/'AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft/爱艺实验-P15-v1'
snapshot=root/'制作/草稿/爱艺实验-P15-剪映保存'
if not snapshot.exists():shutil.copytree(project,snapshot)
d=json.loads((snapshot/'draft_content.json').read_text('utf8'))
assert d['duration']==15000000 and len(d['tracks'])==4
hits=[]
win32gui.EnumWindows(lambda h,_:hits.append(h) if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1]==pid and win32gui.GetWindowText(h)=='剪映专业版' else None,None)
assert len(hits)==1 and win32gui.IsIconic(hits[0])
thread,_=win32process.GetWindowThreadProcessId(hits[0])
win32api.PostThreadMessage(thread,win32con.WM_QUIT,0,0)
for _ in range(80):
    if not win32gui.IsWindow(hits[0]):break
    time.sleep(.1)
print('saved',snapshot,'window_closed',not win32gui.IsWindow(hits[0]))
if win32gui.IsWindow(hits[0]):raise RuntimeError('test editor still owns a window')
