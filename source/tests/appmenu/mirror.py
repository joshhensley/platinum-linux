"""Exercise the real panel, GTK actions and focus changes on a disposable X11 desktop."""
import os
from pathlib import Path
import subprocess as sp
import sys

from input_x11 import click, key, wait, shot  # enforces isolated Xvfb and bwrap
import gi

gi.require_version('Atspi', '2.0')
gi.require_version('Wnck', '3.0')
from gi.repository import Atspi, Gdk, Wnck

sys.path.insert(0, str(Path.home()/'.local/share/platinum'))
import appearance

scale = int(os.environ['GDK_SCALE'])
script = ['python', '-B', '-Es', str(Path.home()/'.local/share/platinum/menubar.py')]
sp.run(['dbus-update-activation-environment', 'ATSPI_DBUS_IMPLEMENTATION=dbus-daemon'], check=True)
os.environ.pop('NO_AT_BRIDGE', None)
Atspi.init()
screen = Wnck.Screen.get_default()
log = Path('/out/result.txt')
log.write_text('')


def check(message):
    print(message, flush=True)
    with log.open('a') as output:
        print(message, file=output)


def focus():
    screen.force_update()
    window = screen.get_active_window()
    return window.get_name() if window else ''


def status(node):
    if node.get_role() == Atspi.Role.LABEL:
        return node.get_name()
    for index in range(node.get_child_count()):
        child = node.get_child_at_index(index)
        if child:
            label = status(child)
            if label:
                return label


def probe_status(pid):
    desktop = Atspi.get_desktop(0)
    for index in range(desktop.get_child_count()):
        app = desktop.get_child_at_index(index)
        if app and app.get_process_id() == pid:
            app.clear_cache()
            return status(app)


def click_first():
    click(42*scale, 9*scale)


def heading():
    buf = Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(), 32, 3, 32, 13)
    return bytes(buf.get_pixels())


# The generic Xfce fixture disables the AT bridge. Relaunch only this test's panel with it.
sp.run(['xfce4-panel', '--quit'], check=True)
wait(.8)
sp.Popen(['xfce4-panel'])
wait(1)
plain = heading()
bar = sp.Popen(script)
wait(1.5)
assert bar.poll() is None and heading() != plain
pss = Path(f'/proc/{bar.pid}/smaps_rollup').read_text().split('Pss:')[1].split()[0]
check(f'{scale}× menu process idle PSS snapshot {pss} KiB')
assert sp.run(script, timeout=4).returncode == 0
shot('finder')
buf = Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(), 0, 0, 65, 20)
raw = buf.get_pixels()


def rgb(x, y):
    index = y*buf.get_rowstride() + x*buf.get_n_channels()
    return raw[index:index+3]


reference = ['ffffff'] + ['dddddd']*17 + ['999999', '000000']
assert [rgb(34*scale, y).hex() for y in range(20*scale)] == [
    color for color in reference for _ in range(scale)]
ink = min(x for x in range(32*scale, 60*scale)
          if any(max(rgb(x, y)) < 128 for y in range(2*scale, 17*scale)))
assert 37*scale <= ink <= 39*scale, ink
check(f'PASS {20*scale} physical panel rows and first File ink at x={ink}')
click_first()
shot('file')
key('Down')
key('Return')
wait(.5)
key('Return')
wait(.6)
assert (Path.home()/'Desktop/Untitled Folder').is_dir(), focus()
check('PASS Finder menu creates a new desktop folder')
probe = sp.Popen(['python', 'tests/appmenu/gtk.py', 'menu'])
wait(1.6)
assert focus() == 'GTK menu probe' and probe_status(probe.pid) == 'Waiting for action'
shot('app')
click_first()
shot('action')
key('Down')
key('Return')
wait(.5)
assert probe_status(probe.pid) == 'GTK action invoked'
shot('after')
check('PASS focused GTK File command invoked from panel')
sp.run(['thunar', '--quit'], check=True)
wait(.4)
sp.Popen(['thunar', str(Path.home())])
wait(1.6)
assert 'Thunar' in focus()
shot('thunar')
click_first()
shot('switcher')
click(80*scale, 62*scale)
wait(.6)
assert focus() == 'GTK menu probe', focus()
check('PASS dynamic Thunar menus stay local and Window switcher restores GTK focus')
sp.run(['thunar', '--quit'], check=True)
wait(.4)
probe.terminate()
probe.wait(timeout=5)
probe = sp.Popen(['python', 'tests/appmenu/gtk.py', 'menu'])
wait(1.2)
assert probe_status(probe.pid) == 'Waiting for action'
sp.run(['xfce4-panel', '--quit'], check=True)
wait(1)
assert bar.poll() is None
key('Alt_L', 'f')
shot('local')
key('Down')
key('Return')
wait(.5)
assert probe_status(probe.pid) == 'GTK action invoked'
check('PASS local File menu still operational after panel exit')
sp.Popen(['xfce4-panel'])
wait(2)
shot('restart')
assert heading() != plain and bar.poll() is None
click_first()
shot('recovered')
key('Escape')
sp.run(script+['--stop'], check=True, timeout=5)
assert bar.wait(timeout=4) == 0
wait(.5)
assert heading() == plain
check('PASS panel restart and explicit disable')
assert appearance.bar_enabled() is False
appearance.set_bar(True)
wait(1)
assert appearance.bar_enabled() and heading() != plain
appearance.set_bar(False)
wait(.8)
assert appearance.bar_enabled() is False and heading() == plain
check('PASS appearance startup file and live enable/disable')
bar = sp.Popen(script)
wait(1)
assert heading() != plain and bar.poll() is None
sp.run(['xfconf-query', '-c', 'xfce4-panel', '-p', '/plugins/plugin-1/custom-menu-file',
        '-s', '/tmp/other.menu'], check=True)
assert bar.wait(timeout=4) == 0
check('PASS automatic shutdown on ownership change')
