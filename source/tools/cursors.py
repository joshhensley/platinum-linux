"""Build the original Platinum pointer family as Xcursor v1 regular files."""
import json
import math
from pathlib import Path
from struct import pack

import cairo

ROOT = Path(__file__).resolve().parents[1]
COLORS = json.loads((ROOT / 'design/platinum.json').read_text())['colors']
BLACK, WHITE, BLUE, RED, GRAY = (
    int(COLORS[k][1:], 16) | 0xff000000 for k in ('ink', 'paper', 'select', 'alert', 'shadow'))
DEST = ROOT / 'payload/icons/Platinum-Cursors'
SIZES = (24, 48, 72, 96)


def box(x, y, w, h, color=BLACK):
    return {(i, j): color for i in range(x, x+w) for j in range(y, y+h)}


def outline(shape, color=WHITE):
    return {(x+i, y+j): color for x, y in shape
            for i in (-1, 0, 1) for j in (-1, 0, 1)} | shape


def stamp(x, y, *rows):
    colors = {'#': BLACK, 'o': WHITE, '+': GRAY, 'b': BLUE}
    return {(x+i, y+j): colors[c] for j, row in enumerate(rows)
            for i, c in enumerate(row) if c != '.'}


def watch(cx, cy):
    # A rotating second hand over a fixed hour hand.
    base = box(cx-3, cy-9, 7, 19) | box(cx-2, cy-8, 5, 17, GRAY)
    for x in range(-7, 8):
        for y in range(-7, 8):
            r = x*x + y*y
            if r <= 55:
                base[cx+x, cy+y] = BLACK if r > 40 or (r == 25 and x*y == 0) else WHITE
    base.update(box(cx-3, cy, 4, 1))
    for dx, dy in [(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1)]:
        hand = {(cx+dx*i, cy+dy*i): RED for i in range(5 if dx*dy else 6)}
        yield outline(base | hand)


