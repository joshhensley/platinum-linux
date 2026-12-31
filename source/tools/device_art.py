"""Platinum peripheral and media artwork on the 48-unit NineIcons grid."""
import math

import cairo

if __package__:
    from .icon_art import INK, WHITE, ramp, rgb
else:
    from icon_art import INK, WHITE, ramp, rgb


METAL = "777781"
BLACK = "19191d"


def rounded(p, color, x, y, w, h, r, edge=None):
    c = p.c
    c.new_sub_path()
    for i, (cx, cy) in enumerate(((x+w-r, y+r), (x+w-r, y+h-r), (x+r, y+h-r), (x+r, y+r))):
        c.arc(cx, cy, r, (i-1)*math.pi/2, i*math.pi/2)
    c.close_path()
    p.finish(color, edge)


def keyboard(p):
    p.shadow(25, 40, 24, 4)
    rounded(p, "89898e", 2, 13, 44, 28, 2, METAL)
    rounded(p, ramp(2, 12, 8, 26, WHITE, "c2c2c5"), 2, 12, 44, 27, 2, METAL)
    p.line(WHITE, .9, 4, 14, 44, 14)
    p.box("a4a4a7", 3.5, 17, 41, 21)
    for row in range(5):
        y = 17.4 + 4.1*row
        for col in range(9):
            if row == 4 and 3 <= col <= 6:
                continue
            x = 4 + col*4.5
            w = 21.7 if row == 4 and col == 2 else 3.7
            rounded(p, ramp(0, y, 0, 3.3, WHITE, "e2e2e6"), x, y, w, 3.3, .45)
            p.line(WHITE, .55, x+.5, y+.4, x+w-.5, y+.4)
    p.box("809479", 40, 15, 2.5, 1)


def mouse(p):
    p.shadow(25, 43, 14, 4)
    rounded(p, ramp(11, 1, 17, 43, WHITE, "e9e9ed", "d0d0d4"), 11.5, 2, 24, 43, 11, "a4a4aa")
    c = p.c
    c.move_to(13.2, 23)
    c.curve_to(13.2, 11, 13.2, 2.5, 24, 3.3)
    c.curve_to(29, 3.3, 31.3, 5, 33, 9.3)
    p.finish(None, WHITE, 1.3)
    c.move_to(14, 36)
    c.curve_to(18, 48, 34, 45, 34, 31)
    p.finish(None, "c0c0c5", 1.2)
    p.oval("eeeeee", 23.5, 37, 3, 3)
    p.oval(ramp(0, 33, 0, 6, "c1c1c7", "dedee3"), 23.5, 36.5, 3, 3)


def camera(p):
    p.shadow(24, 39, 24, 5)
    rounded(p, "6e7376", 2, 11, 44, 30, 3, "47494e")
    rounded(p, ramp(0, 13, 0, 26, WHITE, "d2d2d3", "a7a7aa"), 2, 13.5, 44, 26, 2.5, METAL)
    p.line(WHITE, .9, 3.5, 31, 3.5, 16, 5.5, 15, 42, 15)
    rounded(p, "bcbcbe", 11, 11.2, 6, 2.6, .7, METAL)
    rounded(p, "eeeeed", 5, 17.5, 8, 3, .8, "a4a4a7")
    p.box("303138", 26, 14.5, 4, 2.8, WHITE)
    p.line("99999d", 1.5, 11, 26, 11, 33)
    p.line("dedee0", 1, 10, 26, 10, 32)
    for r, a, b in ((11.5, "98989e", WHITE), (10.2, WHITE, "88888d"),
                    (8, "505059", "dfdfe3"), (6.7, "d5d6d8", "595964")):
        p.oval(ramp(29-r, 28-r, r, 2*r, a, b, a), 29, 28, r, r)
    p.oval(ramp(26, 23, 6, 9, "273770", "1c172c", "212346"), 29, 28, 5.5, 5.5, INK)
    p.oval("754b9d", 28, 27, 2, 2)
    p.oval("d8eaff", 26.6, 25.4, 1, 1)


