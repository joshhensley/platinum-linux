"""Exercise the actual Xfwm controls on two GTK windows inside the preview."""
import ctypes as ct
from pathlib import Path
from subprocess import check_output
import os
import time
import gi

if os.getuid() != 1001 or os.environ.get('DISPLAY') != ':79' or Path('/proc/1/comm').read_text().strip() != 'bwrap':
    raise SystemExit('Run through tests/xfce/preview only')
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('GdkX11', '3.0')
from gi.repository import Gdk, Gtk, GdkX11

x11 = ct.CDLL('libX11.so.6')
xt = ct.CDLL('libXtst.so.6')
x11.XOpenDisplay.restype = ct.c_void_p
d = ct.c_void_p(x11.XOpenDisplay(None))
log = Path('/out/checks.txt')
log.write_text('')


def settle(duration=.23):
    end = time.monotonic() + duration
    while time.monotonic() < end:
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        time.sleep(.005)


def motion(x, y):
    xt.XTestFakeMotionEvent(d, 0, x, y, 0)
    x11.XFlush(d)
    settle(.04)


def press(down):
    xt.XTestFakeButtonEvent(d, 1, int(down), 0)
    x11.XFlush(d)
    settle(.04)


def click(x, y, count=1):
    motion(x, y)
    for _ in range(count):
        press(True)
        press(False)
    settle(.35)


def window(title, x, y, w, h):
    win = Gtk.Window(title=title)
    win.set_default_size(w, h)
    win.move(x, y)
    view = Gtk.ListBox()
    for item in ('Applications', 'Documents', 'Library', 'Utilities'):
        label = Gtk.Label(label=item, xalign=0)
        label.set_margin_start(8)
        label.set_margin_top(5)
        label.set_margin_bottom(5)
        view.add(label)
    win.add(view)
    win.show_all()
    settle(.5)
    return win


def bounds(win):
    r = win.get_window().get_frame_extents()
    return r.x, r.y, r.width, r.height


def state(win):
    return check_output(['xprop', '-id', str(win.get_window().get_xid()),
                         '_NET_WM_STATE'], text=True).strip()


def record(name, win):
    line = f'{name}: {bounds(win)} {state(win)}'
    print(line, flush=True)
    with log.open('a') as f:
        print(line, file=f)
    root = Gdk.get_default_root_window()
    image = Gdk.pixbuf_get_from_window(root, 0, 0, root.get_width(), root.get_height())
    image.savev('/out/' + name + '.png', 'png', [], [])
    return image


def check_decoration(image, front, back):
    """Compare unobscured samples against G01 using the actual RGB display."""
    raw = image.get_pixels()
    def gray(x, y):
        offset = y * image.get_rowstride() + x * image.get_n_channels()
        r, g, b = raw[offset:offset + 3]
        assert r == g == b
        return r

    x, y, w, _ = bounds(front)
    # Top stroke, highlight, background, six ridges, background, lip, divider.
    expected = [0, 255, 204, 204] + [255, 119] * 6 + [204] * 4 + [153, 0]
    assert [gray(x+60, y+i) for i in range(22)] == expected
    for origin in (4, w-34, w-18):
        assert [gray(x+origin+i, y+4) for i in range(12)] == [136] * 12
    assert [gray(x+i, y+50) for i in range(6)] == [0, 255, 204, 204, 153, 0]
    # Center between buttons. Solid ink of the active title is darker than the ridges.
    ink = [i for i in range(30, w-36)
           if any(gray(x+i, y+j) < 80 for j in range(2, 19))]
    assert abs((min(ink) + max(ink)) / 2 - (w - 16) / 2) < 2
    bx, by, _, _ = bounds(back)
    assert [gray(bx+60, by+i) for i in range(16)] == [85] + [221] * 15


back = window('HD', 205, 168, 420, 260)
front = window('Developer', 350, 247, 460, 286)
check_decoration(record('overlap', front), front, back)
x, y, w, h = original = bounds(front)
assert (w, h) == (473, 315), original
front.set_title('Developer — Applications, reference materials, extensions, documentation, projects and utilities')
settle()
record('long-title', front)
front.set_title('Developer')
settle()
click(x+w-11, y+10)
record('shaded', front)
assert '_NET_WM_STATE_SHADED' in state(front)
click(x+w-11, y+10)
assert '_NET_WM_STATE_SHADED' not in state(front)
assert bounds(front) == original
click(x+w//2, y+10, 2)
assert '_NET_WM_STATE_SHADED' in state(front)
click(x+w//2, y+10, 2)
assert '_NET_WM_STATE_SHADED' not in state(front)
record('unshaded', front)
click(x+w-27, y+10)
record('maximized', front)
assert front.is_maximized()
mx, my, mw, mh = bounds(front)
click(mx+mw-27, my+10)
record('restored', front)
assert not front.is_maximized() and bounds(front) == original
motion(x+w-3, y+h-3)
press(True)
for step in range(1, 9):
    motion(x+w-3+step*10, y+h-3+step*6)
press(False)
settle()
record('resized', front)
assert bounds(front)[2:] == (w+80, h+48)
click(x+10, y+10)
assert not front.get_visible()
record('closed', back)
