"""Measure pixels on the live X11 panel at both integer scales."""
from input_x11 import Gdk, shot
shot('panel')
root = Gdk.get_default_root_window()
s = root.get_scale_factor()
buf = Gdk.pixbuf_get_from_window(root, 0, 0, 370, 22)
raw = buf.get_pixels()
def color(x,y):
    p = y*buf.get_rowstride()+x*buf.get_n_channels()
    return raw[p:p+3].hex()
reference = ['ffffff'] + ['dddddd']*17 + ['999999','000000']
assert [color(330*s,y) for y in range(20*s)] == [c for c in reference for _ in range(s)]
span = [x for x in range(45*s) if color(x,7*s)!='dddddd']
assert span == list(range(3*s,15*s)), span
print(f'PASS {s}× top panel {20*s} physical rows and {12*s}px computer symbol')
