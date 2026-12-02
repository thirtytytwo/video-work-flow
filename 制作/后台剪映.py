"""All clicks and keys are posted directly to a window on the non-input desktop."""
import ctypes,json,os,sys,time,traceback,subprocess
from pathlib import Path
import win32api,win32con as wc,win32gui as wg,win32process as wp,win32service as ws
from PIL import Image
import win32ui
ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))

root=Path(__file__).resolve().parents[1]
log=root/'.lab/private-result.txt'
log.write_text('','utf8')
def record(x):
    with log.open('a',encoding='utf8') as f:f.write(str(x)+'\n')
def desktop_name(h):
    buf=ctypes.create_unicode_buffer(256); size=ctypes.c_ulong()
    if not ctypes.windll.user32.GetUserObjectInformationW(ctypes.c_void_p(int(h)),2,buf,ctypes.sizeof(buf),ctypes.byref(size)):raise ctypes.WinError()
    return buf.value
def windows():
    found=[]
    def each(h,_):
        if wg.IsWindowVisible(h) and wg.GetWindowText(h):
            found.append((h,wg.GetWindowText(h),wg.GetClassName(h),wg.GetWindowRect(h)))
    wg.EnumWindows(each,None)
    return found
def snap(h,path):
    l,t,r,b=wg.GetWindowRect(h); width=r-l;height=b-t
    dc=wg.GetWindowDC(h);s=win32ui.CreateDCFromHandle(dc);m=s.CreateCompatibleDC();bm=win32ui.CreateBitmap();bm.CreateCompatibleBitmap(s,width,height);m.SelectObject(bm)
    ok=ctypes.windll.user32.PrintWindow(h,m.GetSafeHdc(),2)
    if ok: im=Image.frombuffer('RGB',(width,height),bm.GetBitmapBits(True),'raw','BGRX',0,1);im.thumbnail((1260,800));im.save(path)
    wg.DeleteObject(bm.GetHandle());m.DeleteDC();s.DeleteDC();wg.ReleaseDC(h,dc)
    return ok
def click(h,x,y,right=False):
    # Coordinates are from the last 1260px-wide window snapshot.
    l,t,r,b=wg.GetWindowRect(h);ratio=min(1260/(r-l),800/(b-t),1)
    a,b=wg.ScreenToClient(h,(l+round(x/ratio),t+round(y/ratio)))
    point=win32api.MAKELONG(a,b)
    wg.PostMessage(h,wc.WM_MOUSEMOVE,0,point);wg.PostMessage(h,wc.WM_RBUTTONDOWN if right else wc.WM_LBUTTONDOWN,2 if right else 1,point);time.sleep(.08);wg.PostMessage(h,wc.WM_RBUTTONUP if right else wc.WM_LBUTTONUP,0,point)
