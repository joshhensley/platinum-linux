"""Scalable Platinum variants for the objects most often visible in Thunar.

These use a 48-unit canvas. Outer keylines, the light from upper left and
the tab, face and spine of a lavender folder follow the NineIcons masters.
"""
import math

import cairo

INK = "24243c"
WHITE = "ffffff"
FOLDERS = {
    "folder", "system-file-manager", "folder-documents", "folder-videos",
    "folder-templates", "folder-publicshare", "folder-saved-search",
    "folder-download", "folder-drag-accept", "folder-pictures", "folder-music",
    "folder-recent", "folder-remote", "user-home", "go-home",
}


def rgb(s):
    return tuple(x / 255 for x in bytes.fromhex(s))


def ramp(x, y, width, height, *colors):
    pat = cairo.LinearGradient(x, y, x+width, y+height)
    for i, s in enumerate(colors):
        pat.add_color_stop_rgb(i/(len(colors)-1), *rgb(s))
    return pat


class Canvas:
    def __init__(self, side):
        self.image = cairo.ImageSurface(cairo.FORMAT_ARGB32, side, side)
        self.c = cairo.Context(self.image)
        self.c.scale(side/48, side/48)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.weight = max(1, 42/side)

    def paint(self, color):
        if isinstance(color, str):
            self.c.set_source_rgb(*rgb(color))
        else:
            self.c.set_source(color)

    def finish(self, fill, edge=None, width=None):
        if fill:
            self.paint(fill)
            self.c.fill_preserve()
        if edge:
            self.paint(edge)
            self.c.set_line_width(width or self.weight)
            self.c.stroke()
        self.c.new_path()

    def path(self, coords):
        self.c.move_to(*coords[0:2])
        for i in range(2, len(coords), 2):
            self.c.line_to(*coords[i:i+2])

    def poly(self, color, *coords, edge=INK, width=None):
        self.path(coords)
        self.c.close_path()
        self.finish(color, edge, width)

    def line(self, color, width, *coords):
        self.path(coords)
        self.finish(None, color, width)

    def box(self, color, x, y, w, h, edge=None):
        self.c.rectangle(x, y, w, h)
        self.finish(color, edge)

    def oval(self, color, x, y, rx, ry, edge=None):
        c = self.c
        c.save()
        c.translate(x,y)
        c.scale(rx,ry)
        c.arc(0,0,1,0,math.tau)
        c.restore()
        self.finish(color, edge)

    def shadow(self, x, y, rx, ry):
        shade = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        for pos, opacity in ((0,.68), (.62,.38), (1,0)):
            shade.add_color_stop_rgba(pos,.08,.07,.17,opacity)
        self.c.save()
        self.c.translate(x, y)
        self.c.scale(rx,ry)
        self.oval(shade,0,0,1,1)
        self.c.restore()


def face(p, x, y):
    # Embossed two-tone profile on the home folder.
    p.c.save()
    p.c.translate(x,y)
    p.poly(ramp(0,0,13,18,"ffe2b1","c18450"),0,0,15,0,15,11,13,11,13,19,0,19,edge="352011")
    p.poly("ffe1ad",0,0,7,0,5,7,8,7,8,11,9,15,11,19,0,19,edge=None)
    p.line("965533",.9,7,1,5,7,8,7,8,11,9,15,11,18)
    p.line(WHITE,.7,1,17,1,1,13,1)
    for col in (3.2,11.8):
        p.line("43291b",1.25,col,3.5,col,5.7)
    p.c.move_to(3.4,11.5)
    p.c.curve_to(4.9,14.2,10,14.5,12.8,10.6)
    p.finish(None,"46210f",1.1)
    p.c.restore()


