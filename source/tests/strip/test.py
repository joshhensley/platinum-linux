"""Keyboard, pointer and login exercise for the isolated Xfce preview."""
from input_x11 import Gtk, Gdk, key, wait, move, click, shot, Path
import subprocess as sp
import gi
gi.require_version('GdkX11', '3.0')
from gi.repository import GdkX11

screen = Gdk.Screen.get_default()
W = Gdk.get_default_root_window().get_width()
H = Gdk.get_default_root_window().get_height()
log = []

def record(message):
    print(message, flush=True)
    log.append(message)

def run(*args):
    return sp.check_output(args,text=True,timeout=8).strip()

def panel(visible):
    if not visible:
        click(9,H-12)
        move(500,400)
    wait(.6 if visible else 1.8)
    frames = [(w.get_origin()[1], w.get_origin()[2], w.get_width(), w.get_height())
              for w in screen.get_window_stack()]
    strips = [(x,y,w,h) for x,y,w,h in frames if x==0 and 80<w<320 and h==24]
    assert len(strips)==1 and strips[0][1]==H-24, frames
    record(f"{'Visible' if visible else 'Hidden'} {strips[0]}")

def active(name):
    for _ in range(25):
        wait(.10)
        win=screen.get_active_window()
        if win:
            title = run('xprop','-id', str(win.get_xid()), '_NET_WM_NAME')
            if name in title:
                record(title)
                return
    shot('unexpected')
    raise AssertionError(title)

def taskbar():
    ids = run('xfconf-query','-c','xfce4-panel','-p','/panels/panel-2/plugin-ids')
    assert [s for s in ids.splitlines() if s.isdigit()]==list(map(str,[25,*range(20,25),26])), ids
    assert 'Theme parsing error' not in Path('/tmp/session.log').read_text()

taskbar()
panel(False)
shot('hidden')
click(9,H-12)
move(15,H-1)
panel(True)
move(18,H-8)
shot('shown')
for x, name in [(57,'volume'),(80,'network')]:
    click(x,H-12)
    active('Control Strip')
    shot(name)
    key('Return')
    wait(.4)
    move(15,H-1)
    panel(True)
move(500,400)
panel(False)
click(9,H-12)

# Reserve a demonstration shortcut only inside this throwaway user's session.
run('xfconf-query','-c','xfce4-keyboard-shortcuts','-n','-p',
    '/commands/custom/<Primary><Alt>s','-t','string','-s',
    'xfce4-panel --plugin-event=launcher-20:popup:bool:false')
wait(.6)
key('Control_L','Alt_L','s')
panel(True)
key('End')
shot('popup')
key('Return')
active('Display')
key('Alt_L','F4')
wait(.7)
panel(False)

win = Gtk.Window(title="Full height")
win.set_default_size(300,150)
win.show_all()
win.maximize()
wait(.6)
frame = win.get_window().get_frame_extents()
assert frame.y+frame.height==H
record(f'Maximized bottom {frame.y + frame.height} of {H}')
shot('maximized')
win.destroy()
wait(.5)

run('xfce4-panel','-r')
wait(2)
taskbar()
move(15,H-1)
panel(True)
record('Panel restart passed')
move(400,300)
panel(False)
run('xfce4-session-logout','--logout','--fast')
wait(3)
assert "xfce4-session" not in run("ps", "-e", "-o", "comm").splitlines()
with open('/tmp/new-login.log','wb') as fh:
    session=sp.Popen(['xfce4-session'],stdout=fh,stderr=fh)
wait(4)
assert session.poll() is None, Path('/tmp/new-login.log').read_text()
taskbar()
move(15,H-1)
panel(True)
shot('relogin')
record('Session logout and start passed')
Path('/out/checks.txt').write_text('\n'.join(log)+'\n')
