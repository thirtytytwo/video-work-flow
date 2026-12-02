"""Local stdio MCP. Capture only the named Jianying editor, its player and its audio."""
import base64
import io
import json
import re
import time
import os,ctypes,win32gui,win32ui,win32con,win32api,win32service
from pathlib import Path

import capturekit as ck
import numpy as np
import pyJianYingDraft as d
from capturekit._backends.windows.api import open_audio
from mcp.server.fastmcp import FastMCP
from PIL import Image, ImageDraw
from scipy.signal import resample_poly

base=Path(__file__).resolve().parent
server=FastMCP('剪映播放器实验')

@server.tool()
def review_playback(label:str, seconds:float, start_at_head:bool=True, recognize:bool=True)->dict:
    """Play the currently open experiment, measure its WGC/WASAPI timestamps and transcribe its mix."""
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}',label) or not 1<=seconds<=43:
        raise ValueError('invalid run')
    private=os.environ.get('LOVE_PRIVATE')=='1'
    if not private:raise RuntimeError('background desktop required')
    desktop=win32service.GetThreadDesktop(win32api.GetCurrentThreadId())
    name=ctypes.create_unicode_buffer(128);needed=ctypes.c_ulong()
    ctypes.windll.user32.GetUserObjectInformationW(ctypes.c_void_p(int(desktop)),2,name,ctypes.sizeof(name),ctypes.byref(needed))
    if name.value!='LoveArt_20261202_Studio':raise RuntimeError('not on private desktop')
    ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    w=next(w for w in ck.list_windows() if w.process_name=='JianyingPro.exe' and w.title=='剪映专业版' and not w.is_minimized)
    width,height=w.rect.width,w.rect.height
    bounds=[float(x) for x in os.environ['LOVE_CROP'].split(',')]
    scale=width/1260
    region=ck.Rect(*(round(x*scale) for x in bounds))
    packets=[]; errors=[]; stamps=[]; flashes=[]; thumbs=[]
    aud=open_audio(ck.ProcessAudioSource.for_window(w),48000,2)
    def packet(p): packets.append((p.timestamp_ns,p.data.mean(axis=1).copy()))
    from contextlib import ExitStack
    with ExitStack() as stack:
        method='WGC'
        try: screen=stack.enter_context(ck.ScreenCapture(ck.WindowSource(w,region=region)));screen.grab(timeout=.65)
        except Exception as e: method='PrintWindow';errors.append('WGC: '+str(e))
        def sample_window():
            l,t,r,b=win32gui.GetWindowRect(w.handle);dw=r-l;dh=b-t
            dc=win32gui.GetWindowDC(w.handle);src=win32ui.CreateDCFromHandle(dc);mem=src.CreateCompatibleDC();bm=win32ui.CreateBitmap();bm.CreateCompatibleBitmap(src,dw,dh);mem.SelectObject(bm)
            ok=ctypes.windll.user32.PrintWindow(w.handle,mem.GetSafeHdc(),2)
            before=time.perf_counter_ns()
            pix=np.frombuffer(bm.GetBitmapBits(True),np.uint8).reshape(dh,dw,4)[region.y:region.y+region.height,region.x:region.x+region.width].copy()
            win32gui.DeleteObject(bm.GetHandle());mem.DeleteDC();src.DeleteDC();win32gui.ReleaseDC(w.handle,dc)
            if not ok:raise RuntimeError('PrintWindow failed')
            return before,pix
        def key(code):
            win32gui.PostMessage(w.handle,win32con.WM_KEYDOWN,code,0)
            win32gui.PostMessage(w.handle,win32con.WM_KEYUP,code,0)
        aud.start(packet,lambda e: errors.append(str(e)))
        try:
            if start_at_head: key(win32con.VK_HOME);time.sleep(.14)
            key(win32con.VK_SPACE)
            begin=time.perf_counter_ns()
            next_thumb=0
            while time.perf_counter_ns()-begin<(seconds+0.25)*1e9:
                if method=='WGC':
                    try:
                        f=screen.grab(timeout=.25,new_only=True);stamp,pix=f.timestamp_ns,f.data
                    except Exception as e:
                        method='PrintWindow';errors.append('WGC stalled: '+str(e));continue
                else:stamp,pix=sample_window()
                if not stamps or stamp!=stamps[-1]:
                    stamps.append(stamp)
                    delta=(stamp-begin)*1e-9
                    sample=pix[::8,::8,:3].mean()
                    if sample>235 and (not flashes or delta-flashes[-1][-1]>.35): flashes.append([delta])
                    elif sample>235: flashes[-1].append(delta)
                    if delta>=next_thumb:
                        im=Image.fromarray(pix[:,:,[2,1,0]]).resize((288,162),Image.Resampling.LANCZOS)
                        thumbs.append((delta,im)); next_thumb+=1.0
                time.sleep(.012)
        finally:
            aud.stop()
    if not packets: raise RuntimeError('WASAPI returned zero packets: '+str(errors))
    mix=np.zeros(round((seconds+1.4)*48000),dtype=np.float32)
    for ts,pcm in packets:
        ix=round((ts-begin)*48000/1e9)
        left=max(0,ix); right=min(len(mix),ix+len(pcm))
        if right>left: mix[left:right]=pcm[left-ix:right-ix]
    frames=mix[:len(mix)//480*480].reshape(-1,480)
    spec=np.abs(np.fft.rfft(frames,axis=1))
    tone=(spec[:,12]>2.0)&(spec[:,12]>4*(spec[:,10]+spec[:,14]+.01))
    ticks=np.flatnonzero(tone & ~np.r_[False,tone[:-1]])/100
    rms=np.sqrt(np.mean(frames**2,axis=1))
    out=base/'证据'
    board=Image.new('RGB',(4*288,((len(thumbs)+3)//4)*185+60),'#192c29')
    draw=ImageDraw.Draw(board)
    for i,(t,im) in enumerate(thumbs):
        x=i%4*288; y=i//4*185
        board.paste(im,(x,y)); draw.text((x+8,y+164),f'{t:06.3f} s',fill='white')
    for i in range(1152):
        part=rms[int(i*len(rms)/1152):max(int((i+1)*len(rms)/1152),int(i*len(rms)/1152)+1)]
        cy=board.height-29; amp=min(26,float(part.max())*130)
        draw.line((i,cy-amp,i,cy+amp),fill='#ffa56c')
    board.save(out/(label+'.jpg'),quality=91)
    asr=[]
    if recognize and mix.max()>.003:
        from faster_whisper import WhisperModel
        folder=next((Path.home()/'.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots').iterdir())
        model=WhisperModel(str(folder),device='cpu',compute_type='int8',cpu_threads=6)
        segments,_=model.transcribe(resample_poly(mix,1,3).astype('float32'),language='zh',beam_size=3,condition_on_previous_text=False)
        asr=[[round(s.start,2),round(s.end,2),s.text] for s in segments]
    result=dict(window=w.title,pid=w.pid,method=method,crop=[region.x,region.y,region.width,region.height],frames=len(stamps),
        frame_gap_ms=np.round(np.percentile(np.diff(stamps)/1e6,[50,95,100]),2).tolist() if len(stamps)>1 else [],
        flash_s=[round(v[0],3) for v in flashes],tone_s=ticks.tolist(),peak=float(np.abs(mix).max()),
        rms_db=float(20*np.log10(np.sqrt(np.mean(mix**2))+1e-12)),asr=asr,errors=errors,
        samples=[[round(t,3),i] for i,(t,_) in enumerate(thumbs)],contact_sheet=str(out/(label+'.jpg')))
    (out/(label+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    return result

if __name__=='__main__': server.run()
