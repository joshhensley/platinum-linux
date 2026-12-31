"""Platinum control panels and desktop utilities, on the shared 48-unit grid."""
import math

if __package__:
    from .icon_art import INK, WHITE, folder, ramp
else:
    from icon_art import INK, WHITE, folder, ramp

STEEL = "666779"
PAPER = "fbfbf9"
BLUE = "34378c"


def raised(p, x, y, w, h, fill="d6d6dc"):
    p.box(fill, x, y, w, h, INK)
    p.line(WHITE, 1.1, x+1, y+h-1, x+1, y+1, x+w-1, y+1)
    p.line(STEEL, 1.1, x+w-1, y+2, x+w-1, y+h-1, x+2, y+h-1)


def control(p):
    # The paired cutouts on a classic Control Panel icon.
    p.shadow(26, 43, 22, 4)
    p.poly(ramp(0, 3, 0, 40, "fafafa", "cdced3"),
           2, 3, 15, 3, 15, 6, 33, 6, 33, 3, 46, 3, 46, 43,
           33, 43, 33, 40, 15, 40, 15, 43, 2, 43)
    p.line(WHITE, 1.5, 3.5, 41, 3.5, 4.5, 13, 4.5)
    p.line(STEEL, 1.5, 44.5, 5, 44.5, 41.5, 35, 41.5)
    p.line(WHITE, 1, 15, 7, 33, 7)
    p.line(STEEL, 1, 15, 39, 33, 39)


def preferences(p, stem):
    control(p)
    if stem == "preferences-desktop":
        # Slider, title bar stripes, palette buttons and sample window.
        p.box(WHITE, 8, 11, 3, 25, STEEL)
        raised(p, 5, 19, 9, 6)
        p.line(INK, 1, 8, 21, 8, 23, 11, 23, 11, 21)
        p.line(STEEL, 1, 16, 8, 16, 37)
        p.line(WHITE, 1, 17, 8, 17, 37)
        p.box(PAPER, 20, 10, 22, 12, INK)
        p.box(BLUE, 20.5, 10.5, 21, 4)
        for x in range(22, 40, 3):
            p.box(WHITE, x, 12, 1.5, 1.5)
        p.box("bbbdd3", 22, 16, 12, 2)
        p.box("bbbdd3", 22, 19, 8, 1)
        for x, color in zip((20, 28, 36), ("686ba7", "59876c", "af5e76")):
            raised(p, x, 27, 6, 7, color)
    elif stem == "preferences-desktop-accessibility":
        p.oval(ramp(0, 10, 0, 26, "6796cf", "343978"), 24, 23, 13.5, 13.5, INK)
        p.oval(WHITE, 24, 15.5, 2.6, 2.6)
        p.line(WHITE, 2.7, 15.5, 18.5, 24, 20.5, 32.5, 18.5)
        p.line(WHITE, 3.5, 24, 21, 24, 24.5)
        p.line(WHITE, 2.7, 19.5, 31.5, 24, 24.5, 28.5, 31.5)
    elif stem == "preferences-desktop-font":
        for x, y, color in ((4, 30, "253baf"), (19, 36, "4c1e8e")):
            p.poly(color, x, y, x+16, y-20, x+19, y-20, x+19, y,
                   x+15, y, x+15, y-15, x+3, y, edge=None)
            p.line(color, 2.1, x+7, y-8, x+16, y-8)
            p.box(color, x+12, y-1, 11, 2)
        p.line("b53646", 2, 28, 11, 32, 11, 35, 14)
        p.poly("b53646", 31, 14, 37, 13, 36, 18, edge=None)
    elif stem == "preferences-desktop-sound":
        p.box("c8c9e0", 7, 13, 18, 20, STEEL)
        p.poly(ramp(18, 11, 0, 24, "9298eb", WHITE, "8c89d4"),
               17, 20, 24, 20, 33, 11, 33, 35, 24, 26, 17, 26, edge=BLUE)
        for r in (6, 10):
            p.c.arc(31, 23, r, -.78, .78)
            p.finish(None, INK, 1.7)
    elif stem == "preferences-system-network":
        for _ in range(2):
            p.poly(ramp(0, 12, 0, 11, WHITE, "8b899f"),
                   14, 13, 30, 13, 30, 9, 42, 15.5, 30, 22, 30, 18, 14, 18)
            p.line(STEEL, 1.3, 6, 13, 11, 13)
            p.line(STEEL, 1.3, 9, 16, 12, 16)
            p.c.translate(24, 23)
            p.c.rotate(math.pi)
            p.c.translate(-24, -23)
    elif stem == "preferences-system-services":
        for x, y in ((11, 13), (24, 25), (37, 18)):
            p.box(STEEL, x-1, 11, 2, 25, WHITE)
            p.box(INK, x-1, 11, 1, 25)
            raised(p, x-4, y, 8, 7, "bcbeec")
            p.line(BLUE, .9, x-2, y+3, x+2, y+3)


