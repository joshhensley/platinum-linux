"""Build the Platinum icon theme from pinned assets and project artwork."""
import hashlib
import io
import json
from pathlib import Path
import cairo

if __package__:
    from . import (action_icons, application_art, device_art, document_icons,
                   extra_actions, file_art, icon_art, settings_art, toolbar_art)
else:
    import action_icons
    import application_art
    import device_art
    import document_icons
    import extra_actions
    import file_art
    import icon_art
    import settings_art
    import toolbar_art

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "payload/icons/Platinum"
COLORS = json.loads((ROOT / "design/platinum.json").read_text())["colors"]
SOURCES = ROOT / 'design/NineIcons'
SOURCE_NAMES = json.loads((SOURCES/'map.json').read_text())


def override_artwork(modules):
    artwork = {}
    aliases = set()
    for module in modules:
        for drawing, names in module.ALIASES.items():
            group = names.split()
            if drawing in artwork or drawing in SOURCE_NAMES or '/' in drawing:
                raise ValueError(f'Duplicate or invalid artwork key: {drawing}')
            if not group or len(set(group)) != len(group) or aliases.intersection(group):
                raise ValueError(f'Empty or conflicting icon alias group: {drawing}')
            artwork[drawing] = (names, module.draw)
            aliases.update(group)
    result = {}
    for drawing, names in SOURCE_NAMES.items():
        remaining = ' '.join(name for name in names.split() if name not in aliases)
        if remaining:
            result[drawing] = remaining
    result.update({drawing: names for drawing, (names, _) in artwork.items()})
    return result, artwork


NAMES, OVERRIDES = override_artwork((action_icons, document_icons))


class Drawing:
    def __init__(self, size, *, hidpi=False):
        self.image = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
        self.ctx = cairo.Context(self.image)
        self.hidpi = hidpi
        if not hidpi:
            self.ctx.set_antialias(cairo.ANTIALIAS_NONE)
        self.ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        self.ctx.set_line_cap(cairo.LINE_CAP_SQUARE)
        self.ctx.scale(size/32, size/32)
        self.weight = 1 if hidpi else 32/size

    def color(self, color):
        h = COLORS.get(color, color).lstrip("#")
        self.ctx.set_source_rgb(*[int(h[k:k+2],16)/255 for k in (0,2,4)])

    def paint(self, color, edge=None, width=None):
        if color:
            self.color(color)
            self.ctx.fill_preserve()
        if edge:
            self.color(edge)
            self.ctx.set_line_width(width or self.weight)
            self.ctx.stroke()
        self.ctx.new_path()

    def poly(self, color, *coords, edge="ink"):
        for x,y in zip(coords[::2],coords[1::2]):
            self.ctx.line_to(x+.5,y+.5)
        self.ctx.close_path()
        self.paint(color,edge)

    def box(self, color, x,y,w,h, edge=None):
        self.ctx.rectangle(x,y,w,h)
        self.paint(color,edge)

    def dot(self, color, x,y,r, edge="ink"):
        self.ctx.arc(x,y,r,0,6.284)
        self.paint(color,edge)

    def landscape(self,x,y,w):
        self.ctx.save()
        self.ctx.translate(x,y)
        self.ctx.scale(w/16,w/16)
        self.box("94d8ff",0,0,16,13,"ink")
        self.dot("ffe368",12,4,2,None)
        self.poly("35986e",1,9,5,4,12,11,1,11,edge=None)
        self.poly("83bd42",5,11,11,6,14,9,14,11,edge=None)
        self.ctx.restore()

    def render(self,name):
        b = self.box
        if name=="viewer":
            b("paper",2,4,28,24,"ink")
            self.landscape(4,6,24)
        elif name in ("grid","list"):
            for y in (5,17):
                for x in ([5] if name=="list" else [5,17]):
                    b("glint",x,y,9,9,"ink")
                    b("thumb",x+1,y+1,7,2)
                    if self.hidpi:
                        b("focus",x+1,y+7.5,7,.5)
                        b("paper",x+1,y+3,7,.5)
                if name=="list":
                    b("ink",17,y+2,11,2)
                    b("ridge",17,y+6,8,2)
        else:
            raise ValueError(name)
        return self.image