def picture(p):
    # The tiny striped emblem on the Pictures folder.
    c = p.c
    c.save()
    c.translate(4.5,25)
    c.move_to(10,4)
    c.curve_to(10,2,11,.6,14,0)
    c.curve_to(14,2.1,12.5,4,10,4)
    p.finish("47842d")
    c.move_to(10,5)
    c.curve_to(1,1,-.1,12,6.8,19)
    c.curve_to(8.5,20,9,18.6,10.5,18.6)
    c.curve_to(13,18.6,14,21,17.7,14.4)
    c.curve_to(14,12.8,14,8,17.2,7)
    c.curve_to(15.5,3,12.7,4,10,5)
    c.clip()
    for i, tone in enumerate(("6bb72d","ffcf05","fa8a11","ea3135","ae2c96","3553bb")):
        p.box(tone,0,4+i*2.6,19,2.65)
    c.restore()


def folder(p, name):
    p.shadow(35,36,13,9)
    # Rear cover and rounded tab.
    c = p.c
    c.move_to(3.5,.7)
    c.line_to(21,9.6)
    c.curve_to(23,6,25,5.9,28.5,7.4)
    c.curve_to(33,9,36.1,12.6,36.1,17.1)
    c.line_to(36.1,46.8)
    c.line_to(3.5,30)
    c.close_path()
    p.finish(ramp(4,6,31,24,"a6a8ff","7479d4"),"373878")
    p.line("d0d2ff",.85,5,2.9,21.6,11)
    p.poly("54569b",33,18,36.1,16.3,36.1,46.6,33,47.3,edge="313361")
    if name == "folder-drag-accept":
        p.poly("f9f8f3",6,5,32,14,31,38,7,30)
    front = ramp(0,5,22,36,"cecfff","b3b6f8","a5a8f1")
    p.poly(front,.9,3.6,4,3.6,33.5,18.8,33.5,47,.9,30.6,edge="414282")
    p.line("eceeff",.95,2,29.8,2,4.8,3.6,4.8,32.3,19.6)
    p.line("888bdd",.9,2.8,30.3,32.4,45.3,32.4,20.6)
    if name in ("user-home","go-home","folder-publicshare"):
        if name == "folder-publicshare":
            p.line(INK,2.2,4,21,4,43)
            p.box("d4d6e1",1,29,11,5,INK)
            p.box(WHITE,2,30,9,1)
            p.c.translate(4,1)
        face(p,9,22)
    elif name in ("folder-documents","folder-recent","folder-templates"):
        p.poly("fffef9",7,21,20,21,25,26,25,41,7,41)
        p.poly("cccde0",20,21,20,26,25,26)
        p.line("dfddea",1,8,40,24,40,24,27)
        if name == "folder-recent":
            p.oval("f1f2fc",17,33,6,6,INK)
            p.line(INK,1.2,17,29,17,33,20,34)
        elif name == "folder-templates":
            for i in (27,30,33,36):
                p.box("8183a6",10,i,10,1)
    elif name == "folder-download":
        p.c.save()
        p.c.translate(3,14)
        p.c.scale(.58,.58)
        drive(p,"drive-harddisk")
        p.c.restore()
        p.line(INK,1.6,16,36,16,44)
        p.line(INK,1.6,11,40,16,45,21,40)
    elif name == "folder-pictures":
        picture(p)
    elif name == "folder-videos":
        p.box("232133",4,28,24,15,INK)
        p.box("fffbf0",5,29,22,3)
        for x in range(6,27,4):
            p.poly("27263d",x,32,x+1.5,29,x+3.5,29,x+2,32,edge=None)
        p.poly(WHITE,14,34,14,41,20,37.5,edge=None)
        p.box("e42e2e",24,39,2,2)
    elif name == "folder-music":
        p.poly(ramp(0,24,0,17,"7775ce","fafcff","6663b4"),6,31,10,31,18,22,18,44,10,35,6,35,edge="24245b")
        for r in (5,9):
            c.arc(18,33,r,-1.07,1.07)
            p.finish(None,"424279",1.25)
    elif name == "folder-saved-search":
        p.poly(ramp(8,0,11,0,"ab139e","fb6ffe","ae1695"),8,6.5,18,11.5,18,44,13,39,8,43)
    elif name == "folder-remote":
        p.line(INK,2.2,5,25,5,43)
        p.line(INK,1.6,1,40,22,40)
        p.box("d4d6e1",2,31,10,5,INK)
        p.box(WHITE,3,32,8,1)