def roles():
    arrow = outline(stamp(2, 2,
        '#', '##', '###', '####', '#####', '######', '#######', '########',
        '#########', '##########', '###########', '#######', '###..###',
        '##...###', '#.....###', '......###', '.......##'))
    tip, center = (2, 2), (12, 12)
    yield 'left_ptr default arrow top_left_arrow context-menu', tip, [arrow]
    beam = outline(box(12, 4, 1, 17) | box(9, 4, 7, 1) | box(9, 20, 7, 1))
    yield 'xterm text', center, [beam]
    yield 'vertical-text', center, [{(y, x): c for (x, y), c in beam.items()}]
    yield 'watch wait', center, list(watch(12, 12))
    yield 'left_ptr_watch progress 08e8e1c95fe2fc01f976f1e063a24ccd', tip, [
        face | arrow for face in watch(15, 13)]
    palm = stamp(4, 10,
        '.....#oo#oo#oo##', '.##..#oo#oo#oo#o#', '#oo###oooooooooo#',
        '#ooo##oooooooooo#', '.#oooooooooooooo#', '..#oooooooooooo+#',
        '...#ooooooooooo+#', '....#ooooooooo+#', '.....#oooooooo+#',
        '......#oooooo+#', '......#+++++++#', '......#########')
    finger = stamp(9, 2, '.##', '#oo#', '#oo#', '#oo#', '#oo#',
                   '#oo####', '#oo#oo####', '#oo#oo#oo##')
    yield 'pointer hand1 hand2 pointing_hand e29285e634086352946a0e7090d73106', (10, 2), [palm | finger]
    fist = stamp(9, 7, '.##.##.##', '#oo#oo#oo##', '#oo#oo#oo#o#')
    yield 'grabbing closedhand closed_hand', center, [palm | fist]
    fingers = {(9+x, 9-y): BLACK if x%3 == 0 or y == height-1 else WHITE
               for x, height in enumerate((6,7,7,7,8,8,7,7,7,6,5,5,4))
               for y in range(height)}
    yield 'grab openhand open_hand', center, [palm | fingers]
    yield 'cross crosshair tcross cell diamond_cross cross_reverse', center, [
        outline(box(3,12,19,1) | box(12,3,1,19))]
    for name, badge in [
        ('copy dnd-copy', box(13,16,7,1) | box(16,13,1,7)),
        ('alias dnd-link', stamp(13,13, '...####','.....##','....#.#','...#..#','..#','.##','###')),
        ('not-allowed no-drop dnd-none X_cursor forbidden', {(16+i,16+s*i): RED
             for i in range(-3,4) for s in (-1,1)}),
        ('help question_arrow dnd-ask', stamp(14,13,'.###','#...#','....#','...#','..#','','..#'))]:
        yield name, tip, [arrow | box(11,11,11,11) | box(12,12,9,9,WHITE) | badge]
    for name in ('zoom-in', 'zoom-out'):
        lens = {(x,y): BLACK if (x-9)**2+(y-9)**2 >= 36 else WHITE
                for x in range(2,17) for y in range(2,17) if (x-9)**2+(y-9)**2 <= 49}
        handle = {(i,i+j):BLACK for i in range(14,22) for j in (-1,0,1)}
        lens.update(box(5,9,9,1))
        if name == 'zoom-in':
            lens.update(box(9,5,1,9))
        yield name, (9,9), [outline(lens | handle)]
    horizontal = box(3,11,19,3)
    diagonal = {(i, j): BLACK for i in range(4,21) for j in (i-1,i,i+1)}
    for side in (1,-1):
        for i in range(5):
            horizontal.update(box(12+side*(9-i),12-i,1,2*i+1))
        for x in range(7):
            for y in range(7-x):
                diagonal[12+side*(8-x),12+side*(8-y)] = BLACK
    vertical = {(y,x): c for (x,y),c in horizontal.items()}
    yield 'ew-resize w-resize e-resize left_side right_side col-resize sb_h_double_arrow h_double_arrow size_hor split_h', center, [outline(horizontal)]
    yield 'ns-resize n-resize s-resize top_side bottom_side row-resize sb_v_double_arrow v_double_arrow size_ver split_v', center, [outline(vertical)]
    yield 'move dnd-move fleur all-scroll all-resize size_all', center, [outline(vertical | horizontal)]
    yield 'nwse-resize nw-resize se-resize top_left_corner bottom_right_corner bd_double_arrow size_fdiag', center, [outline(diagonal)]
    yield 'nesw-resize ne-resize sw-resize bottom_left_corner top_right_corner fd_double_arrow size_bdiag', center, [
        outline({(24-x,y): c for (x,y),c in diagonal.items()})]


