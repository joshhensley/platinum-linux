"""Vector versions of the NineIcons application masters, including the period browser marks."""
import math

if __package__:
    from .icon_art import INK, WHITE, face, folder, ramp
    from .device_art import disc, rounded
else:
    from icon_art import INK, WHITE, face, folder, ramp
    from device_art import disc, rounded


DARK = "17161c"
STEEL = "757581"


def calculator(p):
    rounded(p, "a7a7ac", 9, 1.5, 30, 45, 1.2, DARK)
    p.line(WHITE, .8, 10, 45, 10, 2.6, 37, 2.6)
    p.box("5c5c64", 13, 7, 22, 6)
    p.box("cdcdfa", 14, 8, 21, 5, WHITE)
    p.line("5c5c64", 1, 34, 7, 13, 7, 13, 12)
    for row in range(5):
        for col in range(4):
            if (row, col) in ((4, 1), (4, 3)):
                continue
            x, y = 13+6*col, 15+6*row
            w = 10.5 if (row, col) == (4, 0) else 4.5
            h = 10.5 if (row, col) == (3, 3) else 4.5
            p.box(ramp(x, y, 3, 4, WHITE, "c0c0c5"), x, y, w, h)
            p.line(WHITE, .8, x, y+h-.5, x, y, x+w, y)
            p.line("626266", .85, x+w, y, x+w, y+h, x, y+h)


def clock(p, sleep):
    p.shadow(27, 39, 18, 6)
    if sleep:
        cx, cy, rx, ry = 24, 24, 17, 17
        p.oval(ramp(9, 6, 12, 33, "59595c", "bbbbbe", "59595c"), cx, cy, 20, 20, "414145")
    else:
        cx, cy, rx, ry = 17, 26, 7.5, 11
        for x in (14, 31):
            p.line(DARK, 1.5, x, 32, x-1, 42)
        red = ramp(0, 10, 0, 26, "ec1616", "a70000", "680000")
        for x in (16, 33):
            p.oval(red, x, 11, 5, 5.8, "600000")
        p.oval(red, 26, 25, 14, 13.5, "4b0000")
        p.oval("cf1010", cx, cy, 10, 14, "600000")
        p.line(WHITE, .8, 25, 15, 31, 15.5)
    p.oval(ramp(cx-rx, cy-ry, 7, 20, "eeeeef", WHITE), cx, cy, rx, ry, "88888e" if sleep else "9c0000")
    for i in range(12):
        x, y = math.sin(i*math.pi/6), math.cos(i*math.pi/6)
        inset = 3 if i % 3 == 0 else 1.6
        p.line(STEEL, .8, cx+x*(rx-1), cy+y*(ry-1), cx+x*(rx-inset), cy+y*(ry-inset))
    if sleep:
        p.line("4d4d53", 1.25, 17, 18, 24, 24, 34, 24)
        p.line("b24e58", .8, 24, 24, 27, 32)
        for x, y, w in ((27, 18, 10), (28, 3, 14)):
            for tone, width in (("326198", 3.4), ("6ca7da", 1.9)):
                p.line(tone, width, x, y, x+w, y, x, y+w*.72, x+w, y+w*.72)
    else:
        p.line(DARK, 1.4, 13, 29, cx, cy, cx, 18)


def pencil(p, yellow):
    # Point at the origin, eraser at the upper right.
    p.poly("f3da8a", 0, 0, 2, -7, 7, -2, edge="695733")
    p.poly(DARK, 0, 0, 1, -3, 3, -1, edge=None)
    barrel = ("ebb333", "fff688") if yellow else ("38373c", "787881")
    p.poly(barrel[0], 2, -7, 17, -22, 22, -17, 7, -2)
    p.line(barrel[1], 1.35, 4.5, -7, 17.5, -20)
    p.poly("e78aaf", 17, -22, 20, -25, 25, -20, 22, -17)
    p.line("cccbd0", 1.8, 16, -20.5, 20.5, -16)


