"""Compare two installed icon themes at the same physical output size."""
import argparse
from pathlib import Path
import cairo


def compare(before, after, output):
    # All assets are drawn at their original 96 physical pixels.
    rows = (
        ('user-home', 'folder', 'user-trash-full', 'drive-harddisk', 'media-optical',
         'org.xfce.settings.appearance', 'org.xfce.workspaces'),
        ('text-x-generic', 'image-x-generic', 'application-pdf', 'document-save',
         'edit-cut', 'edit-find', 'go-previous'),
    )
    width, height = 930, 524
    sheet = cairo.ImageSurface(cairo.FORMAT_RGB24, width, height)
    ctx = cairo.Context(sheet)

    def box(x,y,w,h,value):
        ctx.set_source_rgb(value,value,value)
        ctx.rectangle(x,y,w,h)
        ctx.fill()

    def text(x,y,size,label):
        ctx.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
        ctx.set_source_rgb(.1,.1,.13)
        ctx.set_font_size(size)
        ctx.move_to(x,y)
        ctx.show_text(label)

    box(0,0,width,height,0)
    box(2,2,width-4,height-4,.8)
    for y in range(9,35,4):
        box(12,y,width-24,2,.55)
        box(12,y+2,width-24,1,1)
    box(317,5,296,34,.8)
    text(333,28,18,'Platinum   •   Icons at 3×')
    for num, names in enumerate(rows):
        top = 46 + num*237
        box(10,top-1,width-20,229,.2)
        for i,(label,theme) in enumerate((('RC13',before),('RC14',after))):
            y = top+i*113
            box(11,y,width-22,114,1 if i==0 else .95)
            text(29,y+63,18,label)
            for col,name in enumerate(names):
                path = theme/'32x32@3'/(name+'.png')
                icon = cairo.ImageSurface.create_from_png(str(path))
                assert icon.get_width() == icon.get_height() == 96
                ctx.set_source_surface(icon,100+117*col,y+9)
                ctx.paint()
    sheet.write_to_png(str(output))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after', 'output'):
        parser.add_argument(name, type=Path)
    compare(**vars(parser.parse_args()))