def miniwindow(p, x, y, w, h):
    p.box(PAPER, x, y, w, h, STEEL)
    p.box("c4c6d7", x+.5, y+.5, w-1, 3)
    p.line(STEEL, .8, x, y+3.5, x+w, y+3.5)
    p.box(WHITE, x+1, y+1, 1.5, 1.5)


def monitor(p, stem):
    p.shadow(25, 43, 19, 4)
    raised(p, 19, 34, 10, 7)
    raised(p, 13, 40, 22, 4)
    raised(p, 2, 4, 44, 32)
    night = stem in ("preferences-desktop-screensaver", "desktop-effects")
    colors = ("485877", "121931") if night else ("a3d6f1", "385689")
    p.box(ramp(5, 7, 13, 26, *colors), 5, 7, 38, 25, INK)
    p.box("58a55d", 40, 33, 2, 1)
    if stem == "preferences-desktop-screensaver":
        p.c.move_to(32, 11)
        p.c.curve_to(42, 21, 31, 34, 20, 25)
        p.c.curve_to(31, 26, 34, 19, 32, 11)
        p.finish("f4f6da")
        for x, y in ((11, 25), (15, 13), (24, 18)):
            p.line(WHITE, 1, x, y-2, x, y+2)
            p.line(WHITE, 1, x-1.5, y, x+1.5, y)
    elif stem == "desktop-effects":
        p.line(INK, 4.5, 31, 16, 45, 41)
        p.line("a5a5b1", 1, 31, 18, 44, 41)
        for x, y, r in ((11, 26, 2), (18, 20, 3.5), (29, 14, 6)):
            p.poly("fff7af", x-r, y, x-1, y-1, x, y-r, x+1, y-1,
                   x+r, y, x+1, y+1, x, y+r, x-1, y+1, edge=None)
    elif stem == "system-config-display":
        p.poly("bbbcc6", 1, 6, 30, 36, 1, 36)
        p.poly("4b5078", 6, 18, 18, 31, 6, 31)
        p.box(ramp(35, 0, 8, 0, "f5d794", "bb8245"), 35, 3, 8, 42, "593a22")
        for y in range(6, 44, 3):
            p.line("74451c", 1, 36, y, 38 if y % 2 else 40, y)
    else:
        miniwindow(p, 10, 19, 13, 10)
        miniwindow(p, 24, 10, 15, 11)


def crt(p, stem):
    # Off-white desktop computer in three-quarter view, with a recessed CRT.
    p.shadow(26, 41, 19, 6)
    keyboard = stem == "xfce4-workspaces"
    if keyboard:
        p.c.translate(0, -2)
    x = 11 if keyboard else 7
    p.poly("535362", x+2, 24, 37, 29, 37, 36, 28, 41, x+2, 32)
    p.poly("888894", x, 5, x+11, 3, 39, 10, 39, 33, 28, 37, x, 28)
    p.poly("c0c0ca", x, 5, x+11, 3, 39, 10, 28, 13)
    p.poly(ramp(9, 6, 9, 29, "f8f8f7", "bbbcc4"), x, 5, 28, 13, 28, 37, x, 28)
    p.line(WHITE, .9, x+1, 27, x+1, 6.6, 26.5, 14.1)
    p.poly(STEEL, x+2.5, 11, 25, 16, 25, 29, x+2.5, 23)
    p.poly(ramp(15, 12, 0, 16, WHITE, "6fe3ef" if keyboard else "a1a4fd"),
           x+4, 13, 24, 17.5, 24, 27.5, x+4, 22.5, edge=None)
    if stem == "preferences-desktop-wallpaper":
        p.poly("6b6ec9", 11, 22.5, 14, 19, 19, 24, 22, 23, 24, 27.5, edge=None)
        p.oval("ffe58d", 19, 19, 1.6, 1.6)
    p.line(INK, 1.4, 20, 30, 25, 32)
    p.box("67a250", x+2, 26, 2, 1.6)
    if keyboard:
        p.poly("aaaab2", 4, 31, 14, 29, 41, 40, 41, 44, 31, 47, 4, 36)
        p.poly("ededeb", 4, 31, 14, 29, 41, 40, 31, 43)
        for i in range(3):
            p.line(STEEL, 1, 9+i*2, 32-i*.6, 31+i*2, 41-i*.6)


