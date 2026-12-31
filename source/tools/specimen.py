"""Render the design sheet and report real Pango ink metrics at 96 dpi."""
import json
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
spec = json.loads((root/'design/platinum.json').read_text())
colors = spec['colors']
css = root/'payload/themes/Platinum/gtk-3.0/palette.css'
css.parent.mkdir(parents=True, exist_ok=True)
css.write_text(''.join(f'@define-color pt_{k} {v};\n' for k,v in colors.items()))
if sys.argv[1:] == ['--palette-only']:
    raise SystemExit(0)

import cairo, gi
gi.require_version("Pango","1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo

out = root/'docs/evidence/g04'
out.mkdir(parents=True,exist_ok=True)
for scale in [1,2]:
    image = cairo.ImageSurface(cairo.FORMAT_RGB24, 560*scale, 344*scale)
    cr = cairo.Context(image)
    cr.scale(scale,scale)
    def fill(key):
        h=colors[key]
        cr.set_source_rgb(*(int(h[i:i+2],16)/255 for i in (1,3,5)))
    def rect(x,y,w,h,c):
        fill(c)
        cr.rectangle(x,y,w,h)
        cr.fill()
    def text(x,y,s,role='heading',color='ink'):
        layout = PangoCairo.create_layout(cr)
        PangoCairo.context_set_resolution(layout.get_context(),96)
        layout.set_font_description(Pango.FontDescription.from_string(spec['fonts'][role]))
        layout.set_text(s,-1)
        ink,logical=layout.get_pixel_extents()
        assert not layout.get_unknown_glyphs_count(),s
        fill(color)
        cr.move_to(x,y)
        PangoCairo.show_layout(cr,layout)
        return ink,logical
    rect(0,0,560,344,'surface')
    rect(0,0,560,22,'frame')
    for i in range(6):
        for x in (6,364):
            rect(x,4+i*2,190,1,'paper')
            rect(x,5+i*2,190,1,'ridge')
    text(217,3,'Platinum   /   '+str(scale)+'×')
    for i,(k,h) in enumerate(colors.items()):
        x,y=14+77*(i%7),34+77*(i//7)
        rect(x,y,70,36,'ink')
        rect(x+1,y+1,68,34,k)
        text(x,y+38,k)
        text(x,y+53,h,'label')
    rect(14,190,532,140,'paper')
    text(26,198,'Specimen')
    text(207,198,'Ink at scale')
    text(340,198,'G01 at scale')
    for i,(s,w,h) in enumerate([('File',20,9),('Developer',64,11),('Infinite HD',63,9),('ADB Parser',56,8),('Open',30,11),('OK',15,9)]):
        y=215+16*i
        a,b=text(26,y,s,'label' if i==3 else 'heading')
        assert a.y>=0 and a.y+a.height<=16 and b.width<170
        text(207,y,f'{a.width*scale} × {a.height*scale}','body')
        text(340,y,f'{w*scale} × {h*scale}','body')
        print(scale,s,a.width*scale,a.height*scale,'advance',b.width*scale)
    a,b=text(26,312,'Édition   Ångström   gyjpq   Ελληνικά   العربية','body')
    assert a.y+a.height<=18 and b.width<520
    image.write_to_png(str(out/f'{scale}x.png'))
