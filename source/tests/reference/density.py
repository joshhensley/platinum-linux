"""Compare paired GTK/Xfwm captures to measured Mac OS 9 RGB and text probes."""
import argparse
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT/'docs/evidence'
# Each line maps an independent native 9.0 scan to an aligned point in the
# 387×219 logical test window. Exclude adjacent controls outside each scan.
PROBES = [
    ('Active title', 'overlap', 'frame', 17, 22, 'specimen', 57, 0),
    ('Inactive title', 'overlap', 'frame', 1, 16, 'inactive', 57, 0),
    ('Close', 'overlap', 'close', 0, 20, 'specimen', 0, 4),
    ('Zoom and shade', 'overlap', 'right', 0, 37, 'specimen', 350, 4),
    ('Menu bar', 'overlap', 'bar', 0, 20, 'specimen', 80, 22),
    ('File and first row', 'open', 'highlight', 0, 38, 'menu', 11, 22),
    ('Selection edge', 'open', 'left', 3, 8, 'menu', 6, 45),
    ('Separator', 'open', 'separator', 0, 9, 'menu', 90, 89),
    ('Default ring', 'setup', 'button', 4, 26, 'specimen', 162, 114),
    ('Left bevel', 'setup', 'left', 4, 8, 'specimen', 152, 124),
    ('Right bevel', 'setup', 'right', 0, 9, 'specimen', 208, 124),
    ('Track', 'overlap', 'track', 1, 16, 'specimen', 364, 88),
    ('Thumb and shadow', 'overlap', 'scroll', 0, 31, 'specimen', 371, 43),
]
# x and y are the ink search origin, top is relative to the G01 native
# window or menu edge once translated into the specimen. Measure only the
# baseline alignment for centered titles. Xfwm omits the Finder proxy icon.
TEXT = [
    ('Developer', 'specimen', 145, 3, 85, 16, None, 6),
    ('Infinite HD', 'inactive', 145, 3, 85, 16, None, 6),
    ('File', 'specimen', 10, 24, 30, 16, 13, 27),
    ('Open', 'menu', 18, 58, 60, 16, 28, 61),
    ('Print', 'menu', 18, 75, 60, 16, 28, 77),
    ('OK', 'specimen', 160, 121, 50, 12, 177, 122),
]


def native():
    scans, ink = {}, {}
    for line in (EVIDENCE/'G01-pixels.txt').read_text().splitlines():
        if line.startswith('['):
            scene = line[1:-1]
        elif line:
            name, _, rest = line.partition(' (')
            values = rest.split(') ')[1].split()
            if values[0] in ('down', 'right'):
                pixels = []
                for item in values[1:]:
                    color, count = item.split('×')
                    pixels.extend([bytes.fromhex(color)] * int(count))
                scans[scene, name] = values[0], pixels
            elif scene in ('overlap', 'open', 'setup'):
                ink[name.rsplit(' ', 1)[0]] = tuple(map(int, values))
    return scans, ink


def load(path, scale):
    width = 387*scale
    size = f'{width}x{219*scale}'
    if subprocess.check_output(['magick', 'identify', '-format', '%wx%h', path]).decode() != size:
        raise ValueError(f'{path} requires {size} pixels')
    rgb = subprocess.check_output(['magick', path, '-depth', '8', 'rgb:-'])

    def pixel(x, y):
        start = (y*width + x)*3
        return rgb[start:start+3]
    return pixel


def atlas(path, rows):
    # Every probe gets four rows. Red in the difference row flags a change.
    width = max(map(len, rows))
    raw = b''.join(b''.join(row).ljust(width*3, b'\xee') for row in rows)
    subprocess.run(['magick', '-size', f'{width}x{len(rows)}', '-depth', '8',
                    'rgb:-', '-sample', '800%', '-strip', path], input=raw, check=True)


def compare(scale, directory, output):
    scans, ink = native()
    images = {scene: load(directory/f'{scene}.png', scale)
              for scene in ('specimen', 'menu', 'inactive')}
    passed = True
    rows = []
    print(f'{scale}× aligned samples')
    for name, guest, field, offset, length, scene, x, y in PROBES:
        direction, colors = scans[guest, field]
        target = colors[offset:offset+length]
        if len(target) != length:
            raise ValueError(f'Incomplete reference for {name}')
        # Test every physical pixel in every logical cell at both densities.
        expected = [color for color in target for _ in range(scale*scale)]
        observed = [images[scene](scale*(x+i*(direction == 'right')) + dx,
                                  scale*(y+i*(direction == 'down')) + dy)
                    for i in range(length) for dy in range(scale) for dx in range(scale)]
        pairs = list(zip(expected, observed, strict=True))
        errors = [i for i, (a, b) in enumerate(pairs) if a != b]
        print(f'{name:20} {len(pairs)-len(errors):3}/{len(pairs)}')
        if errors:
            passed = False
            print('  First mismatch in logical cell', errors[0]//(scale*scale))
        rows.extend([expected, observed,
                     [bytes((i+j)//2 for i, j in zip(a, b)) for a, b in pairs],
                     [b'\xdc\x00\x30' if a != b else b'\x16\x16\x16' for a, b in pairs], []])
    if output:
        atlas(output/f'comparison-{scale}x.png', rows)

    print('Ink threshold at half coverage. Measured vs reference width × height and top.')
    for label, scene, x, y, width, height, left, top in TEXT:
        threshold = {'Infinite HD': 170, 'Print': 170, 'Developer': 102}.get(label, 111)
        points = [(i, j) for i in range(x*scale, (x+width)*scale)
                  for j in range(y*scale, (y+height)*scale) if max(images[scene](i, j)) < threshold]
        xs, ys = zip(*points)
        w, h = max(xs)-min(xs)+1, max(ys)-min(ys)+1
        a, b = (v*scale for v in ink[label])
        print(f'{label:20} {w}×{h} y{min(ys)} vs {a}×{b} y{top*scale}')
        # The 24px outline has independent hinting and advances at 2×.
        width_error = 1 if scale == 1 else max(2, round(a*.04))
        passed &= abs(w-a) <= width_error and h == b and min(ys) == top*scale
        if left is not None:
            passed &= abs(min(xs)-left*scale) <= scale-1
    return passed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('captures', type=Path, nargs='?', default=EVIDENCE/'rc8-visual')
    parser.add_argument('--output', type=Path, help='Save comparison strips')
    args = parser.parse_args()
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
    results = [compare(s, args.captures/f'{s}x', args.output) for s in (1, 2)]
    if not all(results):
        raise SystemExit('Reference mismatches detected')
    print('PASS all RGB probes and bounded text metrics at 1× and 2×')
