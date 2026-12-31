"""Run in tests/xfce/preview. Exercise the actual launcher, tray and window menu."""
from input_x11 import Gtk, Gdk, click, wait, key, shot, Path
import subprocess as sp
import gi
gi.require_version("GdkX11","3.0")
from gi.repository import GdkX11

screen=Gdk.Screen.get_default()
width=Gdk.get_default_root_window().get_width()
log=[]
def record(text):
    print(text,flush=True)
    log.append(text)

def prop(window,field):
    return sp.check_output(['xprop','-id',str(window.get_xid()),field],text=True).strip()

def active():
    return screen.get_active_window()

def check_panel():
    query=['xfconf-query','-c','xfce4-panel','-p']
    ids=sp.check_output(query+['/panels/panel-1/plugin-ids'],text=True).splitlines()
    ids=[i for i in ids if i.isdecimal()]
    plugins=[sp.check_output(query+['/plugins/plugin-'+i],text=True).strip() for i in ids]
    print(ids,plugins,flush=True)
    assert ids==list('12345') and plugins==['applicationsmenu','separator','systray','clock','windowmenu']
    panels=[w for w in screen.get_window_stack() if w.get_width()==width and w.get_height()==20]
    assert len(panels)==1,panels
    record(f'{width}px · one 20px top bar, one instance per plugin')

def check_active(name):
    for _ in range(30):
        wait(.1)
        if active() and name in prop(active(),'WM_CLASS'):
            record('Active '+prop(active(),'_NET_WM_NAME'))
            return active()
    shot('unexpected')
    raise AssertionError(prop(active(),'WM_CLASS') if active() else 'No active window')

# Simulate an application publishing an indicator without requiring device services.
tray=Gtk.StatusIcon.new_from_icon_name('network-workgroup')
tray.set_visible(True)
wait(.8)
check_panel()
print('Tray',tray.is_embedded(),flush=True)
assert tray.is_embedded()
click(10,9)
shot('launcher')
click(54,56)
files=check_active('Thunar')
wait(.6)
key('F10')
key('Down')
shot('local')
key('Escape')
key('Escape')
click(10,9)
key('Home')
for _ in range(3):
    key('Down')
key('Return')
settings=check_active('xfce4-settings-manager')
wait(.5)
click(width-10,9)
shot('windows')
click(width-60,30)
check_active('Thunar')
files.iconify()
wait(.6)
assert '_NET_WM_STATE_HIDDEN' in prop(files,'_NET_WM_STATE')
click(width-10,9)
shot('minimized')
click(width-60,51)
check_active('Thunar')
assert '_NET_WM_STATE_HIDDEN' not in prop(files,'_NET_WM_STATE')
record("Restored minimized Thunar from window menu")
sp.run(['xfce4-panel','--restart'],check=True)
wait(2)
check_panel()
assert tray.is_embedded()
click(10,9)
shot('restart')
key('Home')
for _ in range(3):
    key('Down')
key('Return')
check_active('xfce4-settings-manager')
click(width-10,9)
shot('switcher-restarted')
key('Escape')
record('PASS settings accessible and tray re-embedded after restart')
Path('/out/results.txt').write_text('\n'.join(log)+'\n')