def console(p, terminal):
    p.shadow(25, 41, 22, 5)
    raised(p, 2, 6, 44, 35)
    colors = ("4264ed", "2c4cc6") if terminal else ("293538", "0b1418")
    p.box(ramp(5, 9, 0, 28, *colors), 5, 9, 38, 28, INK)
    if terminal:
        for n in (0, 5):
            p.line(WHITE, 1.7, 12+n, 12, 10+n, 21)
            p.line(WHITE, 1.7, 9, 14+n, 18, 14+n)
        p.box(WHITE, 21, 12, 5, 10)
        p.line(INK, 2, 32, 21, 32, 33)
        for y in (21, 33):
            p.line(INK, 2, 29, y, 35, y)
    else:
        for y in range(12, 37, 4):
            p.line("445550", .7, 6, y, 42, y)
        p.line("81e4cd", 1.8, 6, 23, 14, 23, 17, 13, 21, 31, 25, 19, 28, 23, 42, 23)


def panel(p, stem):
    p.shadow(25, 35, 22, 5)
    raised(p, 2, 10, 44, 26, ramp(0, 10, 0, 26, WHITE, "c5c5cd"))
    if stem == "gnome-panel-window-list":
        miniwindow(p, 6, 14, 12, 17)
        miniwindow(p, 10, 14, 13, 17)
        miniwindow(p, 14, 14, 14, 17)
        for y in (19, 23, 27):
            p.box("9495a1", 30, y, 12, 1.5)
    elif stem == "gnome-panel-notification-area":
        for y in (16, 22, 28):
            p.line(STEEL, 1.4, 7, y, 13, y)
        info(p, 30, 30, 14)
    else:
        raised(p, 5, 14, 7, 18)
        p.poly(INK, 7, 20, 7, 26, 10, 23, edge=None)
        for x in (16, 26, 36):
            p.line(STEEL, .8, x-1, 13, x-1, 33)
            p.line(WHITE, .8, x, 13, x, 33)
        p.box("aeb4f9", 18, 19, 5, 7, BLUE)
        p.box(WHITE, 19, 20, 3, 1.5)
        p.oval("81839e", 31, 23, 3.4, 3.4, INK)
        p.line(WHITE, 1, 31, 20.5, 31, 23, 33, 23)
        p.poly("a6a8d7", 38, 21, 40, 21, 43, 18, 43, 28, 40, 25, 38, 25)


def info(p, x, y, r):
    p.oval(ramp(x, y-r, 0, 2*r, "91c8ff", "2364a8", "223f85"),
           x, y, r, r, BLUE)
    p.oval(WHITE, x, y-r*.5, r*.14, r*.14)
    p.line(WHITE, r*.24, x-r*.17, y-r*.06, x, y-r*.06, x, y+r*.55)
    p.line(WHITE, r*.17, x-r*.23, y+r*.56, x+r*.23, y+r*.56)


def desktop(p, stem):
    p.shadow(25, 41, 22, 5)
    raised(p, 3, 5, 42, 37, ramp(4, 6, 5, 35, "a8e1f5", "3461aa"))
    if stem == "preferences-system-windows":
        for i in (0, 6, 12):
            miniwindow(p, 8+i, 10+i, 18, 14)
    elif stem == "plugin-scale":
        miniwindow(p, 7, 11, 12, 10)
        miniwindow(p, 22, 10, 17, 14)
        miniwindow(p, 15, 26, 17, 11)
    else:
        raised(p, 3, 5, 42, 7)
        miniwindow(p, 8, 25, 14, 11)
        miniwindow(p, 24, 15, 16, 12)
        p.poly(ramp(13, 20, 0, 19, "eef99e", "a7cc47"), 14, 29, 25, 19, 25, 24,
               42, 24, 42, 34, 25, 34, 25, 39, edge="3a5e23")
        p.line(WHITE, 1, 17, 29, 23.5, 23, 23.5, 25.5, 40, 25.5)


