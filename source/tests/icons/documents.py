"""Check paper icons and optionally render the document family comparison."""
import argparse
from math import ceil
from pathlib import Path
import sys

import cairo

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.document_icons import ALIASES, draw, draw_hidpi


def pixels(surface):
    surface.flush()
    return tuple(surface.get_data().cast('I'))


def verify():
    aliases = [name for names in ALIASES.values() for name in names.split()]
    assert len(aliases) == len(set(aliases))
    for size in (16, 24, 32, 48):
        blank = pixels(draw('mime-paper-blank', size))
        silhouette = tuple(bool(p >> 24) for p in blank)
        marks = set()
        for kind in ALIASES:
            icon = draw(kind, size)
            sample = pixels(icon)
            assert icon.get_width() == icon.get_height() == size
            assert set(p >> 24 for p in sample) == {0, 255}
            assert tuple(bool(p >> 24) for p in sample) == silhouette
            # Each badge has a distinct grayscale design and stays inside the
            # paper, independent of the colored badge palette.
            mark = []
            for i, (base, color) in enumerate(zip(blank, sample)):
                if base == color:
                    continue
                x, y = i % size, i // size
                assert round(size*4/16) <= x < round(size*11/16)
                assert round(size*6/16) <= y < round(size*13/16)
                r, g, b = ((color >> shift) & 255 for shift in (16, 8, 0))
                mark.append((i, (21*r + 72*g + 7*b)//100))
            signature = tuple(mark)
            assert signature not in marks
            marks.add(signature)
    print(f'PASS {len(ALIASES)} distinguishable paper variants at four logical sizes')
    print(f'PASS {len(aliases)} document icon names, common silhouette, crisp alpha and contained badges')

    sizes = {logical*density for logical in (16, 24, 32, 48) for density in (2, 3, 4)}
    for size in sorted(sizes):
        blank = pixels(draw_hidpi('mime-paper-blank', size))
        alpha = tuple(c >> 24 for c in blank)
        # The fold crosses the paper diagonally at the full device resolution.
        # An enlarged staircase would never cover any pixels partially.
        assert any(0 < a < 255 for a in alpha)
        left, top = size*8//32, size*12//32
        right, bottom = ceil(size*22/32), ceil(size*26/32)
        marks = set()
        for kind in ALIASES:
            sample = pixels(draw_hidpi(kind, size))
            assert tuple(c >> 24 for c in sample) == alpha
            dark = []
            for i, (base, color) in enumerate(zip(blank, sample)):
                if base == color:
                    continue
                assert left <= i % size < right and top <= i // size < bottom
                r, g, b = ((color >> shift) & 255 for shift in (16, 8, 0))
                if 21*r + 72*g + 7*b < 16000:
                    dark.append(i)
            # Check the marks remain distinct even as one-bit silhouettes.
            assert tuple(dark) not in marks, (kind, size)
            marks.add(tuple(dark))
    print(f'PASS folded edges and monochrome badge silhouettes at {len(sizes)} HiDPI sizes')


def gallery(filename):
    canvas = cairo.ImageSurface(cairo.FORMAT_RGB24, 930, 580)
    ctx = cairo.Context(canvas)
    ctx.set_source_rgb(.93, .94, .97)
    ctx.paint()

    def label(text, x, y, size, tone=.18):
        ctx.set_source_rgb(tone, tone, tone)
        ctx.select_font_face('Sans')
        ctx.set_font_size(size)
        ctx.move_to(x, y)
        ctx.show_text(text)

    label('Platinum document icons', 32, 42, 22)
    label('Folded paper with distinct marks for common file types', 32, 68, 14, .35)
    ctx.set_source_rgb(.30, .32, .39)
    ctx.rectangle(0, 407, 930, 133)
    ctx.fill()
    for index, kind in enumerate(ALIASES):
        x = 35 + index*98
        label(kind.removeprefix('mime-paper-').title(), x, 112, 13)
        for y, size, scale in [(145, 16, 1), (194, 24, 1), (241, 32, 2),
                               (341, 48, 1), (420, 48, 2)]:
            icon = draw(kind, size) if scale == 1 else draw_hidpi(kind, size*scale)
            ctx.set_source_surface(icon, x, y)
            ctx.paint()
    label('16px, 24px, 32px at 2×, 48px and 48px at 2× on dark', 32, 564, 14, .35)
    canvas.write_to_png(str(filename))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--gallery', type=Path)
    args = parser.parse_args()
    verify()
    if args.gallery:
        gallery(args.gallery)
