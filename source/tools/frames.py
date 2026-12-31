"""Draw the Xfwm4 frame from the Platinum palette. Requires only Python."""
from pathlib import Path
import json

BASE = Path(__file__).resolve().parents[1]
DEST = BASE / 'payload/themes/Platinum/xfwm4'
SIZES = {DEST: 1, BASE / 'payload/themes/Platinum-2x/xfwm4': 2}
SPEC = json.loads((BASE / 'design/platinum.json').read_text())
C = SPEC['colors']
P = SPEC['pixels']
H = P['title']
B = P['control']
M = P['gap']
GRAY = {f'g{i:x}': '#' + f'{i:x}' * 6 for i in range(16)}
GRAY.update({i: '#' + f'{i:02x}' * 3 for i in range(256)})


def doubled(rows):
    return [[value for value in row for _ in range(2)] for row in rows for _ in range(2)]


def write(name, rows, hires=None):
    """Emit an indexed C XPM. No image libraries needed during generation."""
    palette = C | GRAY
    width = len(rows[0])
    assert all(len(row) == width for row in rows)
    # Xfwm reads physical pixels even when GTK runs at scale 2.
    for dest, scale in SIZES.items():
        physical = rows if scale == 1 else hires or doubled(rows)
        assert len(physical) == len(rows)*scale and all(len(row) == width*scale for row in physical)
        keys = sorted({k for row in physical for k in row}, key=str)
        symbols = dict(zip(keys, 'abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'))
        lines = [f'{width*scale} {len(rows)*scale} {len(keys)} 1']
        lines += [f'{symbols[k]} c {palette[k]}' for k in keys]
        lines.extend(''.join(symbols[k] for k in row) for row in physical)
        (dest / (name + '.xpm')).write_text(
            '/* XPM */\nstatic char * tile[] = {\n' +
            ',\n'.join('"' + line + '"' for line in lines) + '\n};\n')


