"""Read every name through libXcursor and sample the X server's displayed pixels."""
import ctypes as c
import os
from pathlib import Path
import sys
import time

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk

sys.path.insert(0, '/repo/tools')
from cursors import raster, roles

scale = int(os.environ['GDK_SCALE'])
size = scale * 24
settings = Gtk.Settings.get_default()
theme = settings.get_property('gtk-cursor-theme-name')
actual = settings.get_property('gtk-cursor-theme-size')
print(f'GTK settings in live session: {theme} {actual}')
assert (theme, actual) == ('Platinum-Cursors', size)


class Image(c.Structure):
    _fields_ = [(k, c.c_uint) for k in ('version','size','width','height','xhot','yhot','delay')] + [
        ('pixels', c.POINTER(c.c_uint))]


class Images(c.Structure):
    _fields_ = [('count', c.c_int), ('images', c.POINTER(c.POINTER(Image))), ('name', c.c_char_p)]


class Snapshot(c.Structure):
    _fields_ = [('x', c.c_short), ('y', c.c_short)] + [
        (k, c.c_ushort) for k in ('width','height','xhot','yhot')] + [
        ('serial', c.c_ulong), ('pixels', c.POINTER(c.c_ulong))]


def bind(lib, name, result, *args):
    func = getattr(lib, name)
    func.restype, func.argtypes = result, args
    return func


ptr, xid, integer = c.c_void_p, c.c_ulong, c.c_int
xc = c.CDLL('libXcursor.so.1')
x = c.CDLL('libX11.so.6')
fixes = c.CDLL('libXfixes.so.3')
load = bind(xc, 'XcursorLibraryLoadImages', c.POINTER(Images), c.c_char_p, c.c_char_p, integer)
destroy = bind(xc, 'XcursorImagesDestroy', None, c.POINTER(Images))
display = bind(x, 'XOpenDisplay', ptr, c.c_char_p)(None)
assert display
root = bind(x, 'XDefaultRootWindow', xid, ptr)(display)
window = bind(x, 'XCreateSimpleWindow', xid, ptr, xid, *([integer]*5), xid, xid)(
    display, root, 0, 0, 300, 200, 0, 0, 0)
bind(x, 'XMapRaised', integer, ptr, xid)(display, window)
bind(x, "XSync", integer, ptr, integer)(display, 0)
time.sleep(.25)
cursor = bind(xc, 'XcursorImagesLoadCursor', xid, ptr, c.POINTER(Images))
define = bind(x, 'XDefineCursor', integer, ptr, xid, xid)
warp = bind(x, 'XWarpPointer', integer, ptr, xid, xid, *([integer]*6))
capture = bind(fixes, 'XFixesGetCursorImage', c.POINTER(Snapshot), ptr)
free = bind(x, 'XFree', integer, ptr)
tested = set()
for aliases, (hx, hy), frames in roles():
    expected = [raster(aliases.split()[0], i, frame, size)
                for i, frame in enumerate(frames)]
    for name in aliases.split():
        loaded = load(name.encode(), theme.encode(), size)
        assert loaded and loaded.contents.count == len(frames), name
        for index, pixels in enumerate(expected):
            image = loaded.contents.images[index].contents
            assert (image.size,image.width,image.height) == (size,)*3
            assert (image.xhot,image.yhot) == (hx*scale,hy*scale)
            assert image.delay == (125 if len(frames)>1 else 0)
            assert tuple(image.pixels[:size*size]) == pixels, name
        if name == aliases.split()[0]:
            # Xvfb exposes the 1x1 XRender animation wrapper via XFixes.
            # Step through the library's animation explicitly for pixel checks.
            if len(frames) > 1:
                assert bind(xc, 'XcursorSupportsAnim', integer, ptr)(display)
                native = cursor(display, loaded)
                assert native
                define(display, window, native)
                bind(x, 'XFreeCursor', integer, ptr, xid)(display, native)
            handles = bind(xc, 'XcursorImagesLoadCursors', ptr, ptr, c.POINTER(Images))(display, loaded)
            animation = bind(xc, 'XcursorAnimateCreate', ptr, ptr)(handles)
            advance = bind(xc, 'XcursorAnimateNext', xid, ptr)
            warp(display, 0, window, 0, 0, 0, 0, 100, 100)
            for pixels in expected + expected[:1]:
                define(display, window, advance(animation))
                shot = capture(display)
                s = shot.contents
                assert (s.width,s.height,s.xhot,s.yhot) == (size,size,hx*scale,hy*scale), name
                assert tuple(p & 0xffffffff for p in s.pixels[:size*size]) == pixels, name
                free(shot)
                if len(frames)>1:
                    time.sleep(image.delay/1000)
            if len(frames)>1:
                assert len(set(expected)) == 8
                print(f'PASS {name} native creation and XFixes check of 8 client-stepped frames + wrap')
            bind(xc, 'XcursorAnimateDestroy', None, ptr)(animation)
            bind(xc, 'XcursorCursorsDestroy', None, ptr)(handles)
        tested.add(name)
        destroy(loaded)
assert tested == {p.name for p in (Path.home()/'.local/share/icons'/theme/'cursors').iterdir()}
print(f'PASS {len(tested)} names at {size}px, hotspots, ARGB and timing, all primary shapes on server')
# All stock Adwaita names are covered. Temporarily hide one in this disposable home.
icon = Path.home()/'.local/share/icons'/theme/'cursors/zoom-in'
hidden = icon.with_suffix('.off')
icon.rename(hidden)
try:
    fallback = load(b'zoom-in', theme.encode(), size)
    assert fallback
    destroy(fallback)
finally:
    hidden.rename(icon)
print('PASS simulated missing zoom-in resolves via inherited/system fallback')
bind(x, 'XCloseDisplay', integer, ptr)(display)
