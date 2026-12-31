"""Scalable document, edit, mail and object operations from the NineIcons toolbar."""
import math

if __package__:
    from . import device_art
    from .icon_art import INK, WHITE, ramp
    from .toolbar_art import plus, reflect
else:
    import device_art
    from icon_art import INK, WHITE, ramp
    from toolbar_art import plus, reflect

BLUE = ("a6e4ff", "4a9bdb", "275492")
VIOLET = ("edbcff", "b67ace", "773892")
GOLD = ("fff5ae", "f6b73c", "a16518")
LIME = ("effa96", "aacb3b", "588129")
STEEL = "646573"


def arrow(p, x, y, size, colors, angle=0):
    """Badge arrow centered at (x, y), pointing right before rotation."""
    p.c.save()
    p.c.translate(x, y)
    p.c.rotate(angle)
    p.c.scale(size/20, size/20)
    light, shade, edge = colors
    p.poly(ramp(0, -8, 0, 17, light, shade),
           -10, -5, 0, -5, 0, -9, 10, 0, 0, 9, 0, 5, -10, 5, edge=edge, width=1.6)
    p.line(light, .95, -8.5, 3, -8.5, -3.6, 1.5, -3.6, 1.5, -6, 7, -1)
    p.c.restore()


def gear(p, x, y, r):
    points = []
    for tooth in range(8):
        for offset, radius in ((-.29, .76), (-.16, 1), (.16, 1), (.29, .76)):
            a = (tooth+offset)*math.pi/4
            points.extend((x+radius*r*math.cos(a), y+radius*r*math.sin(a)))
    p.poly(ramp(x, y-r, 0, r*2, WHITE, "c3c3cf", "ebebf1"), *points, edge=STEEL)
    p.oval("aaaab2", x, y, r*.41, r*.41, WHITE)
    p.oval("ededee", x, y, r*.28, r*.28, STEEL)


def clock(p, recent):
    p.shadow(25, 41, 20, 6)
    p.oval(ramp(8, 9, 28, 27, "85868f", "31313b"), 23, 22, 19, 19, INK)
    p.oval(ramp(0, 6, 0, 32, WHITE, "d8d8df"), 23, 22, 16.8, 16.8, STEEL)
    if recent:
        p.line(INK, 2, 23, 11, 23, 22, 30, 28)
        p.c.arc_negative(23, 22, 15, 0, -math.pi)
        p.finish(None, STEEL, 2.3)
        p.poly("b2b3be", 2, 21, 15, 21, 8, 29, edge=STEEL)
    else:
        for x, y in ((23, 9), (10, 22), (36, 22), (23, 35)):
            p.oval(STEEL, x, y, 1.2, 1.2)
        p.line(INK, 2.2, 16, 16, 23, 22, 31, 13)
        p.line("cf3548", 1.3, 23, 22, 35, 18)
        plus(p, 36, 36)


def magnifier(p):
    p.line(INK, 6, 21, 23, 36, 36)
    p.line("777783", 1.4, 24, 24, 36, 35)
    p.oval(ramp(8, 10, 12, 16, WHITE, "bccdde"), 14.5, 16, 11, 11, INK)
    p.c.arc(14.5, 16, 9.5, 0, math.tau)
    p.finish(None, STEEL, 1.7)
    p.c.arc(14.5, 16, 7.5, 3.3, 4.7)
    p.finish(None, WHITE, 1.6)


def pencil(p):
    p.poly("eddb8a", 14, 41, 18, 29, 26, 36, edge="736433")
    p.poly(INK, 14, 41, 15, 37, 18, 39, edge=None)
    p.poly(ramp(22, 23, 8, 7, "6c6d75", "292a35", "626372"),
           18, 29, 36, 7, 44, 14, 26, 36)
    p.poly("ecabce", 34, 9, 38, 4, 46, 11, 42, 16, edge="855875")
    p.line(WHITE, 2, 32.5, 11, 40.5, 18)