def source_images():
    """Verify the exact source set, then index by actual pixel width."""
    hashes = {path.removeprefix('./'):digest for digest,path in
              (line.split('  ',1) for line in (SOURCES/'SHA256SUMS').read_text().splitlines())}
    needed = {path for key in SOURCE_NAMES if '/' in key for path in key.split()}
    if needed != hashes.keys():
        raise ValueError('NineIcons mapping and source inventory differ')
    images = {}
    for name, digest in hashes.items():
        src = SOURCES/name
        if not src.resolve().is_relative_to(SOURCES) or src.is_symlink():
            raise ValueError(name)
        data = src.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(name)
        image = cairo.ImageSurface.create_from_png(io.BytesIO(data))
        if image.get_width() != image.get_height():
            raise ValueError(name)
        images[name] = (image.get_width(),data,image)
    return images


def raster(original, size, padding=0):
    image = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(image)
    ratio = size / (original.get_width() - 2*padding)
    ctx.scale(ratio, ratio)
    ctx.set_source_surface(original, -padding, -padding)
    ctx.get_source().set_filter(cairo.FILTER_NEAREST)
    ctx.paint()
    return image


def high_density(drawing, pixels):
    """Render paths at the requested physical resolution. No bitmap fallback."""
    if drawing in action_icons.ALIASES:
        return action_icons.draw(drawing, pixels, hidpi=True)
    if drawing in document_icons.ALIASES:
        return document_icons.draw_hidpi(drawing, pixels)
    if '/' not in drawing:
        return Drawing(pixels, hidpi=True).render(drawing)
    stem = Path(drawing.split()[-1]).stem
    canvas = icon_art.Canvas(pixels)
    for module in (icon_art, device_art, settings_art, file_art,
                   toolbar_art, extra_actions, application_art):
        if module.render(canvas, stem):
            return canvas.image
    raise ValueError(f'Missing high-density artwork: {drawing}')


def generate():
    images = source_images()
    paths = {}
    rendered = {}
    for size in (16, 24, 32, 48):
        for scale in (1, 2, 3, 4):
            pixels = size * scale
            key = f"{size}x{size}" + (f"@{scale}" if scale != 1 else "")
            directory = THEME/key
            directory.mkdir(parents=True,exist_ok=True)
            paths[key] = f"[{key}]\nSize={size}\nScale={scale}\nType=Fixed\n"
            for drawing, aliases in NAMES.items():
                choices = sorted((images[k] for k in drawing.split()), key=lambda it: it[0]) if '/' in drawing else []
                # Keep native 1× artwork. Fill missing large sizes and every
                # density above 1× from the new paths.
                if scale > 1 or (choices and choices[-1][0] < pixels):
                    cache_key = drawing, pixels
                    if cache_key not in rendered:
                        rendered[cache_key] = png(high_density(drawing, pixels))
                    data = rendered[cache_key]
                elif choices:
                    width, data, source = next(it for it in choices if it[0] >= pixels)
                    if width != pixels:
                        padding = 3 if drawing == "actions/24/go-next.png" else 0
                        data = png(raster(source, pixels, padding))
                elif drawing in OVERRIDES:
                    data = png(OVERRIDES[drawing][1](drawing, size))
                else:
                    data = png(Drawing(size).render(drawing))
                for alias in aliases.split():
                    if alias != Path(alias).name:
                        raise ValueError(alias)
                    (directory/(alias+'.png')).write_bytes(data)
    (THEME/'index.theme').write_text(
        "[Icon Theme]\nName=Platinum\nComment=Classic desktop icons with high-density artwork\n"
        "Inherits=Adwaita,hicolor\nDirectories=16x16,24x24,32x32,48x48\n"
        "ScaledDirectories=" + ",".join(name for name in paths if "@" in name)
        + "\n\n" + "\n".join(paths.values()))


def png(image):
    stream = io.BytesIO()
    image.write_to_png(stream)
    return stream.getvalue()


if __name__ == '__main__':
    generate()
