"""Capture aligned 1× or 2× GTK specimens inside tests/xfce/preview."""
from pathlib import Path
import os
import shutil
import subprocess

if (os.getuid() != 1001 or Path('/proc/1/comm').read_text().strip() != 'bwrap'
        or os.environ.get('DISPLAY') != ':79'):
    raise SystemExit('Use tests/xfce/preview')
directory = Path.home()/'.config/fontconfig/conf.d'
directory.mkdir(parents=True, exist_ok=True)
shutil.copyfile('payload/platinum/classic.conf', directory/'99-platinum-rendering.conf')

from input_x11 import Gdk, Gtk, wait, key, move

root = Gdk.get_default_root_window()
scale = root.get_scale_factor()
if scale == 2:
    subprocess.run(['xfconf-query', '-c', 'xfwm4', '-p', '/general/theme',
                    '-s', 'Platinum-2x'], check=True)
    wait()


def capture(name):
    wait()
    frame = window.get_window().get_frame_extents()
    assert (frame.width, frame.height) == (387, 219)
    image = Gdk.pixbuf_get_from_window(root, frame.x, frame.y, frame.width, frame.height)
    image.savev(f'/out/{name}.png', 'png', [], [])


window = Gtk.Window(title='Developer')
window.set_default_size(374, 190)
window.move(65, 80)
box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
window.add(box)
bar = Gtk.MenuBar()
menu = Gtk.Menu()
file = Gtk.MenuItem(label='File')
bar.append(file)
file.set_submenu(menu)
for title in ['New Folder', 'Open', 'Print']:
    menu.append(Gtk.MenuItem(label=title, sensitive=title != 'Print'))
menu.append(Gtk.SeparatorMenuItem())
menu.append(Gtk.MenuItem(label='Get Info'))
box.pack_start(bar, False, False, 0)
scroll = Gtk.Scrollbar(orientation=Gtk.Orientation.VERTICAL,
                       adjustment=Gtk.Adjustment(value=0, lower=0, upper=100,
                                                 step_increment=1, page_increment=10, page_size=5))
content = Gtk.Box()
content.pack_end(scroll, False, False, 0)
box.pack_start(content, True, True, 0)
ok = Gtk.Button(label='OK', can_default=True, halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
content.pack_start(ok, True, True, 0)
ok.grab_default()
window.show_all()
window.set_focus(None)
window.present()
move(3*scale, 3*scale)
wait(.5)
assert (ok.get_allocated_width(), ok.get_allocated_height()) == (59, 20)
assert (bar.get_allocated_height(), scroll.get_allocated_width()) == (20, 16)
capture('specimen')
key('F10')
key('Down')
assert menu.get_mapped()
capture('menu')
key('Escape')
key('Escape')
window.set_title('Infinite HD')
other = Gtk.Window(title='Developer')
other.move(465, 80)
other.show_all()
other.present()
wait()
assert not window.is_active()
capture('inactive')