def page(p, stem):
    p.shadow(25, 43, 19, 4)
    p.box(ramp(0, 3, 0, 41, WHITE, "e0e0e4"), 7, 2, 34, 42, STEEL)
    p.line(WHITE, 1.1, 8, 42, 8, 3, 39, 3)
    if stem in ("document-export", "document-import", "document-revert"):
        color = GOLD if stem == "document-revert" else VIOLET if stem == "document-import" else BLUE
        if stem != "document-export":
            reflect(p)
        if stem == "document-import":
            p.c.translate(-11, 0)
        p.c.move_to(25, 35)
        p.c.curve_to(16, 28, 19, 15, 32, 14)
        p.c.line_to(32, 8)
        p.c.line_to(45, 19)
        p.c.line_to(32, 30)
        p.c.line_to(32, 24)
        p.c.curve_to(25, 24, 22, 28, 25, 35)
        p.finish(ramp(30, 12, 0, 18, *color), color[2], 1.45)
        p.line(color[0], 1, 24, 19, 29, 16, 34, 15.6, 34, 12, 41, 18)
    elif stem == "document-save":
        arrow(p, 24, 24, 23, BLUE, math.pi/2)
    elif stem == "mail-message-new":
        pencil(p)
    else:
        if stem == "edit-select-all":
            p.box("c5dbea", 10, 6, 28, 34)
        for i, length in enumerate((25, 21, 25, 23, 19, 25, 21, 12)):
            p.box("8e929e", 12, 8+4*i, length, 1.8)
        if stem == "document-page-setup":
            p.poly(ramp(0, 11, 0, 29, *LIME[:2]), 3, 9, 34, 40, 3, 40, edge=LIME[2])
            p.poly(WHITE, 10, 26, 17, 33, 10, 33, edge=LIME[2])
            for x in range(7, 30, 3):
                p.line(LIME[2], 1, x, 39, x, 37 if x % 2 else 36)
        else:
            p.box(WHITE, 24, 32, 10, 8)
            p.line(INK, 2, 29, 32, 29, 40)
            for y in (32, 40):
                p.line(INK, 2, 26, y, 32, y)


def transfer(p, stem):
    # Copied items retain a solid original. Moved items leave a dashed outline.
    mail = stem.startswith("mail-")
    if stem.endswith("-move"):
        p.c.set_dash([3, 4])
        p.box(None, 3, 5, 33, 26, STEEL)
        p.c.set_dash([])
    elif mail:
        envelope(p, 3, 5, 33)
    else:
        p.poly("e5e5ea", 3, 32, 3, 7, 16, 7, 19, 10, 35, 10, 35, 32, edge=STEEL)
        p.box(ramp(0, 13, 0, 18, WHITE, "b6b7c3"), 3, 13, 32, 19, STEEL)
    if mail:
        envelope(p, 11, 18, 34)
    else:
        p.poly(WHITE, 12, 42, 12, 19, 25, 19, 28, 22, 44, 22, 44, 42, edge=STEEL)
        p.box(ramp(0, 25, 0, 17, "e5f5ff", "71a2ce"), 12, 25, 32, 17, "375075")
        p.line(WHITE, 1, 13, 40, 13, 26, 42, 26)


def envelope(p, x=3, y=6, w=40):
    h = w*.71
    p.box(ramp(x, y, 0, h, WHITE, "e5e5e1"), x, y, w, h, STEEL)
    p.line("a2a2a2", 1.2, x+1, y+h-1, x+w/2, y+h*.36, x+w-1, y+h-1)
    p.poly(ramp(x, y, 0, h*.65, WHITE, "e8e8e8"),
           x+1, y+1, x+w-1, y+1, x+w*.6, y+h*.6, x+w*.4, y+h*.6, edge="99999e")
    p.line(WHITE, 1.3, x+1, y+1, x+w-1, y+1)


