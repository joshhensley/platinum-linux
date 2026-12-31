"""Launch the packaged Settings item and check its actual X11 window without a WM."""
import ctypes as c
import time
from pathlib import Path
from gi.repository import Gio

desktop = Gio.DesktopAppInfo.new('com.notjoshing.Platinum.desktop')
assert desktop and desktop.get_show_in('XFCE')
assert Path(desktop.get_filename()) == Path('/usr/share/applications/com.notjoshing.Platinum.desktop')
assert 'Settings' in desktop.get_categories().split(';')
assert desktop.launch([],None)
x=c.CDLL('libX11.so.6')
x.XOpenDisplay.restype=c.c_void_p
display=c.c_void_p(x.XOpenDisplay(None))
assert display.value
x.XDefaultRootWindow.restype=c.c_ulong
root=c.c_ulong(x.XDefaultRootWindow(display))
for _ in range(60):
    parent,base=c.c_ulong(),c.c_ulong()
    children=c.POINTER(c.c_ulong)()
    count=c.c_uint()
    assert x.XQueryTree(display,root,c.byref(base),c.byref(parent),c.byref(children),c.byref(count))
    for i in range(count.value):
        title=c.c_char_p()
        if x.XFetchName(display,c.c_ulong(children[i]),c.byref(title)):
            if title.value==b'Platinum':
                print('PASS Platinum via Settings')
                raise SystemExit(0)
            x.XFree(title)
    if children:
        x.XFree(children)
    time.sleep(.2)
raise SystemExit('Missing Platinum window')
