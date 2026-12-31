"""XTEST input only inside the preview's isolated X server."""
import ctypes as c
import os
from pathlib import Path
import time
import gi

isolated = (Path("/proc/1/comm").read_text().strip() == "bwrap"
            or (Path("/run/.containerenv").is_file() and Path.home() == Path("/home/test")))
if os.environ.get("DISPLAY") != ":79" or not isolated:
    raise RuntimeError("Use tests/xfce/preview")
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk
x = c.CDLL("libX11.so.6")
xt = c.CDLL("libXtst.so.6")
x.XOpenDisplay.restype = c.c_void_p
display = c.c_void_p(x.XOpenDisplay(None))
assert display.value

def wait(seconds=0.25):
    x.XSync(display, False)
    end = time.monotonic()+seconds
    while time.monotonic()<end:
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        time.sleep(.01)

def key(*keys):
    codes=[x.XKeysymToKeycode(display, x.XStringToKeysym(k.encode())) for k in keys]
    assert all(codes),keys
    for code in codes:
        xt.XTestFakeKeyEvent(display,code,1,0)
    for code in reversed(codes):
        xt.XTestFakeKeyEvent(display,code,0,0)
    wait(.16)

def move(xpos,ypos):
    xt.XTestFakeMotionEvent(display,-1,xpos,ypos,0)
    wait(.04)

def click(xpos,ypos,count=1):
    move(xpos,ypos)
    for _ in range(count):
        xt.XTestFakeButtonEvent(display,1,1,0)
        xt.XTestFakeButtonEvent(display,1,0,0)
        wait(.06)
    wait()

def drag(a,b):
    move(*a)
    xt.XTestFakeButtonEvent(display,1,1,0)
    wait(.1)
    for i in range(1,13):
        move(*(u+(v-u)*i//12 for u,v in zip(a,b)))
    wait(.2)
    xt.XTestFakeButtonEvent(display,1,0,0)
    wait(.5)

def shot(name):
    wait()
    root = Gdk.get_default_root_window()
    buf=Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height())
    buf.savev(f"/out/{name}.png","png",[],[])


def check_panel_surface(*, check_trim=True):
    """Check the unoccupied central section of the 20px Platinum panel."""
    root = Gdk.get_default_root_window()
    scale = root.get_scale_factor()
    width = root.get_width()
    region = Gdk.pixbuf_get_from_window(root, width * 5 // 12, 0, width // 4, 20)
    pixels = region.get_pixels()
    stride = region.get_rowstride()
    channels = region.get_n_channels()
    expected = (255,) + (221,) * 17 + (153, 0)
    for y, value in enumerate(expected):
        # Xfce 4.18 and 4.20 own the outer border rows differently.
        # Both must draw the same continuous gray interior.
        if not check_trim and not 2 <= y <= 16:
            continue
        rgb = bytes((value, value, value))
        for py in range(y * scale, (y + 1) * scale):
            for px in range(region.get_width()):
                start = py * stride + px * channels
                actual = pixels[start:start+3]
                assert actual == rgb, ('panel surface', scale, px, py, actual.hex(), rgb.hex())