def mail_action(p, stem):
    if stem == "mail-mark-junk":
        p.shadow(24, 39, 21, 6)
        p.poly("deded8", 4, 28, 15, 9, 23, 6, 27, 10, 35, 11, 38, 18, 44, 23,
               40, 33, 29, 40, 24, 36, 12, 36, edge=STEEL)
        p.poly(WHITE, 4, 28, 17, 23, 19, 12, 27, 18, 29, 27, 20, 24, edge="b9b9b2")
        p.poly("f4f4ef", 20, 24, 34, 30, 43, 25, 39, 34, 29, 40, edge="b9b9b2")
        return
    envelope(p)
    if stem == "mail-mark-important":
        p.poly("d8343e", 30, 17, 37, 17, 36, 35, 31, 35, edge="852131")
        p.oval("d8343e", 33.5, 41, 3, 3, "852131")
    elif stem == "mail-mark-not-junk":
        p.line(LIME[2], 7, 23, 34, 30, 41, 43, 20)
        p.line(LIME[0], 4, 23, 34, 30, 41, 43, 20)
    elif stem == "mail-mark-unread":
        p.oval(ramp(0, 23, 0, 20, *BLUE), 34, 34, 11, 11, BLUE[2])
        p.c.arc(34, 34, 9, 3.6, 5.5)
        p.finish(None, "c2ecff", 1.6)
    elif stem == "edit-delete-mail":
        p.c.arc(32, 32, 11, 0, math.tau)
        p.finish(None, "c22941", 5)
        p.line("c22941", 4.5, 24, 24, 40, 40)
        p.c.arc(32, 32, 12.5, 3.7, 5.8)
        p.finish(None, "ff9286", 1)
    elif stem == "mail-send-receive":
        arrow(p, 21, 30, 21, GOLD, -math.pi/2)
        arrow(p, 36, 35, 21, LIME, math.pi/2)
    else:
        back = stem.startswith("mail-reply")
        if back:
            reflect(p)
        if stem.endswith("-all"):
            arrow(p, 34, 33, 22, BLUE, 0)
            arrow(p, 20, 33, 22, VIOLET, 0)
        else:
            arrow(p, 33, 33, 24, VIOLET if back else BLUE)


def insert(p, stem):
    p.shadow(24, 42, 12, 4)
    p.poly("ffcb70", 16, 35, 32, 35, 24, 43, edge="c56b21", width=1.5)
    if stem == "insert-link":
        for x in (12, 36):
            p.oval("dadadb", x, 21, 10.5, 8, STEEL)
            p.oval(WHITE, x, 21, 6, 3, STEEL)
        p.line(INK, 7, 11, 21, 37, 21)
        p.line("bac0bd", 4.5, 11, 21, 37, 21)
        p.line(WHITE, 1, 11, 20, 37, 20)
    elif stem == "insert-object":
        p.box(ramp(0, 8, 0, 23, "80b6e9", "3764a3"), 13, 8, 22, 23, BLUE[2])
        p.poly("a5ddfb", 13, 8, 17, 4, 39, 4, 35, 8, edge=BLUE[2])
        p.poly("30508c", 35, 8, 39, 4, 39, 26, 35, 31, edge=BLUE[2])
    elif stem == "insert-image":
        p.box(WHITE, 4, 5, 40, 26, STEEL)
        p.box(ramp(0, 8, 0, 20, "674c34", "e8a345", "ffe6a2"), 7, 8, 34, 20, INK)
        p.oval("ffe6aa", 17, 25, 6, 3)
        p.line("503324", 2, 30, 27, 29, 19, 32, 13)
        for x, y in ((23, 12), (18, 15), (38, 14)):
            p.line("503324", 1.2, 29, 21, x, y)
    else:
        p.box(WHITE, 3, 7, 42, 23, STEEL)
        p.line(INK, 3, 7, 25, 12, 12, 17, 25)
        p.line(INK, 2.3, 10, 21, 14, 21)
        p.line(INK, 2.8, 22, 12, 22, 25)
        p.c.arc(26, 21, 4, 0, math.tau)
        p.finish(None, INK, 2.4)
        p.c.arc(38, 21, 4, .75, math.tau-.75)
        p.finish(None, INK, 2.5)


