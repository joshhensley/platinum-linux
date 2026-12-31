"""Toolbar and media glyphs with beveled faces and matching reflected pairs."""
import math

if __package__:
    from .icon_art import ramp, INK, WHITE, arrow
else:
    from icon_art import ramp, INK, WHITE, arrow


def reflect(p):
    p.c.translate(48,0)
    p.c.scale(-1,1)


def media(p, name):
    blue = ramp(0,9,0,30,"a6ddff","457ac0")
    if name == "media-record":
        p.oval(ramp(0,3,0,42,"ff8584","c41620"),24,24,20,20,"783639")
        p.c.arc(24,24,17,-2.8,-.8)
        p.finish(None,"ffcbc2",1.3)
    elif name == "media-eject":
        p.poly("4b4c55",4,28,24,7,44,28)
        p.box("4b4c55",4,33,40,7,INK)
        p.line(WHITE,1,8,26,24,10,39,26)
    elif name.startswith("media-playback-"):
        if name.endswith("pause"):
            for x in (6,27):
                p.box(blue,x,4,15,40,"30477c")
                p.line("d4f2ff",1.4,x+2,41,x+2,6,x+13,6)
        elif name.endswith("start"):
            p.poly(ramp(0,6,0,35,"e9f99b","92b837"),6,4,44,24,6,44,edge="48672d")
            p.line(WHITE,1.4,8,40,8,7,39,24)
        else:
            p.box(ramp(0,4,0,40,"ff8780","b61519"),4,4,40,40,"863a40")
            p.line("ffcbc2",1.4,6,41,6,6,41,6)
    elif name.startswith(("media-seek-","media-skip-")):
        if name.endswith("backward"):
            reflect(p)
        if name.startswith("media-skip-"):
            p.box(blue,39,8,6,32,INK)
        for x in (3,21):
            p.poly(blue,x,10,x+19,24,x,38,edge="374574")
            p.line("cce9ff",1,x+1.6,34,x+1.6,13,x+15,24)
    else:
        return False
    return True


def plus(p,x,y):
    p.poly(ramp(0,y-8,0,16,"d9ed7c","7bb03f"),x-3,y-9,x+3,y-9,x+3,y-3,x+9,y-3,
           x+9,y+3,x+3,y+3,x+3,y+9,x-3,y+9,x-3,y+3,x-9,y+3,x-9,y-3,x-3,y-3,
           edge="465c29",width=1.5)
    p.line("f7ffbb",.85,x-7,y-1.6,x-1.6,y-1.6,x-1.6,y-7.6,x+1.6,y-7.6)


def disc(p, color):
    p.oval(ramp(0,4,0,40,*color),24,24,21,21,INK)
    p.c.arc(24,24,18,-2.9,-.6)
    p.finish(None,"fff9ef",1.1)


def render(p, stem):
    if stem.startswith("media-"):
        return media(p,stem)
    if stem in ("go-first","go-last","go-top","go-bottom"):
        if stem == "go-last":
            reflect(p)
        if stem in ("go-top","go-bottom"):
            p.c.translate(24,24)
            p.c.rotate(math.pi/2 if stem == "go-top" else -math.pi/2)
            p.c.translate(-24,-24)
        p.box("b3d375",2,5,4,38,"3e5238")
        p.c.translate(48,0)
        p.c.scale(-.91,1)
        arrow(p,"go-next")
    elif stem.startswith("zoom-"):
        p.box(ramp(0,5,0,37,"fcfcfc","ccccd7"),5,5,38,38,"414258")
        p.line(WHITE,1.4,7,40,7,7,40,7)
        if stem == "zoom-fit-best":
            for _ in range(4):
                p.line("484a65",3,12,19,12,12,19,12)
                p.c.translate(48,0)
                p.c.rotate(math.pi/2)
        elif stem == "zoom-original":
            p.line("484a65",3,19,18,25,13,25,34)
            p.line("484a65",3,19,34,31,34)
        else:
            p.box("484a65",12,22,24,4)
            if stem == "zoom-in":
                p.box("484a65",22,12,4,24)
    elif stem == "list-add":
        p.c.scale(2,2)
        plus(p,12,12)
    elif stem == "list-remove":
        p.box(ramp(0,17,0,14,"ff8585","b0131f"),4,17,40,14,"6c2738")
        p.line("ffdbda",1,6,29,6,19,42,19)
    elif stem in ("system-shutdown","system-log-out"):
        shutdown = stem == "system-shutdown"
        disc(p,("ff695b","b41514") if shutdown else ("fafafa","a7a7ad"))
        p.c.arc(24,25,12,-1.0,math.pi+1)
        p.finish(None,WHITE if shutdown else INK,3.4)
        p.line(WHITE if shutdown else INK,3.4,24,9,24,22)
    elif stem in ("window-close","process-stop"):
        stop = stem == "process-stop"
        if stop:
            disc(p,("f66356","b51710"))
        for _ in range(2):
            p.line(WHITE if stop else INK,5 if stop else 8,12,12,36,36)
            if not stop:
                p.line("676875",4,12,12,36,36)
            reflect(p)
    elif stem in ("help-info","help-hint","help-contents","help-faq"):
        if stem == "help-faq":
            p.poly("eeeef7",7,28,18,35,5,46,edge="494961")
            disc(p,("b6b3d3","5b5a91"))
        else:
            disc(p,("95d8ff","2562aa"))
        if stem in ("help-contents","help-faq"):
            p.c.move_to(17,17)
            p.c.curve_to(17,7,35,9,31,19)
            p.c.curve_to(30,22,24,23,24,28)
            p.finish(None,WHITE,3.7)
        elif stem == "help-info":
            p.oval(WHITE,27,13,2.6,2.6)
            p.line(WHITE,3.3,20,22,25,20,21,35,27,33)
            return True
        else:
            p.line(WHITE,4,24,12,24,28)
        p.oval(WHITE,24,35,2.4,2.4)
    elif stem in ("window-new","tab-new","view-restore"):
        p.box("f2f2f6",3,6,36,32,INK)
        p.box("c1c2d9",3,6,36,7,INK)
        for y in (8,10):
            p.box("65657d",10,y,25,1)
        p.box(WHITE,5,8,3,3,INK)
        if stem == "tab-new":
            p.box("c9c9e2",4,14,15,5,INK)
        if stem != "view-restore":
            plus(p,36,35)
        else:
            p.box("d6d7ed",14,19,31,24,INK)
            p.box("a4a5ca",14,19,31,6,INK)
    elif stem in ("help-about","bookmark-new"):
        points = []
        for i in range(10):
            a = i*math.pi/5
            r = 21 if i%2==0 else 11
            points.extend([24+math.sin(a)*r,24-math.cos(a)*r])
        p.poly(ramp(0,6,0,37,"fff297","faaf2f","d5761b"),*points,edge="83521c",width=1.45)
        if stem == "bookmark-new":
            plus(p,36,36)
    elif stem == "view-refresh":
        p.c.arc(24,24,16,-1.6,math.pi*1.26)
        p.finish(None,"293b62",9)
        p.c.arc(24,24,16,-1.6,math.pi*1.26)
        p.finish(None,ramp(0,5,0,38,"addcfa","4688c0"),6)
        p.poly("7ebbec",20,1,34,8,20,16,edge="293b62")
        p.box("7ebbec",19,5,3,6)
    else:
        return False
    return True
