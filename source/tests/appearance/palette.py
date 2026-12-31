"""Check palette contrast and the desktop tile set without a display."""
from pathlib import Path
import re
import cairo

root = Path(__file__).resolve().parents[2]/'payload'
styles = [root/'themes/Platinum/gtk-3.0/palette.css']
styles += sorted((root/'themes').glob('Platinum-*/gtk-3.0/gtk.css'))
patterns = sorted((root/'backgrounds/Platinum').glob('*.png'))
assert len(styles) == len(patterns) == 6
colors = set()
for style in styles:
    css = style.read_text()
    if style != styles[0]:
        assert (style.parent/'../../Platinum/gtk-3.0/gtk.css').resolve().is_file()
    palette = dict(re.findall(r'@define-color pt_(\w+) #([A-Fa-f0-9]{6});',css))
    assert {'select','focus','thumb','glint'} <= palette.keys()
    color = palette['select']
    colors.add(color)
    rgb = [n/255 for n in bytes.fromhex(color)]
    linear = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    luminance = sum(c*v for c,v in zip((.2126,.7152,.0722),linear))
    contrast = 1.05/(luminance+.05)
    print(style.parents[1].name, color, 'white contrast', round(contrast,2))
    assert contrast >= 4.5
assert len(colors)==6
images = set()
for pattern in patterns:
    surface = cairo.ImageSurface.create_from_png(str(pattern))
    size = 8 if pattern.stem == 'Weave' else 32
    assert surface.get_width() == surface.get_height() == size
    images.add(bytes(surface.get_data()))
assert len(images)==6
print('PASS six distinct tiles and six high-contrast highlights')