def main():
    here=desktop_name(ws.GetThreadDesktop(win32api.GetCurrentThreadId()))
    active=desktop_name(ws.OpenInputDesktop(0,False,0x0001))
    record((here,active))
    if here!='LoveArt_20261202_Studio' or here==active:raise RuntimeError('requires private non-input desktop')
    action=sys.argv[1]
    if action=='launch':
        exe=Path.home()/'AppData/Local/JianyingPro/Apps/5.9.0.11632/JianyingPro.exe'
        si=wp.STARTUPINFO();si.lpDesktop='WinSta0\\'+here
        p,_,pid,_=wp.CreateProcess(str(exe),None,None,None,False,0,None,str(exe.parent),si)
        record(('pid',pid));time.sleep(6)
    wins=windows();record(wins)
    if action not in ('launch','list'):
        h=int(sys.argv[2])
        if h not in [w[0] for w in wins]:raise ValueError('window is not on this desktop')
        if action=='segments':
            # The inspected home grid is sorted by last edit: master, S06..S01.
            # Opening a card moves it to the front; later grid positions stay stable.
            shots=[(6,500,408,325),(5,650,408,413),(4,803,408,330),(3,958,408,408),(2,1112,408,486),(1,345,587,438)]
            for number,x,y,frames in shots:
                if not wg.IsWindowVisible(h):raise ValueError('home not visible')
                snap(h,root/'制作/证据'/f'S{number:02}-home.png')
                click(h,x,y);time.sleep(2.8)
                editors=[a[0] for a in windows() if a[1]=='剪映专业版' and a[0]!=h]
                if len(editors)!=1:raise ValueError(str(windows()))
                editor=editors[0];snap(editor,root/'制作/证据'/f'S{number:02}-edit.png')
                env=dict(os.environ,LOVE_PRIVATE='1',LOVE_CROP='552,95,350,197',PYTHONIOENCODING='utf-8')
                res=subprocess.run([sys.executable,str(root/'制作/MCP调用.py'),'review',f'scene-{number:02}',str(frames/60),'noasr'],env=env,capture_output=True,encoding='utf8',errors='replace',timeout=45)
                if res.returncode:raise ValueError(res.stderr[-1200:])
                record(('scene',number,frames))
                click(editor,1248,12);time.sleep(2.0)
        if action=='click':click(h,int(sys.argv[3]),int(sys.argv[4]));time.sleep(1)
        if action=='right':click(h,int(sys.argv[3]),int(sys.argv[4]),True);time.sleep(.4)
        if action=='finish':
            if wg.GetWindowText(h)!='剪映专业版' or h!=724386:raise ValueError('expected experiment home')
            thread,pid=wp.GetWindowThreadProcessId(h)
            if pid!=json.loads((root/'制作/证据/film-v2-full.json').read_text('utf8'))['pid']:raise ValueError('unexpected process')
            win32api.PostThreadMessage(thread,wc.WM_QUIT,0,0);time.sleep(1)
        if action=='resize':
            wg.SetWindowPos(h,0,0,0,int(sys.argv[3]),int(sys.argv[4]),wc.SWP_NOMOVE|wc.SWP_NOZORDER|wc.SWP_NOACTIVATE)
        if action=='file':
            if wg.GetClassName(h)!='#32770' or wg.GetWindowText(h)!='请选择媒体资源':raise ValueError('unexpected file chooser')
            path=(root/'.lab/pilot/B2.mp4').resolve()
            fields=[]
            wg.EnumChildWindows(h,lambda child,_:fields.append(child) if wg.GetClassName(child)=='Edit' and wg.IsWindowVisible(child) else None,None)
            record([(x,wg.GetDlgCtrlID(x),wg.GetWindowRect(x)) for x in fields])
            if len(fields)!=1:raise ValueError('ambiguous filename field')
            wg.SendMessage(fields[0],wc.WM_SETTEXT,0,str(path));ok=wg.GetDlgItem(h,1);wg.PostMessage(ok,wc.BM_CLICK,0,0);time.sleep(1.5)
        if action=='drag':
            l,t,r,b=wg.GetWindowRect(h);ratio=min(1260/(r-l),800/(b-t),1);x,y,xx,yy=map(float,sys.argv[3:7])
            def point(a,b):return win32api.MAKELONG(*wg.ScreenToClient(h,(l+round(a/ratio),t+round(b/ratio))))
            wg.PostMessage(h,wc.WM_MOUSEMOVE,0,point(x,y));time.sleep(.2);wg.PostMessage(h,wc.WM_LBUTTONDOWN,1,point(x,y));time.sleep(.15)
            for j in range(1,16):wg.PostMessage(h,wc.WM_MOUSEMOVE,1,point(x+(xx-x)*j/15,y+(yy-y)*j/15));time.sleep(.025)
            wg.PostMessage(h,wc.WM_LBUTTONUP,0,point(xx,yy));time.sleep(.7)
        if action=='review':
            env=dict(os.environ,LOVE_PRIVATE='1',LOVE_CROP=sys.argv[5],PYTHONIOENCODING='utf-8')
            res=subprocess.run([sys.executable,str(root/'制作/MCP调用.py'),'review',sys.argv[3],sys.argv[4],*sys.argv[6:]],env=env,capture_output=True,encoding='utf8',errors='replace',timeout=180)
            record(res.stdout);record(res.stderr);res.check_returncode()
        if action=='key':
            key=int(sys.argv[3]);wg.PostMessage(h,wc.WM_KEYDOWN,key,0);wg.PostMessage(h,wc.WM_KEYUP,key,0);time.sleep(.3)
        if action=='caption-test':
            click(h,1065,79)
            for k in (wc.VK_END,):wg.PostMessage(h,wc.WM_KEYDOWN,k,0);wg.PostMessage(h,wc.WM_KEYUP,k,0)
            for c in '（试读）':wg.PostMessage(h,wc.WM_CHAR,ord(c),1)
            time.sleep(.4);click(h,794,458);time.sleep(.6)
        if action=='snap':record(snap(h,root/'制作/证据'/(sys.argv[3]+'.png')))
        if action=='tree':
            import uiautomation as uia
            node=uia.ControlFromHandle(h);parts=[]
            def visit(c,level):
                parts.append([level,c.ControlTypeName,c.Name,str(c.GetPropertyValue(30159)),str(c.BoundingRectangle)])
                if level<8 and len(parts)<1800:
                    for child in c.GetChildren():visit(child,level+1)
            visit(node,0)
            (root/'.lab/private-tree.json').write_text(json.dumps(parts,ensure_ascii=False,indent=1),'utf8')
            record([p for p in parts if any(a in str(p) for a in ('替换','Replace','复制','分割','片段','导出'))][:30])
        record(windows())
try:main()
except Exception:record(traceback.format_exc());sys.exit(1)