def writing_hand(p):
    # The palm sits behind the pencil, the thumb in front.
    p.poly(ramp(0, 14, 7, 13, "f5c191", "994937"), 1, 19, 9, 12, 18, 9,
           28, 16, 30, 23, 26, 27, 22, 25, 12, 28, 1, 28, edge="653422")
    p.line("9b5033", 1, 23, 20, 27, 24, 27, 26)
    p.c.save()
    p.c.translate(30, 29)
    p.c.scale(-1.06, 1.06)
    pencil(p, True)
    p.c.restore()
    p.c.move_to(2, 23)
    p.c.curve_to(11, 22, 14, 18, 21, 20)
    p.c.curve_to(25, 22, 22, 24, 18, 24)
    p.c.line_to(10, 27)
    p.finish(ramp(0, 20, 1, 7, "f5c293", "ad6345"), "7a3d26", .85)
    p.line("ffdbb6", .9, 17, 21.5, 20, 21.5)


def editor(p, default):
    if default:
        p.c.translate(48, 0)
        p.c.scale(-1, 1)
    p.poly("65656c", 5, 29, 28, 16, 46, 37, 27, 47, 19, 47, edge=None)
    p.poly(ramp(22, 8, 3, 36, WHITE, "eeeeed", "d7d7d9"), 3, 28, 20, 3,
           31, 3, 47, 21, 19, 46, edge="6b6b72")
    p.poly("e0e0e7", 20, 3, 31, 3, 26, 9, edge=STEEL)
    p.line("c7c7c9", 1, 15, 32, 30, 30, 35, 28)
    p.c.translate(0, 1)
    writing_hand(p)


def mail(p, writing):
    y = 12 if writing else 9
    p.shadow(27, 35, 20, 6)
    p.box(ramp(6, y, 17, 23, "fffef8", "fff9cb"), 2, y, 37, 24, DARK)
    p.line("dda274", 1, 3.5, y+22.5, 37.5, y+22.5, 37.5, y+2)
    for x, dy, length in ((6, 5, 4), (6, 8, 7), (15, 13, 13), (15, 16, 11), (15, 19, 8)):
        p.box("696971", x, y+dy, length, 1.25)
    if writing:
        p.c.translate(47.8, 1)
        p.c.scale(-.9, .9)
        writing_hand(p)
    else:
        p.box("423b9e", 32, 13, 4, 4)
        p.line("b0baff", .9, 33, 14, 35, 16)
        p.poly("dba56a", 27, 27, 35, 20, 46, 24, 46, 33, 38, 41, 27, 37, edge="673b1e")
        p.poly("9e5e2b", 38, 31, 46, 24, 46, 33, 38, 41, edge="663618")
        p.line("6e3f23", 1, 27, 27, 38, 31)
        p.line("fbe4a7", 2.5, 41, 23, 33, 29, 33, 38)
        p.line("673b1e", 1.3, 30, 32, 35, 34)


def menulibre(p):
    p.poly(WHITE, 7, 28, 7, 41, 16, 32, edge="adadb4")
    p.box(ramp(10, 7, 3, 27, WHITE, "eeeeee"), 5, 8, 31, 27, "b6b6bb")
    for i in range(3):
        tone = "459ce2" if i == 2 else "9a9a9f"
        y = 12+i*8
        p.box("e2e2e4", 9, y, 3.5, 3.5, tone)
        p.box(tone, 15.5, y+.8, 16, 1.5)
    p.c.translate(18, 31)
    pencil(p, False)


def calendar(p):
    p.shadow(24, 44, 21, 4)
    rounded(p, "f3f2ef", 5, 6, 38, 38, 1.7, "a4a4ac")
    rounded(p, ramp(0, 5, 0, 10, "d5fa80", "8cca3a"), 5, 5, 38, 10, 1.5, "83b537")
    p.line("f4ffcf", 1, 7, 6.5, 41, 6.5)
    for x in (9, 39):
        p.oval("7dad39", x, 10, .95, .95)
    p.box("cbcac4", 9, 18, 30, 22)
    for row in range(4):
        for col in range(6):
            p.box(WHITE, 10+col*4.9, 19+5.3*row, 3.7, 4)


