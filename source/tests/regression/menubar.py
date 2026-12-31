"""Test the installed per-account preference and its actual XDG login command."""
import os
from pathlib import Path
import subprocess as sp
import sys

from input_x11 import Gdk, click, key, wait, shot
from gi.repository import Gio

sys.path.insert(0, str(Path.home()/'.local/share/platinum'))
import appearance as app

bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
sp.run(['dbus-update-activation-environment', 'ATSPI_DBUS_IMPLEMENTATION=dbus-daemon'], check=True)
os.environ.pop('NO_AT_BRIDGE', None)
sp.run(['xfce4-panel', '--quit'], check=True)
wait(1)
sp.Popen(['xfce4-panel'])
wait(1.5)
root = Gdk.get_default_root_window()
scale = root.get_scale_factor()
def heading():
    return bytes(Gdk.pixbuf_get_from_window(root, 32, 3, 32, 13).get_pixels())

blank = heading()
chooser = app.Appearance()
chooser.show_all()
chooser.tabs.set_current_page(3)
assert not chooser.bar.get_active() and not app.bar_running(bus)
chooser.symbols[str(app.DATA/'platinum/menu/apple-color.svg')].set_active(True)
chooser.bar.set_active(True)
chooser.save()
assert app.bar_enabled() and app.bar_running(bus), chooser.status.get_text()
chooser.hide()
wait(2)
assert heading() != blank
click(42*scale,9*scale)
wait(.4)
shot('desktop')
key('Escape')
print('PASS classic layout and live optional desktop menus', flush=True)
sp.run([sys.executable, '-B','-Es',str(app.BAR_SCRIPT),'--stop'],check=True)
wait(.8)
assert not app.bar_running(bus)
entry = Gio.DesktopAppInfo.new_from_filename(str(app.BAR_ENTRY))
assert entry and entry.launch([], None)
wait(2)
assert app.bar_running(bus) and heading()!=blank
print('PASS actual portable login launcher', flush=True)
chooser.bar.set_active(False)
chooser.save()
wait(.7)
assert not app.BAR_ENTRY.exists() and not app.bar_running(bus), chooser.status.get_text()
assert heading() == blank
print('PASS disable removes login launcher and running helper')
