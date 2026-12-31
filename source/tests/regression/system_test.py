from input_x11 import Gtk, Gdk, key, wait, click, shot, move
from gi.repository import Gio
from pathlib import Path
import subprocess as sp
import sys
import gi
gi.require_version('GdkX11','3.0')
from gi.repository import GdkX11

root=Gdk.get_default_root_window()
screen=Gdk.Screen.get_default()
scale=root.get_scale_factor()
home=Path.home()
sys.path.insert(0,str(home/'.local/share/platinum'))
import system

def active():
    w=screen.get_active_window()
    return sp.check_output(['xprop','-id',str(w.get_xid()),'_NET_WM_NAME'],text=True) if w else ''

def expect(title):
    for _ in range(100):
        wait(.1)
        if title in active():
            print('PASS',title,flush=True)
            return
    shot('unexpected')
    raise AssertionError((title,active()))

def launch(action):
    assert Gio.DesktopAppInfo.new('platinum-'+action+'.desktop').launch([],None)

# Xfce can still be assembling its first panel after a cold login.
for _ in range(100):
    if any(w.get_height()==20 and w.get_width()==root.get_width()
           for w in screen.get_window_stack()):
        break
    wait(.1)
else:
    raise AssertionError("Top panel never appeared")
wait(.5)
click(10*scale,9*scale)
wait(.5)
key("Home")
for _ in range(3):
    key("Down")
key("Return")
expect("Control Panels")
key("Tab")
shot("panels")
key("Escape")
wait(.3)
assert "Control Panels" not in active()
launch("panels")
expect("Control Panels")
key("Alt_L","a")
expect("Platinum Appearance")
key("Escape")
wait(.4)
launch("panels")
expect("Control Panels")
key("Tab")
key("Tab")
key("space")
expect("Keyboard")
key("Alt_L","F4")
wait(.5)
print("PASS Control Panels Escape, mnemonic and Tab activation",flush=True)

total,free=system.memory()
assert 0<free<=total
click(10*scale,9*scale)
shot('menu')
key('Home')
key('Return')
expect('About This Computer')
shot('about')
key('Alt_L','r')
key('Escape')
wait(.3)
launch('leave')
expect('End Session')
shot('leave')
key('Return')
wait(.4)
assert 'End Session' not in active()
print('PASS default cancel',flush=True)

windows=[]
for name,icon in [('Documents','folder'),('Notes','accessories-text-editor')]:
    w=Gtk.Window(title=name)
    w.set_icon_name(icon)
    w.set_default_size(280,180)
    w.show_all()
    w.present()
    windows.append(w)
    wait(.3)
windows[0].iconify()
wait(.4)
launch('switch')
expect('Application Switcher')
shot('switch')
key('End')
key('Return')
expect('Documents')
assert not windows[0].get_window().get_state() & Gdk.WindowState.ICONIFIED
print('PASS restored minimized document',flush=True)
bar=next(w for w in screen.get_window_stack() if w.get_height()==24 and w.get_width()>80 and w.get_origin()[2]==root.get_height()-24)
click((bar.get_width()-11)*scale,(root.get_height()-12)*scale)
expect('Application Switcher')
key('Escape')
wait(.3)
click(34*scale,(root.get_height()-12)*scale)
wait(.4)
shot('controls')
key('End')
key('Up')
key('Up')
key('Return')
expect('Keyboard')
key('Alt_L','F4')
wait(.5)
for w in windows:
    w.destroy()
wait(.5)
launch('switch')
expect('Application Switcher')
shot('empty')
key('Escape')
assert 'Theme parsing error' not in Path('/tmp/session.log').read_text()

launch('leave')
expect('End Session')
key('Tab')
key('Return')
wait(.7)
shot('handoff')
print('Handoff',active(),flush=True)
key('Escape')
