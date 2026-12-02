"""Start a worker on a private, never switched-to Win32 desktop; no global input."""
import ctypes
from ctypes import wintypes
import subprocess
import sys
from pathlib import Path
import win32api, win32con, win32event, win32process

root=Path(__file__).resolve().parents[2]
u=ctypes.WinDLL('user32',use_last_error=True)
u.CreateDesktopW.argtypes=[wintypes.LPCWSTR,wintypes.LPCWSTR,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p]
u.CreateDesktopW.restype=wintypes.HANDLE
name='LoveArt_20261202_Studio'
desktop=u.CreateDesktopW(name,None,None,0,0x01ff,None)
if not desktop: raise ctypes.WinError(ctypes.get_last_error())
si=win32process.STARTUPINFO()
si.lpDesktop='WinSta0\\'+name
si.dwFlags=win32con.STARTF_USESHOWWINDOW
si.wShowWindow=win32con.SW_HIDE
log=root/'.lab/private-result.txt'
args=[sys.executable,str(root/'第三轮/制作/后台分段.py'),*sys.argv[1:]]
proc,thread,pid,tid=win32process.CreateProcess(None,subprocess.list2cmdline(args),None,None,False,0x08000000,None,str(root),si)
win32event.WaitForSingleObject(proc,240000)
code=win32process.GetExitCodeProcess(proc)
print(log.read_text('utf8')[-2400:] if log.exists() else '',flush=True)
sys.exit(1 if code else 0)