def display(p):
    p.shadow(24, 44, 16, 3)
    p.poly(ramp(15, 0, 18, 0, "b5b5bd", WHITE, "9c9ca0"),
           18, 34, 30, 34, 30, 40, 34, 43, 34, 44, 14, 44, 14, 43, 18, 40, edge=METAL)
    p.line(WHITE, 1.1, 16, 42.7, 32, 42.7)
    rounded(p, BLACK, 1.5, 4, 45, 34, 1.6, "050505")
    p.box(ramp(17, 6, 11, 30, "77777b", "434346", "1c1c20"), 3, 5.5, 42, 30.5)
    p.c.move_to(3, 26)
    p.c.curve_to(20, 24, 36, 18, 45, 11)
    p.c.line_to(45, 5.5)
    p.c.line_to(3, 5.5)
    p.finish(ramp(8, 5, 10, 20, "969699", "606063"))
    p.box("b3b3bc", 23, 36.6, 2, .6)


def handheld(p, phone):
    p.shadow(25, 45, 15, 3)
    case = ramp(10, 2, 17, 42, WHITE, "c3c3c3", WHITE, "a2a2a9")
    if phone:
        rounded(p, case, 11, 1.5, 26, 45, 4, METAL)
        rounded(p, "222225", 12.3, 2.8, 23.4, 42.4, 3.2, BLACK)
        p.line(METAL, 1, 21.5, 5.7, 26.5, 5.7)
        p.box(ramp(14, 8, 17, 31, "555558", "222225"), 14, 8, 20, 31, BLACK)
        p.poly(ramp(14, 8, 9, 17, "68686f", "444447"), 14.5, 8.5, 32, 8.5,
               15, 36, 14.5, 36, edge=None)
        p.oval("49494e", 24, 42, 1.7, 1.7, BLACK)
    else:
        rounded(p, case, 10.5, 2, 27, 43, 2.4, METAL)
        p.box(ramp(17, 6, 7, 14, "6d6e76", "282932"), 13, 5, 22, 18, INK)
        p.oval(WHITE, 24, 33.5, 8.1, 8.1)
        p.oval("d6d6d9", 24, 33.5, 4.9, 4.9)
        for x, y in ((24, 27), (24, 40), (17.5, 33.5), (30.5, 33.5)):
            p.line("bcbcc1", .65, x-.65, y, x+.65, y)


def scanner(p):
    p.shadow(24, 44, 20, 4)
    rounded(p, "59595c", 4, 3.5, 40, 42, 2, INK)
    rounded(p, ramp(0, 2, 0, 40, WHITE, "a3a3aa"), 4, 2, 40, 41, 2, METAL)
    p.box("ababaf", 6.5, 5, 35, 36, WHITE)
    p.box("28282d", 8, 6, 32, 34)
    p.box(ramp(0, 9, 0, 29, WHITE, "dedede"), 12, 9, 24, 28, "56565a")
    p.box("810e18", 8, 25, 32, 1.2)
    p.box("eb5355", 8, 26, 32, 3)
    p.box("ffedef", 8, 27, 32, 1)


def printer(p):
    p.shadow(24, 43, 23, 4)
    p.box("555559", 8, 10, 32, 12, INK)
    p.box(WHITE, 11, 2, 26, 19, "a7a7aa")
    p.box("dddde0", 12, 17, 24, 3)
    rounded(p, "66666b", 2, 20, 44, 20, 2, INK)
    rounded(p, ramp(0, 20, 0, 17, "efefef", "bbbbbe", "96969c"), 2, 19, 44, 18, 2, METAL)
    p.line(WHITE, 1.2, 4, 32, 4, 22, 5, 20.5, 43, 20.5)
    p.box("46464a", 9, 19, 30, 6)
    p.box("262628", 8, 29, 32, 8, METAL)
    p.box("5bc252", 41, 25, 2, 1.3, "55555a")
    p.poly("47474c", 11, 33, 37, 33, 41, 44, 7, 44)
    p.poly(ramp(0, 34, 0, 9, "b3b3b7", WHITE), 12, 34, 36, 34, 39, 42, 9, 42, edge=None)