def address_book(p):
    p.shadow(24, 44, 20, 4)
    p.box(ramp(10, 6, 21, 37, "dfd1bb", "ad9272"), 10, 3, 30, 41, "927b63")
    p.box("f2f0ed", 10, 4, 29, 3)
    p.line("96795d", 1.3, 10, 7, 40, 7)
    p.box(ramp(6, 0, 6, 0, "322f2d", "67605b", "38342e"), 6, 3, 5, 41, DARK)
    p.line("eadac0", 1, 7, 5, 10, 5)
    p.line("8a7257", .9, 14, 9, 14, 43)
    p.oval(ramp(18, 14, 6, 13, "76716c", "3f3935"), 25, 21, 5.4, 7.3, "554a43")
    p.poly("44403b", 23, 26, 27, 26, 28, 30, 34, 33, 34, 36, 16, 36,
           16, 33, 22, 30, edge="554a43")
    p.line("ebd5af", .8, 16, 37, 34, 37)


def browser(p, orbit):
    c = p.c
    if orbit:
        # The legacy 'firefox' artwork is a silver tower with a tilted orbit.
        p.poly(ramp(0, 1, 33, 12, "091da2", "3742ec", "04728f"), 1, 1, 47, 1, 1, 46, edge=INK)
        c.save()
        c.translate(24, 20)
        c.rotate(.42)
        p.oval(None, 0, 0, 23, 11, "ff9226")
        c.restore()
        metal = ramp(19, 0, 13, 0, "94949a", WHITE, "98989e", "343442")
        p.box(metal, 19, 15, 13, 31, INK)
        p.box(metal, 20, 5, 11, 10, INK)
        p.poly("787885", 17, 6, 22, 1, 29, 1, 34, 6)
        p.box("ebd953", 21, 10, 9, 4, INK)
        p.box("e53826", 30, 10, 2, 5)
        c.move_to(4, 12)
        c.curve_to(-5, 22, 22, 43, 41, 37)
        c.curve_to(50, 34, 44, 23, 36, 18)
        p.finish(None, ramp(7, 7, 18, 33, "fcff4b", "ffb422", "ff4222"), 3)
    else:
        # Blue 'e' and elliptical orbit from the Chromium slot.
        c.save()
        c.translate(23, 23)
        c.rotate(-.79)
        p.oval(None, 0, 0, 29, 8, "649bc9")
        c.restore()
        c.move_to(43, 26)
        c.curve_to(45, 2, 16, 0, 6, 18)
        c.line_to(15, 13)
        c.curve_to(11, 18, 6, 25, 4, 31)
        c.line_to(10, 26)
        c.curve_to(14, 47, 41, 42, 43, 29)
        c.line_to(32, 29)
        c.curve_to(29, 34, 20, 33, 19, 26)
        c.close_path()
        c.move_to(19, 20)
        c.curve_to(21, 12, 31, 13, 32, 20)
        c.close_path()
        p.finish(ramp(8, 7, 26, 28, "66bef3", "176ab1", "398dda", "216fc2"))
        c.move_to(2, 42)
        c.curve_to(1, 30, 23, 8, 37, 2)
        p.finish(None, "3088cf", 1.7)


def player(p, movie):
    p.shadow(24, 42, 22, 5)
    if movie:
        p.box(ramp(0, 13, 0, 30, "29282c", "56545a"), 5, 14, 38, 30, DARK)
        for i in (0, 1):
            p.c.save()
            p.c.translate(3, 14)
            if i:
                p.c.rotate(-.24)
                p.c.translate(0, -3)
            p.box(DARK, 0, 0, 42, 6)
            for x in (3, 11, 19, 27, 35):
                p.poly("d3d3d7", x+2, 0, x+6, 0, x+4, 6, x, 6, edge=None)
            p.c.restore()
        for y, w in ((25, 26), (31, 29), (37, 17)):
            p.line("97959a", 1.4, 9, y, 9+w, y)
    else:
        rounded(p, "dedee1", 3, 5, 42, 38, 2, "77777e")
        p.box(ramp(2, 4, 8, 27, "434345", "0e0e10"), 3, 4, 42, 29, DARK)
        p.oval(None, 24, 18.5, 9, 9, "dadade")
        p.poly(WHITE, 21, 14, 21, 23, 28, 18.5, edge=None)
        p.box("88888a", 6, 36, 36, 4)
        p.box("d71115", 6, 36, 14, 4)
        p.line("e7b2af", .7, 7, 37, 19, 37)


