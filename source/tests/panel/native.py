"""Exercise both Platinum native plugins in the isolated X11 fixture."""
from pathlib import Path
import subprocess
import os
import sys

from input_x11 import check_panel_surface, click, key, wait, shot
import gi

gi.require_version('Wnck', '3.0')
from gi.repository import Gdk, Gio, Gtk, Wnck

BUS = 'com.notjoshing.Platinum.Panel'
OBJECT = '/com/notjoshing/Platinum/Panel'
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
screen = Wnck.Screen.get_default()
scale = Gdk.get_default_root_window().get_scale_factor()
width = Gdk.get_default_root_window().get_width()


def run(*args):
    return subprocess.run(args, check=True)


def start_panel():
    proc = subprocess.Popen(['xfce4-panel', '--disable-wm-check'])
    wait(1.5)
    assert proc.poll() is None
    return proc


def stop_panel(proc):
    run('xfce4-panel', '--quit')
    proc.wait(timeout=5)


def pss(proc):
    data = (Path('/proc')/str(proc.pid)/'smaps_rollup').read_text().splitlines()
    return int(next(line for line in data if line.startswith('Pss:')).split()[1])


def check_slot(panel):
    xid, x, y, available, height = bus.call_sync(
        BUS, OBJECT, BUS, 'GetBounds', None, None,
        Gio.DBusCallFlags.NO_AUTO_START, 2000, None).unpack()
    screen.force_update()
    dock = Wnck.Window.get(xid)
    assert dock and dock.get_pid() == panel.pid and dock.get_window_type() == Wnck.WindowType.DOCK
    assert 0 <= y < 20 and 18 <= height <= 20 and 30 <= x < x + available <= width
    check_panel_surface()


run('xfce4-panel', '--quit')
stock = start_panel()
baseline = pss(stock)
stop_panel(stock)
for number, module in ((2, 'platinum-menubar'), (5, 'platinum-switcher')):
    run('xfconf-query', '-c', 'xfce4-panel', '-p', f'/plugins/plugin-{number}', '-s', module)
panel = start_panel()
print(f'Panel PSS snapshot stock {baseline} KiB, native plugins {pss(panel)} KiB', flush=True)
check_slot(panel)
stop_panel(panel)
panel = start_panel()
check_slot(panel)
print('PASS native slot bounds and continuous panel background after restart', flush=True)

first = Gtk.Window(title='First file window')
first.set_default_size(220,100)
second = Gtk.Window(title='Second file window')
second.set_default_size(220,100)
first.show_all()
wait(.3)
second.show_all()
wait(.6)
screen.force_update()
assert screen.get_active_window().get_name() == 'Second file window'
shot('native-panel')
click((width-18)*scale, 9*scale)
wait(.4)
shot('native-switcher')
key('Down')
key('Down')
key('Down')
key('Return')
wait(.6)
screen.force_update()
assert screen.get_active_window().get_name() == 'First file window'
print('PASS keyboard selection in the native right-side window switcher', flush=True)
for showing in (True, False):
    click((width-18)*scale, 9*scale)
    key('Down')
    key('Return')
    wait(.6)
    screen.force_update()
    assert screen.get_showing_desktop() == showing
print('PASS Show Desktop and Show Windows round trip', flush=True)
# Run the actual menu helper on the native panel.
run('dbus-update-activation-environment', 'ATSPI_DBUS_IMPLEMENTATION=dbus-daemon')
os.environ.pop('NO_AT_BRIDGE', None)
helper = [sys.executable, '-B', '-Es', str(Path.home()/'.local/share/platinum/menubar.py')]
first.destroy()
second.destroy()
wait(.6)
def create_folder():
    click(42*scale, 9*scale)
    key('Down')
    key('Return')
    wait(.7)
    key('Return')
    wait(.7)


runtime = subprocess.Popen(helper)
wait(1.7)
assert runtime.poll() is None
create_folder()
folder = Path.home()/'Desktop/Untitled Folder'
assert folder.is_dir()
create_folder()
key('r')
key('Return')
wait(.6)
assert (folder.parent/'r').is_dir() and folder.is_dir()
print('PASS retry a duplicate desktop folder name in the same dialog', flush=True)
check_panel_surface()
folder.rmdir()
shot('native-desktop')
stop_panel(panel)
panel = start_panel()
wait(1.7)
assert runtime.poll() is None
create_folder()
assert folder.is_dir()
check_panel_surface()
print('PASS active Platinum menu helper commands before and after native panel restart', flush=True)
run(*helper, '--stop')
runtime.wait(timeout=5)
stop_panel(panel)
