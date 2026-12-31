"""Check native pixel output under tests/xfce/preview at 1×, 2×, 3× or 4×."""
from pathlib import Path
import sys
from unittest.mock import patch

import cairo
from input_x11 import Gdk, Gtk, wait
from gi.repository import GdkPixbuf

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
import setup
from payload.platinum import system

scale = Gdk.get_default_root_window().get_scale_factor()


def verify(image, file, width, height):
    window = Gtk.OffscreenWindow()
    window.add(image)
    window.show_all()
    wait(.1)
    assert image.get_preferred_width()[1] == width
    assert image.get_preferred_height()[1] == height
    w, h = width*scale, height*scale
    target = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    target.set_device_scale(scale, scale)
    image.draw(cairo.Context(target))
    pixels = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(file), w, h, True)
    expected = Gdk.cairo_surface_create_from_pixbuf(pixels, scale, None)
    assert bytes(target.get_data()) == bytes(expected.get_data()), (file, width, scale)
    window.destroy()


setup.Gtk = Gtk
mark = system.HERE/'mark.svg'
verify(setup.setup_icon(), mark, 48, 48)
with patch.object(GdkPixbuf.Pixbuf, 'get_formats', return_value=[]):
    folder = '48x48' + (f'@{scale}' if scale > 1 else '')
    verify(setup.setup_icon(), root/'payload/icons/Platinum'/folder/'computer.png', 48, 48)
print(f'PASS Setup SVG and PNG fallback at {scale}× in a 48px slot')

header = system.heading('Platinum', 'Xfce')
icon = header.get_children()[0]
header.remove(icon)
verify(icon, mark, 64, 64)
system.MEDIA = root/'session'
with patch.object(Gtk, 'main'), patch.object(system, 'sound'):
    system.welcome()
welcome = next(w for w in Gtk.Window.list_toplevels() if w.get_title() == 'Welcome to Platinum')
image = welcome.get_child()
welcome.remove(image)
verify(image, system.MEDIA/'welcome.svg', 424, 212)
welcome.destroy()
print(f'PASS desktop heading and Welcome at native {scale}× resolution')