def draw(ctx, role, index):
    """Higher-density masters on the original 24-unit grid, with 1-unit keylines."""
    def color(argb):
        ctx.set_source_rgb(*((argb >> shift & 255) / 255 for shift in (16, 8, 0)))

    def paint(fill=BLACK, outline=None, width=1):
        if outline is not None:
            color(outline)
            ctx.set_line_width(2*width)
            ctx.stroke_preserve()
        color(fill)
        ctx.fill()

    def polygon(*points):
        ctx.move_to(*points[0])
        for p in points[1:]:
            ctx.line_to(*p)
        ctx.close_path()

    def line(start, end, width=1, ink=BLACK):
        ctx.move_to(*start)
        ctx.line_to(*end)
        color(ink)
        ctx.set_line_width(width)
        ctx.stroke()

    def circle(x, y, r, fill, outline=None):
        ctx.arc(x, y, r, 0, math.tau)
        paint(fill, outline)

    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if role in ('watch', 'left_ptr_watch'):
        ctx.save()
        center = (15.5, 13.5) if role == 'left_ptr_watch' else (12.5, 12.5)
        ctx.translate(*center)
        ctx.rectangle(-4.5, -10.5, 9, 21)
        paint(WHITE)
        circle(0, 0, 8.5, WHITE)
        ctx.rectangle(-3.5, -9.5, 7, 19)
        paint()
        ctx.rectangle(-2.5, -8.5, 5, 17)
        paint(GRAY)
        circle(0, 0, 7.5, BLACK)
        circle(0, 0, 6.5, WHITE)
        # Four bold quarter-hours and eight fine ticks. Keep the eight 125 ms steps.
        for i in range(12):
            ctx.save()
            ctx.rotate(i*math.tau/12)
            if i % 3:
                line((0, -5.9), (0, -5.1), .5, GRAY)
            else:
                line((0, -6), (0, -4.5))
            ctx.restore()
        line((-3.5, 0), (0, 0))
        ctx.rotate(index*math.tau/8)
        line((0, 0), (0, -5.7), .9, RED)
        circle(0, 0, .8, RED)
        ctx.restore()
        if role == 'watch':
            return

    if role in ('left_ptr', 'left_ptr_watch', 'copy', 'alias', 'not-allowed', 'help'):
        polygon((2, 2), (2.5, 2), (13.6, 13), (8.1, 13), (11, 18.4), (8.8, 19.5),
                (5.9, 14), (2, 17.5))
        paint(BLACK, WHITE)
        if role in ('left_ptr', 'left_ptr_watch'):
            return
        ctx.rectangle(11, 11, 11, 11)
        paint()
        ctx.rectangle(12, 12, 9, 9)
        paint(WHITE)
        if role == 'copy':
            line((13, 16.5), (20, 16.5))
            line((16.5, 13), (16.5, 20))
        elif role == 'alias':
            line((13.5, 19.5), (19.5, 13.5), 1.3)
            polygon((13, 20), (13, 17), (16, 20))
            polygon((20, 13), (20, 17), (16, 13))
            paint()
        elif role == 'not-allowed':
            for y in (13.4, 19.6):
                line((13.4, y), (19.6, 33-y), 1.3, RED)
        else:
            ctx.move_to(14.5, 15.2)
            ctx.curve_to(14.5, 12.8, 18.5, 12.8, 18.5, 15)
            ctx.curve_to(18.5, 16.4, 16.5, 16.2, 16.5, 18)
            color(BLACK)
            ctx.set_line_width(1.2)
            ctx.stroke()
            circle(16.5, 19.4, .7, BLACK)
    elif role in ('pointer', 'grab', 'grabbing'):
        # Share the thumb and cuff. Each fingertip has a rounded crown and
        # a short internal stroke where it meets the next finger.
        heights = {'pointer': (2.5, 7.5, 8.5, 10.5),
                   'grab': (3.5, 2.5, 3.5, 5.5),
                   'grabbing': (7.5, 7.5, 7.5, 8.5)}[role]
        ctx.move_to(10.5, 21.5)
        ctx.line_to(5, 14.5)
        ctx.curve_to(3.2, 12, 5.2, 10.3, 7.2, 12)
        ctx.line_to(9.5, 14)
        for x, y, right in zip((9.5, 12.5, 15.5, 18.5), heights, (12.5, 15.5, 18.5, 20.5)):
            ctx.line_to(x, y+1.7)
            if role == 'pointer' and x == 9.5:
                # A short flat tip keeps the original hotspot fully opaque.
                ctx.curve_to(x, y+.4, x+.1, y, 10, y)
                ctx.line_to(12, y)
                ctx.curve_to(right-.1, y, right, y+.4, right, y+1.7)
            else:
                ctx.curve_to(x, y-.5, right, y-.5, right, y+1.7)
        ctx.line_to(20.5, 15)
        ctx.line_to(17.5, 21.5)
        ctx.close_path()
        color(WHITE)
        ctx.fill_preserve()
        color(BLACK)
        ctx.set_line_width(1)
        ctx.stroke()
        polygon((10, 20), (17, 20), (20, 14.5), (20, 15), (17.2, 21), (10.7, 21))
        paint(GRAY)
        for i in range(3):
            x = 12.5+3*i
            line((x, min(heights[i:i+2])+1.6), (x, 12))
    elif role in ('zoom-in', 'zoom-out'):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        line((14, 14), (21, 21), 4.4, WHITE)
        circle(9.5, 9.5, 7.3, BLACK, WHITE)
        line((14, 14), (21, 21), 2.4)
        circle(9.5, 9.5, 6, WHITE)
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        line((5, 9.5), (14, 9.5))
        if role == 'zoom-in':
            line((9.5, 5), (9.5, 14))
    elif role in ('xterm', 'vertical-text', 'cross'):
        if role == 'vertical-text':
            ctx.translate(25, 0)
            ctx.rotate(math.pi/2)
        if role == 'cross':
            ctx.rectangle(3, 12, 19, 1)
            ctx.rectangle(12, 3, 1, 19)
        else:
            ctx.rectangle(12, 4, 1, 17)
            ctx.rectangle(9, 4, 7, 1)
            ctx.rectangle(9, 20, 7, 1)
        ctx.set_line_join(cairo.LINE_JOIN_MITER)
        paint(BLACK, WHITE)
    elif role in ('ew-resize', 'ns-resize', 'move'):
        ctx.translate(12.5, 12.5)
        if role == 'ns-resize':
            ctx.rotate(math.pi/2)
        for _ in range(2 if role == 'move' else 1):
            polygon((-10, 0), (-5, -5), (-5, -1.5), (5, -1.5), (5, -5), (10, 0),
                    (5, 5), (5, 1.5), (-5, 1.5), (-5, 5))
            ctx.rotate(math.pi/2)
        paint(BLACK, WHITE)
    elif role in ('nwse-resize', 'nesw-resize'):
        if role == 'nesw-resize':
            ctx.translate(25, 0)
            ctx.scale(-1, 1)
        polygon((4, 4), (11, 4), (8.4, 6.6), (18.4, 16.6), (21, 14),
                (21, 21), (14, 21), (16.6, 18.4), (6.6, 8.4), (4, 11))
        paint(BLACK, WHITE)
    else:
        raise ValueError(role)


