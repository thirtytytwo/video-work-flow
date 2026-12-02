import json,os,subprocess,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[2]
args=sys.argv[1:];sys.path.insert(0,str(root/'制作'));sys.argv=['后台剪映.py','list']
import 后台剪映 as app
import win32api,win32con,win32gui,win32process
home=int(args[1])
assert app.desktop_name(app.ws.GetThreadDesktop(win32api.GetCurrentThreadId()))=='LoveArt_20261202_Studio'
assert app.desktop_name(app.ws.OpenInputDesktop(0,False,0x0001))!='LoveArt_20261202_Studio'
assert home in [w[0] for w in app.windows() if w[1]=='剪映专业版' and w[3][2]-w[3][0]<2000]
if args[0]=='finish':
    thread,pid=win32process.GetWindowThreadProcessId(home)
    evidence=args[2] if len(args)>2 else 'rain-film-v3'
    assert evidence in ('rain-film-v3','rain-v4-audited')
    assert pid==json.loads((root/'制作/证据'/(evidence+'.json')).read_text('utf8'))['pid']
    win32api.PostThreadMessage(thread,win32con.WM_QUIT,0,0)
elif args[0]=='sections':
    for i,x,frames in [(5,495,590),(4,650,400),(3,803,600),(2,955,425),(1,1110,385)]:
        app.click(home,x,406);time.sleep(2.8)
        editors=[w[0] for w in app.windows() if w[1]=='剪映专业版' and w[0]!=home]
        assert len(editors)==1,app.windows()
        ed=editors[0];ev=root/'第二轮/证据'
        app.snap(ed,ev/f'分段{i:02}-编辑器.png')
        env=dict(os.environ,LOVE_PRIVATE='1',LOVE_CROP='552,95,350,197',PYTHONIOENCODING='utf-8')
        out=subprocess.run([sys.executable,str(root/'制作/MCP调用.py'),'review',f'rain-seg-{i}',str(frames/60),'noasr'],env=env,capture_output=True,encoding='utf8',errors='replace',timeout=65)
        if out.returncode:raise RuntimeError((out.stdout+out.stderr)[-1400:])
        app.click(ed,1248,12);time.sleep(1.7)
        app.record(('checked segment',i,frames))
