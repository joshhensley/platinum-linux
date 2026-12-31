"""Render the 72px cursor artwork as a PNG for inspection. Requires pycairo."""
import sys
from pathlib import Path

import cairo

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/'tools'))
from cursors import draw, roles

surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 720, 408)
ctx = cairo.Context(surface)
ctx.set_source_rgb(.6,.6,.8)
ctx.paint()
ctx.set_font_size(13)
for index, (names, hot, frames) in enumerate(roles()):
    x, y = (index%6)*120, (index//6)*102
    label = names.split()[0]
    ctx.save()
    ctx.translate(x+24, y+5)
    ctx.scale(3, 3)
    draw(ctx, label, 0)
    ctx.restore()
    ctx.set_source_rgb(0,0,0)
    ctx.move_to(x+60-ctx.text_extents(label).width/2,y+93)
    ctx.show_text(label)
surface.write_to_png(sys.argv[1] if len(sys.argv) > 1 else 'cursors.png')
