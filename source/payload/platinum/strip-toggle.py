"""Fold just the lower-left Xfce dock using X Shape. Runs once per click."""
import ctypes as c
import sys
import subprocess

X = c.CDLL('libX11.so.6')
shape = c.CDLL('libXext.so.6')
ptr, xid, integer, uint = c.c_void_p, c.c_ulong, c.c_int, c.c_uint


def bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, args
    return fn


class Rectangle(c.Structure):
    _fields_ = [('x', c.c_short), ('y', c.c_short), ('width', c.c_ushort), ('height', c.c_ushort)]


def toggle():
    # Restrict the action to the installed strip layout.
    ids = subprocess.check_output(['xfconf-query', '-c', 'xfce4-panel', '-p',
                                   '/panels/panel-2/plugin-ids'], text=True)
    if [int(n) for n in ids.splitlines() if n.strip().isdigit()] != [25, 20, 21, 22, 23, 24, 26]:
        sys.exit('Unexpected Control Strip layout')
    display = bind(X, 'XOpenDisplay', ptr, c.c_char_p)(None)
    if not display:
        sys.exit('Control Strip needs an X11 session')
    root = bind(X, 'XDefaultRootWindow', xid, ptr)(display)
    height = bind(X, 'XDisplayHeight', integer, ptr, integer)(
        display, bind(X, 'XDefaultScreen', integer, ptr)(display))
    atom = bind(X, 'XInternAtom', xid, ptr, c.c_char_p, integer)
    prop = bind(X, 'XGetWindowProperty', integer, ptr, xid, xid, c.c_long, c.c_long,
                integer, xid, ptr, ptr, ptr, ptr, ptr)
    translate = bind(X, 'XTranslateCoordinates', integer, ptr, xid, xid, integer, integer, ptr, ptr, ptr)
    geometry = bind(X, 'XGetGeometry', integer, ptr, xid, *([ptr]*7))
    hint = bind(X, 'XGetClassHint', integer, ptr, xid, ptr)
    children = c.POINTER(xid)()
    count = xid()
    if prop(display, root, atom(display, b'_NET_CLIENT_LIST', 0), 0, 8192, 0, 33,
            c.byref(xid()), c.byref(integer()), c.byref(count), c.byref(xid()), c.byref(children)) or not children:
        sys.exit('Cannot enumerate windows')
    matches = []
    for window in children[:count.value]:
        x, y, w, h = integer(), integer(), uint(), uint()
        if not geometry(display, window, *map(c.byref, (xid(), x, y, w, h, uint(), uint()))):
            continue
        if not translate(display, window, root, 0, 0, c.byref(x), c.byref(y), c.byref(xid())):
            continue
        if x.value or y.value+h.value != height or h.value not in (24, 48):
            continue
        if not 3*h.value < w.value < 14*h.value:
            continue
        names = (c.c_char_p*2)()
        if hint(display, window, names) and names[0] == b'xfce4-panel':
            matches.append((window, h.value))
    if len(matches) != 1:
        sys.exit(f'Expected one lower-left Xfce strip, found {len(matches)}')
    window, size = matches[0]
    shaped = integer()
    extents = bind(shape, 'XShapeQueryExtents', integer, ptr, xid, *([ptr]*10))
    if not extents(display, window, c.byref(shaped), *(c.byref(integer()) for _ in range(9))):
        sys.exit('X Shape unavailable')
    if shaped.value:
        bind(shape, 'XShapeCombineMask', None, ptr, xid, integer, integer, integer, xid, integer)(
            display, window, 0, 0, 0, 0, 0)
    else:
        tab = Rectangle(0, 0, 18*size//24, size)
        bind(shape, 'XShapeCombineRectangles', None, ptr, xid, integer, integer, integer, ptr,
             integer, integer, integer)(display, window, 0, 0, 0, c.byref(tab), 1, 0, 0)
    bind(X, 'XCloseDisplay', integer, ptr)(display)


if __name__ == '__main__':
    toggle()