def raster(role, index, pixels, size):
    if size == 24:
        return tuple(pixels.get((x, y), 0) for y in range(size) for x in range(size))
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(surface)
    ctx.scale(size/24, size/24)
    draw(ctx, role, index)
    surface.flush()
    # Both Xcursor and Cairo use premultiplied ARGB.
    return tuple(surface.get_data().cast('I'))


def xcursor(role, hot, frames):
    # Little endian header, table of contents, then uncompressed ARGB image chunks.
    count = len(SIZES)*len(frames)
    header = pack('<4sIII', b'Xcur', 16, 0x10000, count)
    chunks = bytearray()
    for size in SIZES:
        scale = size // 24
        for index, pixels in enumerate(frames):
            assert hot in pixels and all(0 <= min(p) and max(p) < 24 for p in pixels)
            header += pack('<3I', 0xfffd0002, size, 16 + count*12 + len(chunks))
            chunks.extend(pack('<9I', 36, 0xfffd0002, size, 1, size, size,
                               hot[0]*scale, hot[1]*scale, 125 if len(frames)>1 else 0))
            chunks.extend(pack(f'<{size*size}I', *raster(role, index, pixels, size)))
    return header + chunks


if __name__ == '__main__':
    (DEST/'cursors').mkdir(parents=True, exist_ok=True)
    (DEST/'index.theme').write_text('[Icon Theme]\nName=Platinum-Cursors\n'
                                    'Comment=Classic Platinum pointers\nInherits=Adwaita\n')
    for names, hotspot, images in roles():
        data = xcursor(names.split()[0], hotspot, images)
        for name in names.split():
            (DEST/'cursors'/name).write_bytes(data)
