"""Draw six deterministic, seamless desktop tiles for Xfdesktop."""
import cairo
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
surface = cairo.ImageSurface(cairo.FORMAT_RGB24,8,8)
cr = cairo.Context(surface)
color = json.loads((root/'design/platinum.json').read_text())['colors']['desktop']
rgb = tuple(int(color[i:i+2],16)/255 for i in (1,3,5))
cr.set_source_rgb(*rgb)
cr.paint()
for y in range(8):
    for x in range(8):
        if (x-y)%4==0:
            delta = (1 if (x+y)%8<4 else -1)*.035
            cr.set_source_rgb(*(v+delta for v in rgb))
            cr.rectangle(x,y,1,1)
            cr.fill()
out = root/'payload/backgrounds/Platinum'
out.mkdir(parents=True,exist_ok=True)
surface.write_to_png(str(out/'Weave.png'))

# Tile edges wrap on integral periods. Keep contrast low under desktop labels.
def tile(name, colors, sample):
    image = cairo.ImageSurface(cairo.FORMAT_RGB24, 32, 32)
    brush = cairo.Context(image)
    palette = [tuple(bytes.fromhex(h)) for h in colors.split()]
    for y in range(32):
        for x in range(32):
            brush.set_source_rgb(*(v/255 for v in palette[sample(x, y)]))
            brush.rectangle(x, y, 1, 1)
            brush.fill()
    image.write_to_png(str(out/(name+'.png')))


tile('Graph', '8eb4c2 7098a8 a9c9d5 7ca2b2',
     lambda x,y: 1 if 0 in (x,y) else 2 if 1 in (x,y) else 3 if not (x%8 and y%8) else 0)
tile('Tartan', '789b94 628782 4c7471 9db7a5',
     lambda x,y: 3 if 12 in (x%16,y%16) else int(x%16<6)+int(y%16<6))
tile('Dunes', 'cdb896 b59a7a dfcda8',
     lambda x,y: [1,2,0,0,0,0,0,0][(y-abs(x%16-8))%8])
tile('Confetti', 'aba3c4 71658d d6c6da 8c80a6',
     lambda x,y: (1 + (y//8)%3) if (x-5*(y//8))%16 in (2,3) and y%8 in (3,4) else 0)
tile('Slate', '626e83 596479 717d91',
     lambda x,y: 1 if (x+y)%8==0 else 2 if (x+y)%8==1 else 0)
