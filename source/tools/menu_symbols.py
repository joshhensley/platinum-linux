"""Build the Xfce menu variants from local vector masters at their stable paths."""
import json
from itertools import groupby
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

import cairo

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT/'design/menu'
DEST = ROOT/'payload/platinum/menu'
SVG = 'http://www.w3.org/2000/svg'


def small_icon(name, rows):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 16 16" shape-rendering="crispEdges">']
    for y,row in enumerate(rows):
        x = 0
        for color, pixels in groupby(row):
            width = len(list(pixels))
            if color:
                lines.append(f'<path fill="#{color}" d="M{x} {y}h{width}v1H{x}Z"/>')
            x += width
        assert x == 16
    (DEST/(name+'.svg')).write_text('\n'.join(lines+['</svg>','']))


def small_apple():
    # Xfce filters standalone SVGs from their intrinsic dimensions. Keep the
    # 1x glyph on its original grid so its 123 solid pixels survive filtering.
    source = cairo.ImageSurface.create_from_png(str(DESIGN/'apple.png'))
    assert (source.get_width(),source.get_height()) == (12,15)
    data = source.get_data()
    rows = [[None]*16 for _ in range(16)]
    for y in range(15):
        for x in range(12):
            offset = y*source.get_stride()+x*4
            value = int.from_bytes(data[offset:offset+4],sys.byteorder)
            if value >> 24:
                assert value >> 24 == 255
                rows[y][x+2] = f'{value & 0xffffff:06x}'
    small_icon('apple-color',rows)
    small_icon('apple-black',[['000000' if c else None for c in row] for row in rows])


def distro(name, color):
    """Reserve an optical margin for the bevel around the picker buttons."""
    source = ET.parse(DESIGN/'simple-icons'/(name+'.svg')).getroot()
    path, = source.findall(f'{{{SVG}}}path')
    assert source.get('viewBox') == '0 0 24 24'
    shade = ''.join(f'{v*3//4:02x}' for v in bytes.fromhex(color))
    for variant in ('black', 'color'):
        fill = '#000'
        gradient = ''
        if variant == 'color':
            fill = 'url(#ink)'
            gradient = f'''  <defs>
    <linearGradient id="ink" x2="0" y2="1">
      <stop offset=".35" stop-color="#{color}"/>
      <stop offset="1" stop-color="#{shade}"/>
    </linearGradient>
  </defs>
'''
        # Keep Debian's fine inner brushstroke connected at panel sizes.
        stroke = (f' stroke="{fill}" stroke-width=".28" stroke-linejoin="round"'
                  if name == 'debian' else '')
        svg = f'''<svg xmlns="{SVG}" width="64" height="64" viewBox="-1 -1 26 26">
{gradient}  <path fill="{fill}"{stroke} d="{path.attrib['d']}"/>
</svg>
'''
        (DEST/f'{name}-{variant}.svg').write_text(svg)


def generate():
    DEST.mkdir(parents=True, exist_ok=True)
    small_apple()
    hires = DEST/'hires'
    hires.mkdir(exist_ok=True)
    # Include the highlights in the black silhouette too, including the leaf.
    apple = (DESIGN/'apple.svg').read_text()
    (hires/'apple-color.svg').write_text(apple)
    tree = ET.fromstring(apple)
    for path in tree:
        del path.attrib['fill']
    ET.register_namespace('', SVG)
    (hires/'apple-black.svg').write_text(ET.tostring(tree, encoding='unicode')+'\n')
    for name, item in json.loads((DESIGN/'distro.json').read_text()).items():
        distro(name, item['color'])


if __name__ == '__main__':
    generate()