def category(p, stem):
    folder(p, "folder")
    if stem == "applications-graphics":
        # Camera lens with registration colors around the glass.
        p.box("e7e7e5", 4, 23, 22, 20, INK)
        for color, x, y, w, h in (("3366c6", 5, 24, 20, 2), ("c42c31", 5, 26, 2, 16),
                                 ("eeba22", 23, 26, 2, 16), ("398245", 7, 40, 16, 2)):
            p.box(color, x, y, w, h)
        p.oval(ramp(10, 27, 7, 11, "999aa3", "202131"), 15, 33, 7, 7, INK)
        p.oval(INK, 15, 33, 4, 4)
        p.oval(WHITE, 13, 31, 1.4, 1.4)
    elif stem == "applications-utilities":
        p.poly("515462", 5, 30, 16, 24, 29, 30, 29, 41, 17, 46, 5, 41)
        p.poly("b1b2bb", 5, 30, 17, 35, 29, 30, 29, 41, 17, 46, 5, 41)
        p.line(STEEL, 1, 17, 35, 17, 45)
        p.line(INK, 3.2, 11, 34, 11, 27, 17, 24, 23, 27, 23, 34)
        p.line(WHITE, .9, 11, 30, 11, 27, 17, 24, 23, 27)
        p.box("d5bb6e", 20, 36, 3, 4, INK)
    else:
        miniwindow(p, 4, 21, 23, 21)
        raised(p, 12, 31, 12, 7)
        p.line(INK, 1, 7, 28, 20, 28)


def magnifier(p, files):
    p.shadow(24, 40, 21, 6)
    if files:
        for y in (15, 10, 5):
            p.poly("eeeeef", 3, y+11, 22, y+1, 41, y+11, 24, y+22)
    else:
        raised(p, 4, 5, 38, 35)
        for y in (12, 19, 26, 33):
            p.box("9899a0", 10, y, 24, 2)
    p.line(INK, 7, 7, 41, 22, 26)
    p.line("e8a953", 4.3, 7, 41, 22, 26)
    p.line("fff0b1", 1, 6, 40, 20, 26)
    p.oval("f6bf57", 30, 18, 14, 14, INK)
    p.oval(ramp(20, 8, 14, 18, WHITE, "a2ecef"), 30, 18, 11.5, 11.5, STEEL)
    p.c.arc(30, 18, 9, 3.3, 4.8)
    p.finish(None, WHITE, 2.1)


def pencil(p, stem):
    p.shadow(25, 40, 21, 5)
    if stem == "preferences-desktop-theme":
        for i, swatch in enumerate(("5ac052", "458cdd", "6a48a4", "da3f57", "f5c445")):
            angle = math.pi+i*math.pi/4
            p.oval(swatch, 24+18*math.cos(angle), 24+18*math.sin(angle), 5, 5)
    elif stem == "xfce4-notes-plugin":
        raised(p, 3, 13, 41, 28, "fff295")
        p.poly(ramp(16, 8, 4, 20, WHITE, "fff599", "d4b749"),
               4, 29, 28, 5, 37, 5, 30, 27, 10, 32, edge="a18226")
        p.line("604719", 1.4, 8, 34, 13, 37, 16, 34, 22, 36)
        p.c.translate(19, 8)
        p.c.scale(.63, .65)
    else:
        raised(p, 3, 6, 31, 37, PAPER)
        p.box("95a9d6", 5, 8, 27, 4)
        for y in (16, 22, 28, 34):
            p.box("a4a5ae", 8, y, 3, 3, STEEL)
            p.box("babac3", 14, y, 12, 1.7)
        p.c.translate(17, 5)
        p.c.scale(.72, .72)
    p.poly("ecd081", 7, 43, 11, 31, 19, 37)
    p.poly(INK, 7, 43, 8.5, 38.5, 11, 40, edge=None)
    p.poly(ramp(19, 20, 8, 6, "3b3b44", "9696a2", "424250"),
           11, 31, 32, 3, 40, 9, 19, 37)
    p.poly("d796ac", 29, 7, 32, 3, 40, 9, 37, 13)
    p.line(WHITE, 1.8, 28, 9, 36, 15)