def banshee(p):
    p.oval(ramp(14, 16, 19, 25, WHITE, "bbbbbe"), 29, 30, 15, 15, "bebec3")
    p.oval("eeeeee", 29, 30, 11, 11, "ffffff")
    p.c.move_to(15, 24)
    p.c.curve_to(33, 12, 45, 33, 30, 37)
    p.c.line_to(15, 37)
    p.c.line_to(15, 8)
    p.c.line_to(3, 15)
    p.c.line_to(3, 10)
    p.c.line_to(17, 2)
    p.c.line_to(21, 2)
    p.c.line_to(21, 32)
    p.c.line_to(27, 32)
    p.c.curve_to(36, 26, 27, 21, 17, 28)
    p.finish(ramp(8, 8, 21, 27, "5c98cb", "28507b"))


def preview(p):
    p.shadow(25, 41, 22, 6)
    for x, y in ((14, 4), (3, 9)):
        p.box(WHITE, x, y, 30, 28, STEEL)
        p.box(ramp(x, y, 25, 18, "8e9a71", "3f3533"), x+3, y+3, 24, 18)
        p.poly("464538", x+3, y+21, x+13, y+10, x+27, y+21, edge=None)
    p.oval(None, 32, 28, 7, 6, STEEL)
    p.poly(ramp(13, 0, 18, 0, "a3a3a7", WHITE, "bcbcc1"), 11, 21, 34, 21,
           31, 39, 27, 42, 19, 42, 14, 39, edge="818188")
    p.oval("534334", 22.5, 21, 11.5, 4, WHITE)
    p.oval("bc9951", 22, 22, 8, 2)


def archive(p):
    # The original archive press, with paper entry and output folder.
    p.poly(WHITE, 12, 8, 20, 1, 27, 9, 19, 16)
    p.poly("a3a2e8", 12, 8, 16, 8, 16, 12)
    p.box(ramp(11, 0, 18, 0, "9c9ce0", WHITE, "5f5fbc"), 11, 15, 18, 13, INK)
    for y in (14, 27):
        p.box("bdbdc2", 9, y, 22, 2.5, INK)
    p.line(INK, 1.6, 10, 18, 30, 18, 30, 22, 34, 22, 36, 16, 40, 16)
    p.oval("8888e1", 41, 16, 2, 1.3, INK)
    p.line(INK, 1.6, 20, 30, 20, 41, 12, 41, 28, 41)
    p.box(WHITE, 1.5, 34, 9, 12, INK)
    for y in (38, 41, 44):
        p.line(STEEL, .8, 3, y, 9, y)
    p.poly("aaa9ec", 30, 35, 37, 35, 39, 37, 44, 37, 44, 46, 30, 46)
    p.line(WHITE, 1, 31, 39, 42, 39)


def dictionary(p):
    p.box("ebebee", 4, 2, 40, 44, DARK)
    for x in (2, 42):
        p.box(WHITE, x, 16, 4, 14, DARK)
    p.box(DARK, 9, 4, 30, 40)
    p.poly("f8cf95", 12, 6, 24, 6, 33, 14, 30, 20, 14, 16)
    p.poly("f8cf95", 37, 40, 25, 40, 15, 32, 18, 26, 36, 30)
    p.poly(ramp(14, 12, 11, 22, "b7e8ff", "3185ec"), 10, 19, 20, 13, 24, 18,
           33, 16, 38, 23, 26, 34, 20, 31, 10, 28)
    p.line("e6f4fe", 1.3, 24, 19, 19, 29)
    p.poly("f8cf95", 13, 12, 21, 18, 20, 22, 14, 18, edge="9c643e")
    p.poly("f8cf95", 35, 35, 28, 30, 29, 26, 35, 30, edge="9c643e")