def transform(p, stem):
    if stem.startswith("object-flip"):
        if stem.endswith("vertical"):
            p.c.translate(0, 48)
            p.c.rotate(-math.pi/2)
        p.poly(ramp(6, 9, 12, 30, WHITE, "d4d5d1"), 3, 40, 17, 5, 17, 40, edge=STEEL)
        p.poly(ramp(32, 9, 12, 30, *VIOLET[:2]), 31, 40, 31, 5, 45, 40, edge=VIOLET[2])
        for y in range(3, 44, 9):
            p.box("ffbc50", 22, y, 4, 5, "ba5012")
    elif stem == "object-inverse":
        p.shadow(24, 42, 19, 5)
        p.oval(ramp(0, 4, 0, 40, WHITE, "bdbdc5"), 24, 23, 20, 20, INK)
        p.c.arc(24, 23, 20, math.pi/2, 3*math.pi/2)
        p.c.close_path()
        p.finish(ramp(0, 5, 0, 37, "808084", "343438"), INK)
    else:
        if stem.endswith("right"):
            reflect(p)
        p.shadow(25, 42, 18, 5)
        p.c.move_to(22, 3)
        p.c.line_to(8, 11)
        p.c.line_to(22, 21)
        p.c.line_to(22, 16)
        p.c.curve_to(40, 17, 37, 43, 9, 32)
        p.c.curve_to(14, 50, 43, 48, 43, 26)
        p.c.curve_to(43, 13, 32, 7, 22, 7)
        p.c.close_path()
        p.finish(ramp(0, 7, 0, 38, *VIOLET[:2]), VIOLET[2], 1.5)
        p.oval(VIOLET[1], 22, 26, 2.7, 2.7, VIOLET[2])


def render(p, stem):
    if stem in ("appointment-new", "document-open-recent"):
        clock(p, stem == "document-open-recent")
    elif stem in ("document-export", "document-import", "document-revert",
                  "document-save", "document-page-setup", "edit-select-all", "mail-message-new"):
        page(p, stem)
    elif stem in ("system-run", "document-properties"):
        p.shadow(24, 42, 19, 5)
        if stem == "system-run":
            for x, y, r in ((13, 12, 10), (32, 28, 14), (11, 37, 7)):
                gear(p, x, y, r)
        else:
            gear(p, 24, 22, 20)
    elif stem == "document-print-preview":
        device_art.printer(p)
        magnifier(p)
    elif stem == "edit-find-replace":
        magnifier(p)
        pencil(p)
    elif stem == "edit-clear":
        p.shadow(22, 42, 19, 5)
        p.line("77512c", 7, 37, 5, 26, 25)
        p.line("e2af5a", 4, 37, 5, 26, 25)
        p.poly(ramp(15, 23, 19, 10, "fffaaa", "d9ad37"),
               20, 19, 31, 24, 29, 45, 17, 42, 5, 35, edge="826225")
        for x in range(9, 26, 5):
            p.line("ad832a", 1, x, 35+(x-9)*.44, 22+(x-9)*.4, 24+(x-9)*.2)
        p.line(STEEL, 4, 19, 19, 32, 25)
    elif stem in ("mail-move", "mail-copy", "folder-move", "folder-copy"):
        transfer(p, stem)
    elif stem in ("edit-delete-mail", "mail-forward", "mail-forward-all",
                  "mail-mark-important", "mail-mark-junk", "mail-mark-not-junk",
                  "mail-mark-unread", "mail-reply-all", "mail-reply-sender", "mail-send-receive"):
        mail_action(p, stem)
    elif stem in ("insert-image", "insert-link", "insert-object", "insert-text"):
        insert(p, stem)
    elif stem in ("object-flip-horizontal", "object-flip-vertical", "object-inverse",
                  "object-rotate-left", "object-rotate-right"):
        transform(p, stem)
    elif stem == "media-import-audio-cd":
        device_art.disc(p, False)
        arrow(p, 33, 34, 23, LIME, math.pi/2)
    elif stem == "go-jump":
        p.shadow(28, 41, 17, 5)
        p.c.move_to(2, 24)
        p.c.curve_to(4, -1, 40, -1, 40, 25)
        for x, y in ((46, 25), (33, 41), (19, 25), (26, 25)):
            p.c.line_to(x, y)
        p.c.curve_to(26, 13, 12, 11, 2, 24)
        p.finish(ramp(0, 7, 0, 32, *BLUE), BLUE[2], 1.4)
    elif stem == "view-fullscreen":
        arrow(p, 34, 14, 23, BLUE, -math.pi/4)
        arrow(p, 14, 34, 23, BLUE, 3*math.pi/4)
    else:
        return False
    return True