def render(p, stem):
    if stem in ("preferences-desktop", "preferences-desktop-accessibility",
                "preferences-desktop-font", "preferences-desktop-sound",
                "preferences-system-network", "preferences-system-services"):
        preferences(p, stem)
    elif stem in ("system-config-display", "preferences-desktop-remote-desktop",
                  "preferences-desktop-screensaver", "desktop-effects"):
        monitor(p, stem)
    elif stem in ("xfce4-splash", "xfce4-workspaces"):
        crt(p, stem)
    elif stem in ("utilities-terminal", "utilities-system-monitor"):
        console(p, stem == "utilities-terminal")
    elif stem in ("gnome-panel", "gnome-panel-window-list", "gnome-panel-notification-area", "xfce4-panel"):
        panel(p, stem)
    elif stem in ("preferences-system-windows", "plugin-scale", "session-properties"):
        desktop(p, stem)
    elif stem in ("applications-graphics", "applications-utilities", "preferences-system-parental-controls"):
        category(p, stem)
    elif stem in ("catfish", "xfce4-appfinder"):
        magnifier(p, stem == "catfish")
    elif stem in ("preferences-desktop-theme", "xfce4-notes-plugin", "menu-editor"):
        pencil(p, stem)
    elif stem == "preferences-desktop-wallpaper":
        control(p)
        p.c.translate(3.5, 2)
        p.c.scale(.88, .88)
        crt(p, stem)
    elif stem == "preferences-desktop-default-applications":
        raised(p, 3, 7, 42, 36, "d6c4a3")
        p.poly(ramp(20, 11, 5, 29, "fffbbd", "fac84e", "de8e2e"),
               24, 9, 29, 20, 41, 21, 32, 29, 35, 40, 24, 34,
               13, 40, 16, 29, 7, 21, 19, 20, edge="735220")
    elif stem == "preferences-desktop-locale":
        p.shadow(24, 41, 21, 5)
        p.c.move_to(3, 7)
        p.c.curve_to(18, 1, 28, 14, 45, 7)
        p.c.line_to(45, 40)
        p.c.curve_to(28, 47, 18, 34, 3, 40)
        p.c.close_path()
        p.finish(ramp(3, 0, 42, 0, "4fb5e5", "3664a9", "5ba3df"), BLUE)
        for r in (6, 12):
            p.oval(None, 24, 24, r, 12, WHITE)
        for y in (18, 24, 30):
            p.line(WHITE, 1, 14, y, 34, y)
    elif stem == "preferences-system-power":
        p.shadow(24, 42, 19, 5)
        p.oval(ramp(10, 5, 16, 37, "fff7bf", "ffda71", "eaa239"), 24, 23, 20, 20, "986924")
        p.c.arc(24, 23, 18, 3.2, 5.7)
        p.finish(None, WHITE, 1.8)
        p.poly("493522", 28, 9, 15, 25, 23, 25, 20, 37, 33, 20, 25, 20, edge=None)
    elif stem == "xfce4-notifyd":
        p.shadow(25, 40, 21, 5)
        p.poly(ramp(0, 10, 0, 31, "565765", "171721"),
               2, 14, 5, 11, 27, 11, 31, 4, 34, 11, 43, 11, 46, 14,
               46, 38, 43, 41, 5, 41, 2, 38)
        info(p, 14, 26, 9)
        for y in (20, 26, 32):
            p.line("e8e8ed", 2, 27, y, 40-(y%5), y)
    elif stem == "xfce4-weather":
        p.c.move_to(9, 25)
        p.c.curve_to(-1, 22, 1, 12, 10, 13)
        p.c.curve_to(12, 0, 29, -1, 33, 12)
        p.c.curve_to(46, 8, 51, 26, 39, 26)
        p.c.close_path()
        p.finish(ramp(18, 7, 3, 18, "edeff0", "99adc5"), "43587e")
        p.poly("fff5b3", 20, 19, 31, 19, 25, 28, 32, 28,
               14, 46, 20, 33, 14, 33, edge=BLUE)
    else:
        return False
    return True