def office(p, kind):
    p.shadow(23, 42, 22, 5)
    if kind == 'writer':
        for x, y, scale in ((3, 3, 1), (24, 24, .51)):
            p.c.save()
            p.c.translate(x, y)
            p.c.scale(scale, scale)
            p.poly(ramp(2, 4, 30, 20, "15bcff", "027ed7", "3243a0"),
                   0, 0, 9, 0, 8, 24, 17, 0, 25, 0, 24, 24, 33, 0, 42, 0,
                   26, 36, 18, 36, 18, 15, 8, 36, 0, 36, edge="061947")
            p.line("a9eaff", 1.5, 2, 29, 2, 2, 7, 2)
            p.line("82deff", 1.5, 27, 22, 34, 2, 39, 2)
            p.c.restore()
        return
    if kind == 'calc':
        p.poly(ramp(2, 5, 39, 35, "cefe77", "1a960e", "29db00"),
               5, 6, 17, 6, 46, 39, 34, 39, edge="084815")
        chrome = ramp(5, 6, 29, 28, "8b8b8b", WHITE, "535353", WHITE, "3d3d3d")
        p.poly(chrome, 2, 39, 30, 6, 42, 6, 14, 39)
        p.poly(chrome, 19, 39, 35, 20, 44, 20, 28, 39)
        return
    if kind == 'impress':
        p.poly(ramp(3, 4, 18, 34, "ffebb0", "ff7d27", "ef581d"),
               2, 39, 14, 4, 33, 4, 41, 11, 39, 20, 29, 26,
               18, 26, 13, 39, edge="893012")
        p.poly("ffe9d2", 21, 12, 30, 12, 31, 17, 26, 19, 19, 19, edge="8c3911")
        for x, y in ((33, 21), (25, 31)):
            p.box(WHITE, x, y, 12, 11, "666669")
            p.box("ff6a23", x+3, y+3, 6, 5)
        return
    edge, light = {"base": ("782374", "f6b9f1"), "draw": ("c58923", "ffe795")}.get(
        kind, ("404049", "b7b7bb"))
    rounded(p, ramp(5, 5, 16, 31, light, edge), 5, 4, 38, 38, 1.8, edge)
    p.poly(ramp(9, 9, 3, 28, WHITE, "eeeef1"), 8, 8, 29, 8, 39, 18, 39, 38, 8, 38, edge=edge)
    p.line(light, .85, 7, 39, 7, 6, 39, 6)
    if kind == "base":
        fill = ramp(14, 0, 18, 0, "9b4da1", "f0b8f1", "b76abd")
        p.box(fill, 14, 17, 18, 14, edge)
        for y in (31, 26, 21, 16):
            p.oval(fill, 23, y, 9, 3.8, edge)
    elif kind == "draw":
        p.poly(light, 14, 33, 20, 16, 33, 33, edge=edge)
        for x, y in ((14, 33), (20, 16), (33, 33)):
            p.box(WHITE, x-1, y-1, 2, 2, edge)
    elif kind == "math":
        p.line(DARK, 1.6, 11, 25, 14, 25, 17, 33, 20, 18, 34, 18)
        p.line(DARK, 2, 24, 23, 32, 32)
        p.line(DARK, 2, 32, 23, 24, 32)


def users(p):
    folder(p, "folder")
    p.c.translate(22, 26)
    face(p, 0, 0)
    p.c.scale(1.2, 1.2)
    face(p, -12, -3)


def software(p):
    p.box(ramp(5, 3, 10, 34, "d5bc96", "9f7c4f"), 2, 4, 43, 36)
    p.box("f0d6ae", 3, 11, 41, 3)
    p.box("dcc69f", 21, 4, 5, 16)
    p.oval(ramp(19, 23, 27, 18, "62d4d0", "4183ae", "27458a"), 32, 32, 14, 14, "345973")
    p.poly("85c66b", 19, 28, 25, 20, 31, 22, 27, 28, 24, 29,
           31, 34, 26, 41, 24, 34, edge=None)
    p.poly("71ba59", 34, 25, 40, 23, 45, 31, 40, 32, 37, 39, 34, 33, edge=None)