def floppy(p):
    p.shadow(26, 43, 22, 4.5)
    p.poly(ramp(2, 2, 39, 42, WHITE, "a9a9ad", "d7d7d9", "a3a3aa"),
           3, 2, 41, 2, 45, 6, 45, 45, 3, 45)
    p.line(WHITE, 1, 4, 44, 4, 3, 40, 3)
    p.box("939398", 10, 2, 26, 19, METAL)
    p.box(ramp(16, 0, 17, 0, "dddde0", WHITE, "c1c1c7"), 16, 2, 18, 17, "94949c")
    p.box("7a7a7f", 25, 4, 6, 12, WHITE)
    p.box("bdbdc0", 26, 5, 4, 10)
    p.box(ramp(9, 23, 26, 18, "ababaf", "e6e6e7"), 10, 23, 27, 21, "939398")
    p.line(WHITE, .9, 11, 43, 36, 43, 36, 24)
    for x in (5, 39):
        p.box("4b4b50", x, 40, 3.5, 3, WHITE)


def disc(p, audio):
    # A pair of mirrored diffraction fans across the silver surface.
    x = 22 if audio else 23.5
    y = 24
    r = 20 if audio else 22
    p.shadow(29, 42, 19, 5)
    fan = cairo.MeshPattern()
    stops = ("c9c7fe", "edc6fa", "aaeaff", "fffada", WHITE, "b6b6be",
             "f6f6f8", WHITE, "fffaca", "b5f5ff", "d8c7ff", "c9c7fe")
    step = math.pi/(len(stops)-1)
    for side in (0, math.pi):
        for i, (a, b) in enumerate(zip(stops, stops[1:])):
            fan.begin_patch()
            fan.move_to(x, y)
            for angle in (side+i*step, side+(i+1)*step):
                fan.line_to(x+1.1*r*math.cos(angle), y+1.1*r*math.sin(angle))
            fan.line_to(x, y)
            for corner, tone in enumerate(("eeeeee", a, b, "eeeeee")):
                fan.set_corner_color_rgb(corner, *rgb(tone))
            fan.end_patch()
    p.oval(fan, x, y, r, r, "5b5b64" if not audio else "a6a6ac")
    p.oval("dcdce2", x, y, 7.5, 7.5, "95959c")
    p.oval("fafafa", x, y, 5.9, 5.9)
    p.oval("b9b9bf", x, y, 3.6, 3.6, "6a6a72")
    if audio:
        p.poly(ramp(26, 15, 5, 28, "5b5b62", "222229"),
               25, 21, 45, 18, 45, 39, 42, 39, 42, 24, 28, 26, 28, 42, 25, 42)
        for cx, cy in ((23, 42), (40, 39)):
            p.oval(ramp(cx, cy-4, 2, 8, "8d8d92", BLACK), cx, cy, 5.1, 3.9, BLACK)
            p.oval("aeaeaf", cx-1, cy-1.6, 1.7, .8)


def battery(p):
    rounded(p, ramp(19, 0, 10, 0, WHITE, METAL), 19, 1, 10, 7, 1.5)
    rounded(p, ramp(10, 0, 28, 0, "9c9ca4", WHITE, "c8c8cc", METAL), 10, 6, 28, 39, 2, METAL)
    p.box(ramp(11, 0, 26, 0, "45b7eb", "5eb4eb", "2871ca"), 11, 18, 26, 25)
    p.line("aaddfb", 1, 12, 19, 36, 19)
    p.line("dae6f4", 1.4, 13, 40, 13, 10)
    p.line("4b7faa", 1, 11, 17, 37, 17)