def frame(active):
    state = 'active' if active else 'inactive'
    border = 'ink' if active else 'outline'
    fill = 'frame' if active else 'surface'
    light = 'paper' if active else fill
    dark = 'shadow' if active else fill
    left = [border, light, fill, fill, dark, border]
    right = [border, light, fill, fill, dark, border, border]
    title = [border, light] + [fill] * (H - 4) + [dark, border]
    for i in range(1, 6):
        band = title.copy()
        if active and i in (1, 5):
            band[M:M + B] = ['paper', 'ridge'] * (B // 2)
        width = M if i in (2, 4) else 1
        write(f'title-{i}-{state}', [[v] * width for v in band])

    write(f'left-{state}', [left])
    write(f'right-{state}', [right])
    write(f'bottom-{state}', [[v] for v in right])
    # Join the top edge to each upright. Only the inner edge gets a divider.
    write(f'top-left-{state}', [[border] + [light if y else border] +
          [fill if y > 1 else title[y]] * 3 + [title[y]] for y in range(H)])
    write(f'top-right-{state}', [[title[y]] + [fill if y > 1 else title[y]] * 3 +
          [dark if y else border] + [border] * 2 for y in range(H)])
    for side, vertical in [('left', left), ('right', right)]:
        rows = []
        for y, color in enumerate(right):
            rows.append([vertical[x] if (x if side == 'left' else len(vertical)-1-x)
                         < len(vertical)-1-y else color for x in range(len(vertical))])
        hires = None
        if active and side == 'right':
            # Two recessed diagonal notches inside the resize corner.
            hires = doubled(rows)
            for scale, tile in ((1, rows), (2, hires)):
                for x in range(scale, 4*scale):
                    for y in range(scale, 4*scale):
                        if (x+y)//scale in (4, 6):
                            tile[y][x] = 'ridge'
                            tile[y+scale][x] = 'paper'
        write(f'bottom-{side}-{state}', rows, hires)


def button_detail(rows, role, down):
    """Resolve each bevel shade and pushpin diagonal on the 2× physical grid."""
    tile = doubled(rows)
    # The interior starts after the two-pixel margin and two-pixel bevel.
    offset = 4 + (1 if role.startswith('maximize') else -1 if role.startswith('shade') else 0)
    side = 2*(B-3)
    for y in range(side):
        for x in range(side):
            row = tile[8+y]
            pos = 2*offset+x
            # Interpolate the classic six gray steps across the whole face.
            tone = (x+y)*17//6
            level = 170-tone if down else 153+tone
            if role.startswith('stick'):
                distance = abs(x-y) if role == 'stick' else abs(x+y-(side-1))
                if distance == 0:
                    level = 34
                elif distance == 1:
                    level = (level+34)//2
            elif row[pos] == 'g2':
                continue  # Preserve the square edges of the horizontal and vertical marks.
            row[pos] = level
    return tile


def button(role, state):
    """Use a 16 × 18 hit region around the visible 12 × 12 square."""
    fill = 'surface' if state == 'inactive' else 'frame'
    rows = [[fill] * (B + M) for _ in range(H - 4)]
    if state != 'inactive':
        down = state == 'pressed'
        for y in range(B):
            for x in range(B):
                if not x or not y:
                    c = 'paper' if down else 'g8'
                elif x == B - 1 or y == B - 1 or x == 1 or y == 1:
                    c = 'ink' if state == 'prelight' else 'g2'
                else:
                    v = min(15, 9 + (x + y - 4) // 3)
                    c = f'g{(19 - v if down else v):x}'
                rows[y+2][x+2] = c
        for i in range(3, B + 2):
            rows[B+2][i] = rows[i][B+2] = 'g8' if down else 'paper'
        def mark(x, y):
            rows[y+2][x+2] = 'g2'
        for i in range(2, B-1):
            if role == 'shade':
                mark(i, 5)
                mark(i, 7)
            elif role == 'shade-toggled':
                mark(i, 3)
            elif role == 'hide':
                mark(i, 9)
            elif role == 'menu':
                for y in (4, 6, 8):
                    mark(i, y)
            elif role == 'maximize' and i <= 7:
                mark(i, 7)
                mark(7, i)
            elif role == 'maximize-toggled' and i >= 5:
                mark(i, 5)
                mark(5, i)
            elif role == 'stick':
                mark(i, i)
            elif role == 'stick-toggled':
                mark(i, B-i)
    # Xfwm centers both outer controls at equal offsets. The right edge
    # carries an extra pixel of shadow, so inset its glyphs by one more.
    if role.startswith(('maximize', 'shade')):
        rows = [row[1:] + [fill] for row in rows]
    # Leave two more flat pixels between the control cluster and ridges.
    if role == 'close':
        rows = [row + [fill]*2 for row in rows]
    elif role.startswith('maximize'):
        rows = [[fill]*2 + row for row in rows]
    hires = button_detail(rows, role, down) if state != 'inactive' else None
    write(f'{role}-{state}', rows, hires)


if __name__ == '__main__':
    for dest in SIZES:
        dest.mkdir(parents=True, exist_ok=True)
    for active in (True, False):
        frame(active)
    for role in ['close', 'maximize', 'shade', 'hide', 'menu', 'stick',
                 'maximize-toggled', 'shade-toggled', 'stick-toggled']:
        for state in ['active', 'pressed', 'prelight', 'inactive']:
            button(role, state)
    # Xfwm centers the 24px Charcoal line one physical pixel too low.
    for dest, scale in SIZES.items():
        (dest / 'themerc').write_text(f"""active_text_color={C['ink']}
inactive_text_color={C['ridge']}
button_offset={-4*scale}
button_spacing=0
maximized_offset={-4*scale}
full_width_title=false
show_app_icon=false
title_horizontal_offset=0
title_shadow_active=false
title_shadow_inactive=false
title_vertical_offset_active={1-scale}
title_vertical_offset_inactive={1-scale}
""")
