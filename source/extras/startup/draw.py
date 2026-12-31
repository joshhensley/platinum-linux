"""Render the original Platinum login backdrop and boot artwork."""
from pathlib import Path
import cairo

HERE = Path(__file__).resolve().parent


def box(ctx, x, y, width, height, color):
    ctx.set_source_rgb(*(int(color[i:i+2],16)/255 for i in (0,2,4)))
    ctx.rectangle(x,y,width,height)
    ctx.fill()


def computer(ctx, x, y, scale):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    box(ctx,2,1,12,11,'242433')
    box(ctx,4,12,8,3,'242433')
    box(ctx,3,2,10,9,'c7c8e7')
    box(ctx,4,3,8,7,'34375a')
    for i, color in enumerate(('dbe6ff','b8b5eb','f0a0a2','f6d58c')):
        box(ctx,5,4+i,6,1,color)
    box(ctx,5,12,6,2,'a6abce')
    ctx.restore()


def label(ctx, text, x, y, size, color, weight=cairo.FONT_WEIGHT_BOLD):
    ctx.select_font_face('sans-serif',cairo.FONT_SLANT_NORMAL,weight)
    ctx.set_font_size(size)
    ctx.set_source_rgb(*(int(color[i:i+2],16)/255 for i in (0,2,4)))
    w = ctx.text_extents(text).width
    ctx.move_to(x-w/2,y)
    ctx.show_text(text)


# LightDM scales a backdrop to the display. Rasterize the type and bevel at
# 4K, preserving the clear area for the native greeter on smaller screens.
login = cairo.ImageSurface(cairo.FORMAT_RGB24, 3840, 2160)
c = cairo.Context(login)
c.scale(login.get_width()/1600, login.get_height()/900)
box(c,0,0,1600,900,'686989')
for row in range(0,900,8):
    for column in range(0,1600,8):
        box(c,column+row%16//4,row,2,2,'777998')
        box(c,column+4,row+4,2,2,'595b7a')
box(c,580,129,444,104,'444563')
box(c,576,125,444,104,'242433')
box(c,579,128,438,98,'d8d8e8')
box(c,579,128,438,2,'f8f8fb')
computer(c,679,151,3)
label(c,'Platinum',820,177,31,'242433')
label(c,'Xfce sign-in',822,200,15,'484a69',cairo.FONT_WEIGHT_NORMAL)
login.write_to_png(str(HERE/'login.png'))

# Plymouth positions the watermark at its intrinsic size. Keep it clear of
# the password and progress areas on low-resolution boot framebuffers.
boot = cairo.ImageSurface(cairo.FORMAT_ARGB32, 396, 176)
c = cairo.Context(boot)
box(c,6,6,390,170,'383951')
box(c,0,0,390,170,'222336')
box(c,3,3,384,164,'d9dae9')
box(c,3,3,384,3,'f9faff')
box(c,3,164,384,3,'9293af')
computer(c,163,18,4)
label(c,'Welcome to Platinum',195,119,24,'242433')
label(c,'Starting Linux',195,144,15,'444665',cairo.FONT_WEIGHT_NORMAL)
boot.write_to_png(str(HERE/'watermark.png'))