def card(p, sd):
    if sd:
        p.poly("202024", 9, 3, 36, 3, 39, 6, 39, 44, 9, 44)
        p.box(ramp(13, 10, 19, 30, "ae393b", "dc5859", "ab272b"), 13, 11, 22, 28)
        p.line("eb7577", 1, 14, 15, 34, 15)
        p.line("ffcbcb", 2.3, 21, 24, 16, 24, 16, 28, 21, 29, 21, 34, 16, 34)
        p.line("ffcbcb", 2.3, 25, 24, 29, 24, 32, 27, 32, 31, 29, 34, 25, 34, 25, 24)
    else:
        p.poly("37373c", 8, 3, 36, 3, 40, 7, 40, 44, 8, 44)
        p.box("54544d", 10, 6, 28, 36)
        p.box("b5a514", 13, 9, 22, 13)
        for col in range(4):
            p.box("eed32a", 14+5.2*col, 11, 4.3, 9)
        p.box("333333", 13, 32, 22, 10)
        p.box("d17826", 16, 34, 16, 3)
        p.box(WHITE, 16, 37, 16, 3)


def external_drive(p, usb):
    p.shadow(25, 42, 23, 5)
    p.box("9b9b9e", 2, 34, 44, 9, METAL)
    p.box(BLACK, 5, 35, 38, 4)
    p.box("ccccd0", 6, 38, 36, 3)
    p.poly(ramp(5, 6, 11, 31, WHITE, "e7e7e8", "d7d7d9"), 6, 4, 42, 4, 46, 35, 2, 35,
           edge="b9b9be")
    p.line(WHITE, 1, 5, 33, 43, 33)
    p.line(METAL, 2, 24, 29, 24, 11 if usb else 22)
    p.line(METAL, 2, 24, 22, 15, 16, 15, 13)
    p.line(METAL, 2, 24, 22, 33, 16, 33, 13)
    p.oval(METAL, 15, 13, 2.4, 2.4)
    p.oval(METAL, 24, 28, 2.8, 2.8)
    if usb:
        p.poly(METAL, 21, 13, 24, 8, 27, 13, edge=None)
        p.box(METAL, 31, 11, 4, 4)
    else:
        p.oval(METAL, 33, 13, 2.4, 2.4)


def thumb_drive(p):
    p.box(ramp(19, 0, 10, 0, "a4a4a9", WHITE, "9c9ca1"), 17, 34, 14, 11, METAL)
    for x in (19, 26):
        p.box("575762", x, 40, 3, 2.5)
    rounded(p, ramp(9, 3, 14, 33, WHITE, "eeeeee", "b9b9bf"), 13, 2, 22, 36, 2.4, METAL)
    p.line(WHITE, 1.3, 14.5, 34, 14.5, 5, 16, 3.6, 32, 3.6)
    p.line("b0b0b7", 1.1, 15, 35, 33, 35)


def render(p, stem):
    draw = {
        "input-mouse": mouse, "input-keyboard": keyboard, "video-display": display,
        "scanner": scanner, "camera-photo": camera, "printer": printer,
        "battery": battery, "media-floppy": floppy, "drive-removable-media-usb": thumb_drive,
    }.get(stem)
    if draw:
        draw(p)
    elif stem in ("media-optical", "media-optical-audio"):
        disc(p, stem.endswith("-audio"))
    elif stem in ("phone", "multimedia-player"):
        handheld(p, stem == "phone")
    elif stem in ("gnome-dev-media-sdmmc", "gnome-dev-media-sm"):
        card(p, stem.endswith("sdmmc"))
    elif stem in ("gnome-dev-harddisk-1394", "gnome-dev-harddisk-usb"):
        external_drive(p, stem.endswith("-usb"))
    else:
        return False
    return True