def drive(p, name):
    p.shadow(28,40,20,6)
    p.poly("44414b",2,32,42,32,46,37,46,43,6,43,2,41)
    p.poly("dedee0",2,31,10,22,34,22,42,31,42,41,2,41)
    p.line(WHITE,1.5,3,40,3,31,10.6,23,33.4,23)
    p.box(ramp(3,0,38,0,"f6f6f6","d3d3d3","afafb1"),3,31,38,9)
    p.box(WHITE,3,30,38,1.2)
    p.box("797979",3,31.3,38,.7)
    p.box("96969a",3,39,38,1)
    p.box("393949",6,35,4,2.5)
    p.box("24ba35",6.5,35.5,3,1.5)
    if name == "drive-removable-media":
        p.box("494950",13,34,25,3,WHITE)
        p.box("15151a",14,34,23,1.5)
    else:
        for x in range(28,39,2):
            p.line("84848a",.65,x,34.5,x,37.5)


def trash(p, full):
    p.shadow(25,39,21,8)
    metal = ramp(4,0,30,0,"91919b","fafafa","cbcbd0","ffffff","909095","5c5c69")
    p.poly(metal,4,14,34,14,32,42,23,46,15,46,6,43)
    for x in (8,14,21,28):
        bottom = 42-abs(18-x)*.25
        p.line(WHITE,2,x+1.4,21,x+1.4,bottom)
        p.line("73737e",2.3,x,21,x,bottom)
    if full:
        p.oval("68686d",19,15,15,5,INK)
        p.poly(WHITE,4,14,3,9,8,3,15,6,18,13,25,3,34,9,34,14,19,18)
        p.line("acadb1",1,9,13,17,8,24,12,29,8)
        p.c.translate(37,31)
        p.c.rotate(1.25)
        p.c.scale(.83,1)
        p.c.translate(-19,-11)
    p.poly(metal,3,9,35,9,35,16,25,19,13,19,3,16)
    p.oval(metal,19,9,16,6,INK)
    p.line("4e4d56",2,14,8,14,4,17,2,21,2,24,4,24,8)
    p.line(WHITE,.8,15,5,18,3,21,3)


def arrow(p, direction):
    # Reflect geometry around the center of the toolbar button.
    c = p.c
    if direction == "go-next":
        c.translate(48,0)
        c.scale(-1,1)
    elif direction in ("go-up","go-down"):
        c.translate(24,24)
        c.rotate(math.pi/2 if direction == 'go-up' else -math.pi/2)
        c.translate(-24,-24)
    green = direction == "go-down"
    light, mid, dark = ("ebffc0","bada65","65893c") if green else ("d3d5ff","999aff","393879")
    p.poly(ramp(0,8,0,32,light,mid,mid),4,24,22,6,22,15,44,15,44,33,22,33,22,42,edge=dark,width=2)
    p.line(light,1.7,7,24,20,11,20,17,41,17)
    p.line(dark,1.35,41,31,20,31,20,37)


def render(p, stem):
    if stem in FOLDERS:
        folder(p, stem)
    elif stem in ("drive-harddisk", "drive-removable-media"):
        drive(p, stem)
    elif stem in ("user-trash","user-trash-full"):
        trash(p, stem.endswith("-full"))
    elif stem in ("go-up", "go-down", "go-previous", "go-next"):
        arrow(p, stem)
    elif not miscellaneous(p, stem):
        return False
    return True


