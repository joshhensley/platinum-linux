"""Check native SVG detail, original Apple pixels and the installed Xfce button."""
from pathlib import Path
import sys

import cairo
import gi

gi.require_version('Gdk', '3.0')
gi.require_version('GdkPixbuf', '2.0')
gi.require_version('Rsvg', '2.0')
from gi.repository import Gdk, GdkPixbuf, Rsvg

ROOT = Path(__file__).resolve().parents[2]
MENU = ROOT/'payload/platinum/menu'
COMPUTER = MENU.parent/'mark.svg'
NAMES = 'apple suse ubuntu redhat debian archlinux fedora linuxmint gentoo'.split()
VARIANTS = ('black', 'color')


def pixel(im, x, y):
    i = y*im.get_stride()+x*4
    n = int.from_bytes(im.get_data()[i:i+4], sys.byteorder)
    return bytes(((n>>16)&255, (n>>8)&255, n&255, n>>24))


def surface(path, side):
    im = cairo.ImageSurface(cairo.FORMAT_ARGB32, side, side)
    rect = Rsvg.Rectangle()
    rect.width = rect.height = side
    svg = Rsvg.Handle.new_from_file(str(path))
    assert svg.get_intrinsic_size_in_pixels() == (True, 64, 64), path
    svg.render_document(cairo.Context(im), rect)
    return im


def render(path, side):
    im = surface(path, side)
    return [pixel(im, x, y) for y in range(side) for x in range(side)]


def artwork(name, kind, side):
    folder = MENU/'hires' if name == 'apple' and side > 16 else MENU
    return folder/f'{name}-{kind}.svg'


def check_artwork():
    source = cairo.ImageSurface.create_from_png(str(ROOT/'design/menu/apple.png'))
    original = [pixel(source, x-2, y) if 2 <= x < 14 and y < 15 else bytes(4)
                for y in range(16) for x in range(16)]
    assert sum(bool(p[3]) for p in original) == 123
    assert render(MENU/'apple-color.svg', 16) == original
    assert render(MENU/'apple-black.svg', 16) == [bytes(3)+p[3:] for p in original]
    print('PASS original 123 Apple pixels and black silhouette on the 16px grid')

    expected = {artwork(n, k, s) for n in NAMES for k in VARIANTS for s in (16, 32)}
    assert set(MENU.rglob('*.svg')) == expected
    for name in NAMES:
        for side in (16, 32, 48, 64, 96, 128):
            black, color = [render(artwork(name, k, side), side) for k in VARIANTS]
            assert all(p[:3] == bytes(3) for p in black), name
            assert any(p[:3] != bytes(3) for p in color), name
            # Cairo can round a gradient's edge coverage by one alpha step.
            assert all(abs(a[3]-b[3]) <= 1 for a, b in zip(black, color)), (name, side)
            mask = [p[3] >= 128 for p in black]
            if side == 16:
                base = mask
                assert 32 < sum(base) < 210, name
            else:
                # A larger canvas must resolve new contours, even in silhouette.
                factor = side//16
                assert any(mask[y*side+x] != base[(y//factor)*16+x//factor]
                           for x in range(side) for y in range(side)), (name, side)
    print('PASS all 18 vectors resolve new detail at 32, 48, 64, 96 and 128 pixels')
    small = render(COMPUTER, 16)
    for scale in (2, 3, 4):
        side = 16*scale
        large = render(COMPUTER, side)
        assert all(large[y*side+x] == small[(y//scale)*16+x//scale]
                   for y in range(side) for x in range(side))
    print('PASS original Platinum computer at 1× through 4×')


def check_panel(capture):
    # tests/regression/typography.py collects one 18×20 button per selection.
    im = cairo.ImageSurface.create_from_png(str(capture))
    scale = im.get_height()//20
    side = 16*scale
    paths = [artwork(n, k, side) for n in NAMES for k in VARIANTS] + [COMPUTER]
    assert scale in (1, 2) and im.get_width() == len(paths)*18*scale
    for slot, path in enumerate(paths):
        # Xfce scales standalone icons from their intrinsic size on the panel.
        full = Gdk.pixbuf_get_from_surface(surface(path, 64), 0, 0, 64, 64)
        icon = full.scale_simple(side, side, GdkPixbuf.InterpType.BILINEAR)
        data = icon.get_pixels()
        for y in range(side):
            for x in range(side):
                pos = y*icon.get_rowstride()+x*4
                alpha = data[pos+3]
                rgb = [round((v*alpha+221*(255-alpha))/255) for v in data[pos:pos+3]]
                screen = pixel(im, slot*18*scale+scale+x, scale+y)[:3]
                tolerance = 0 if alpha in (0, 255) else 1
                assert all(abs(a-b) <= tolerance for a, b in zip(screen, rgb)), (
                    scale, path.name, x, y, list(screen), rgb)
    print(f'PASS all {len(paths)} live Xfce panel symbols at {scale}×')


if __name__ == '__main__':
    check_artwork()
    if len(sys.argv) > 1:
        for directory in sys.argv[1:]:
            check_panel(Path(directory)/'menu-panel.png')
    else:
        for scale in (1, 2):
            check_panel(ROOT/f'docs/evidence/menu-hidpi/panel-{scale}x.png')
