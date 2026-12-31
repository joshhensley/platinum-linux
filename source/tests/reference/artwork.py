"""Read shipped cursors and XPM controls without opening a display."""
from pathlib import Path
from struct import unpack_from
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
import cursors


def pointers():
    aliases = set()
    for names, (hx, hy), frames in cursors.roles():
        role = names.split()[0]
        folder = cursors.DEST/'cursors'
        data = (folder/role).read_bytes()
        for name in names.split():
            assert (folder/name).read_bytes() == data, name
            aliases.add(name)
        size_count = len(frames)*4
        assert unpack_from('<4sIII', data) == (b'Xcur', 16, 0x10000, size_count)
        for i in range(size_count):
            kind, side, pos = unpack_from('<3I', data, 16+12*i)
            scale = 1+i//len(frames)
            assert kind == 0xfffd0002 and side == scale*24
            assert unpack_from('<9I', data, pos) == (36, kind, side, 1, side, side,
                                                     hx*scale, hy*scale, 125 if len(frames)>1 else 0)
            pixels = unpack_from(f'<{side*side}I', data, pos+36)
            original = frames[i % len(frames)]
            assert pixels[(hy*side+hx)*scale] == original[hx, hy], role
            if scale == 1 or role in ('xterm', 'vertical-text', 'cross'):
                assert all(value == original.get((j%side//scale, j//side//scale), 0)
                           for j, value in enumerate(pixels)), role
            else:
                # Real contour coverage inside logical cells, with a comparable footprint.
                assert any(0 < value >> 24 < 255 for value in pixels), role
                area = sum(value >> 24 for value in pixels)/(255*scale**2)
                assert .85*len(original) < area < 1.15*len(original), role
    print(f'PASS {len(aliases)} Xcursor names, original masks, hotspots and native contours at 2×–4×')


def read_xpm(path):
    lines = [line.split('"')[1] for line in path.read_text().splitlines() if line.startswith('"')]
    width, height, count, cpp = map(int, lines[0].split())
    assert cpp == 1 and len(lines) == height+count+1
    colors = {line[0]: line.split()[-1].lower() for line in lines[1:count+1]}
    rows = lines[1+count:]
    assert all(len(row) == width for row in rows)
    return [[colors[ch] for ch in row] for row in rows]


def frames():
    base = ROOT/'payload/themes'
    for name in ('close', 'hide', 'maximize', 'shade', 'menu', 'stick', 'maximize-toggled',
                 'shade-toggled', 'stick-toggled', 'bottom-right'):
        for state in ('active', 'inactive') if name == 'bottom-right' else (
                'active', 'inactive', 'pressed', 'prelight'):
            path = f'xfwm4/{name}-{state}.xpm'
            small = read_xpm(base/'Platinum'/path)
            large = read_xpm(base/'Platinum-2x'/path)
            doubled = [[p for p in row for _ in range(2)] for row in small for _ in range(2)]
            assert len(large) == len(doubled) and len(large[0]) == len(doubled[0])
            assert (large == doubled) == (state == 'inactive'), path
            for y, row in enumerate(large):
                assert row[:2] == doubled[y][:2] and row[-2:] == doubled[y][-2:], path
            if name != 'bottom-right' and state != 'inactive':
                assert len({p for row in large for p in row}) >= 24, path
    print('PASS native 2× Xfwm button gradients and resize notches, preserved frame dimensions and edges')


if __name__ == '__main__':
    pointers()
    frames()