def mailbox(p, name):
    if name == "mail-sent":
        p.poly("b8d0eb",3,14,10,7,23,7,27,11,44,11,44,41,3,41)
        p.box("719ebe",4,17,39,23)
        p.box(WHITE,4,14,39,2)
        p.box("f6f6f2",15,24,31,20,INK)
        p.line("868393",1.2,16,43,30,29,45,43)
        p.poly("fbfaf6",15,24,46,24,30,36,edge="605c69")
        return
    p.shadow(26,38,22,9)
    p.poly("c9864c",2,25,22,14,45,20,45,29,26,46,2,34,edge="382219")
    p.poly("743c1e",3,25,22,15,43,21,26,36,edge="ffce91",width=2)
    if name == "mail-outbox":
        p.poly("fafaf5",7,26,22,17,41,22,26,36,edge="b3ada4")
        p.line("918b85",1.3,12,26,24,22,26,33)
    p.poly("9d5e39",26,36,45,20,45,29,26,46,edge="59321b")
    p.poly("f0c995",9,31,19,36,19,39,9,34,edge="724125")
    if name != "mail-mailbox":
        outgoing = name == "mail-outbox"
        p.box("373668",1,1,28 if outgoing else 18,11)
        if outgoing:
            p.oval(None,6,6.5,3,3.7,WHITE)
            p.line(WHITE,1.6,12,3,12,9,17,9,17,3)
            p.line(WHITE,1.6,20,3,26,3)
            p.line(WHITE,1.6,23,3,23,10)
        else:
            p.line(WHITE,1.6,5,3,5,10)
            p.line(WHITE,1.6,10,10,10,3,15,10,15,3)


def category(p, stem):
    if stem == "applications-games":
        p.box("d2d2db",2,23,44,21,INK)
        p.line(WHITE,1.5,4,42,4,25,44,25)
        p.oval("83848a",30,34,9,5,INK)
        p.box("aaa9b1",27,12,6,22,INK)
        p.oval(ramp(27,2,7,12,"f84e36","9b080e"),30,10,8,8,INK)
        p.oval(WHITE,27,7,2,2)
        p.oval("c9222e",12,31,4,3,INK)
    elif stem == "applications-development":
        p.poly("d1d1d1",2,46,11,26,20,20,28,29,22,37,edge="616171")
        p.line("888893",2,19,29,29,19)
        p.poly("94b955",24,17,39,2,46,9,31,24)
    elif stem == "applications-fonts":
        p.line(INK,4,3,40,15,6,28,40)
        p.line(INK,3,9,28,22,28)
        p.oval(None,33,32,7,8,"ad2f32")
        p.line("ad2f32",3.6,27,21,36,21,40,25,40,40,44,39)
    else:
        folder(p,"folder-music" if stem == "applications-multimedia" else "folder")
        if stem == "applications-internet":
            p.oval(ramp(9,24,15,18,"6acbf4","315bab","252870"),16,33,12,12,INK)
            p.poly("96cc42",5,32,9,25,16,23,21,25,15,30,16,34,11,35,edge=None)
            p.poly("76b73a",14,35,20,36,22,39,16,44,edge=None)
            p.line(WHITE,.8,8,28,12,25,15,25)
        elif stem == "applications-science":
            p.poly("edf8ff",12,24,20,24,20,31,29,42,27,44,5,44,4,42,12,31)
            p.poly("679c89",8,38,23,37,27,42,6,42,edge=None)
            p.line(INK,1.4,10,24,22,24)
            p.oval("477866",15,34,1.6,1.6)
        elif stem == "applications-office":
            p.poly("cbefff",3,33,13,24,29,37,20,43)
            p.line("768da6",1,10,32,20,40)
            p.line("414464",3,10,42,28,26)
            p.line("f8db86",1.4,11,41,27,27)
        elif stem == "applications-other":
            p.poly(WHITE,2,34,14,23,28,34,16,44)
            p.poly("edcb8d",7,34,14,28,24,35,16,41)


def miscellaneous(p, stem):
    if stem == "folder-tag":
        p.oval(None,38,9,8,6,"83624d")
        p.poly(ramp(16,10,9,30,"fffcf2","e1cdac"),3,29,24,7,40,7,40,24,19,45,edge="826856",width=2)
        p.oval("74574a",31,16,3,3,INK)
        p.line("ae9886",2.2,32,16,44,4)
    elif stem == "user-desktop":
        p.box(ramp(0,6,0,36,"363669","9798fa"),2,6,44,35,INK)
        p.box("e7e6e4",2,6,44,5,INK)
        p.box("b62f35",5,7,3,3)
    elif stem in ("mail-sent","mail-outbox","mail-inbox","mail-mailbox"):
        mailbox(p, stem)
    elif stem.startswith("applications-") and stem not in ("applications-graphics","applications-utilities"):
        category(p, stem)
    else:
        return False
    return True