def installer(p):
    p.c.save()
    p.c.scale(.85, .85)
    disc(p, False)
    p.c.restore()
    p.oval(ramp(29, 22, 5, 23, "6bd1fa", "207ed3", "2f479e"), 34, 34, 12, 12, "3180ca")
    p.poly(WHITE, 31, 30, 37, 30, 37, 34, 41, 34, 34, 40, 27, 34, 31, 34, edge=None)


def design(p, bitmap):
    p.shadow(24, 40, 19, 5)
    c = p.c
    if bitmap:
        c.move_to(8, 24)
        c.curve_to(24, 24, 35, 14, 39, 4)
        c.curve_to(44, 30, 33, 40, 16, 34)
        c.curve_to(4, 31, 10, 22, 9, 11)
        c.close_path()
        p.finish(ramp(10, 20, 30, 14, "8e866e", "494539", "332f26"), "302f27")
        p.oval(ramp(3, 18, 5, 6, "9b9b9a", "212120"), 7, 23, 5, 5, DARK)
        for x, r in ((14, 3.5), (23, 5)):
            p.oval(WHITE, x, 18, r, r, STEEL)
            p.oval(DARK, x-1, 19, r*.55, r*.55)
        c.move_to(15, 30)
        c.curve_to(23, 34, 29, 27, 31, 26)
        p.finish(None, DARK, 1.1)
        p.line("a77336", 2, 27, 29, 41, 36)
        p.line("a5a5a5", 2.2, 36, 33.5, 41, 36)
        p.poly("303035", 40, 35, 44, 37, 46, 41, 40, 38)
    else:
        p.poly(ramp(24, 8, 6, 26, "45474a", "101012"), 3, 24, 21, 4,
               26, 4, 44, 24, 27, 42, 21, 42, edge=DARK)
        p.poly(WHITE, 11, 16, 21, 4, 26, 4, 36, 16, 25, 11, 23, 16, 20, 11, edge=None)
        p.poly("131316", 5, 30, 16, 26, 37, 32, 27, 45, 15, 37, edge=None)
        p.line("f3f3f3", 1, 10, 29, 14, 28, 15, 30, 18, 30)
        p.line("754927", 3.5, 44, 8, 28, 33)
        p.line("ce9354", 1.3, 43, 8, 31, 26)
        p.line(WHITE, 3.5, 31, 28, 26, 36)
        p.poly("58585a", 26, 34, 28, 36, 22, 40, edge=None)


def pidgin(p):
    p.c.translate(24, 24)
    for i in range(8):
        p.c.rotate(math.pi/4)
        p.oval(ramp(-6, -20, 14, 19, "85ff10", "45c500", "189a08"), 0, -13, 5, 10, DARK)
    p.oval("ffff12", 0, 0, 5, 5, DARK)
    p.oval("eb1513", -11, 7, 5, 3.5, DARK)
    p.oval(DARK, -6, 7, 2.5, 3)


APPLICATIONS = {
    "accessories-calculator": calculator,
    "accessories-dictionary": dictionary,
    "accessories-text-editor": lambda p: editor(p, False),
    "application-default-icon": lambda p: editor(p, True),
    "archive-manager": archive,
    "chromium-browser": lambda p: browser(p, False),
    "clock": lambda p: clock(p, False),
    "firefox": lambda p: browser(p, True),
    "gimp": lambda p: design(p, True),
    "gnome-session-hibernate": lambda p: clock(p, True),
    "inkscape": lambda p: design(p, False),
    "internet-mail": lambda p: mail(p, False),
    "media-player-banshee": banshee,
    "menulibre": menulibre,
    "office-address-book": address_book,
    "office-calendar": calendar,
    "parole": lambda p: player(p, False),
    "pidgin": pidgin,
    "ristretto": preview,
    "software-properties": software,
    "system-users": users,
    "thunderbird": lambda p: mail(p, True),
    "totem": lambda p: player(p, True),
    "ubiquity": installer,
}


def render(p, stem):
    if stem in APPLICATIONS:
        APPLICATIONS[stem](p)
    elif stem in ("libreoffice-base", "libreoffice-calc", "libreoffice-draw",
                  "libreoffice-impress", "libreoffice-main", "libreoffice-math", "libreoffice-writer"):
        office(p, stem.split("-")[1])
    else:
        return False
    return True
