"""High-density file emblems. All lettering is drawn, independent of installed fonts."""
import math

if __package__:
    from .icon_art import ramp, INK, WHITE
else:
    from icon_art import ramp, INK, WHITE


def paper(p, edge=INK):
    p.shadow(32,42,15,6)
    p.poly(ramp(9,5,24,32,WHITE,"fafafb","e2e2eb"),6,1,32,1,41,10,41,46,6,46,edge=edge)
    p.line("c7c7d2",1.15,8,44.5,39,44.5,39,12)
    p.poly("c5c8e2",32,1,32,10,41,10,edge=edge)
    p.line(WHITE,.8,33.3,4.5,33.3,8.8,37.5,8.8)


def writing(p, code=False):
    for i, length in enumerate((18,24,20,15,22,19,12)):
        y = 13+4.2*i
        if code:
            x = 12 + (0,3,5,5,3,3,0)[i]
            tone = ("394278","a63a52","5b6c93","457464","a63a52","57708a","394278")[i]
            p.box(tone,x,y,length*.46,1.7)
            p.box("87879c",x+length*.46+1.5,y,length*.3,1.7)
        else:
            p.box("696a82",12,y,length,1.55)


def pdf(p):
    paper(p)
    # The red tab is legible at 32 physical pixels without a font lookup.
    p.box("b50d27",1,6,33,12,"2c1523")
    p.line("f56269",.7,2,16.8,2,7,33,7)
    p.line(WHITE,1.4,6,15,6,9,10.5,9,10.5,12,6,12)
    p.line(WHITE,1.4,15,15,15,9,18,9,20,11,20,13,18,15,15,15)
    p.line(WHITE,1.4,24,15,24,9,29,9)
    p.line(WHITE,1.4,24,12,28,12)
    c = p.c
    c.move_to(23,26)
    c.curve_to(22,30,17,42,12,41)
    c.curve_to(8,37,31,31,35,35)
    c.curve_to(42,43,20,35,21,23)
    c.curve_to(21,19,25,19,23,26)
    p.finish(None,"494781",1.3)


def parcel(p):
    p.shadow(24,40,23,7)
    p.poly("e4cba1",3,14,10,4,38,4,45,14,45,42,3,42,edge="513f35")
    p.box(ramp(0,14,0,27,"d4b98a","b78c62"),4,15,40,26)
    p.line("fff0cc",1,4,40,4,14,44,14)
    p.line("947654",1.3,4,15,44,15)
    p.poly("f7dfae",20,5,27,5,29,13,29,23,26,21,24,23,21,21,19,23,19,13,edge=None)
    p.box("fff8db",8,30,15,8,"876747")
    p.line("948372",1,10,33,20,33)
    p.line("948372",1,10,35,16,35)


def office(p, stem):
    template = stem.endswith("-template")
    if "spreadsheet" in stem:
        tone = "568e3b"
    elif "presentation" in stem:
        tone = "cf672b"
    elif "drawing" in stem:
        tone = "cb9325"
    else:
        tone = "397ab2"
    paper(p,tone)
    p.box(tone,7,2,3,43)
    if "spreadsheet" in stem:
        p.box("e4f0d9",13,13,23,26)
        p.box("a1d756",13,13,23,5)
        for x in (13,20,28,36):
            p.line("4a5f44",.9,x,13,x,39)
        for y in (13,18,23,28,33,39):
            p.line("4a5f44",.9,13,y,36,y)
    elif "presentation" in stem:
        for y in (14,18,22,26,30,34):
            p.box(tone,13,y,8 if y > 18 else 20,1.7)
        p.oval("e7996d",30,28,8,8)
        p.poly("a44422",30,20,30,28,38,28,edge=None)
    elif "drawing" in stem:
        p.poly("ffe996",13,36,18,15,35,34,edge=tone,width=1.5)
        for x,y in ((13,36),(18,15),(35,34)):
            p.oval(WHITE,x,y,2,2,tone)
    else:
        writing(p)
    if template:
        p.poly("c1bed0",23,46,41,28,41,46)
        p.poly(WHITE,31,43,38,36,38,43,edge="6e6c89")


def render(p, stem):
    if stem in ("application-pdf","gnome-mime-application-pdf"):
        pdf(p)
    elif stem in ("package","softwarecenter"):
        parcel(p)
    elif stem in ("office-document","text-x-generic-template","text","text-x-generic","text-x-script"):
        paper(p)
        if stem == "office-document":
            p.box("509aca",7,2,3.5,43)
        if stem != "text-x-generic":
            writing(p,stem=="text-x-script")
        if stem.endswith("-template"):
            p.poly("d4d3e1",26,46,41,31,41,46)
    elif stem.startswith(("x-office-","libreoffice-spreadsheet","libreoffice-presentation",
                          "libreoffice-text","libreoffice-drawing")):
        office(p,stem)
    elif stem in ("text-html","application-x-php","text-css"):
        paper(p)
        tone = {"text-html":"c04e1e","application-x-php":"81419c","text-css":"367bbc"}[stem]
        if stem == "text-css":
            for _ in range(2):
                p.line(tone,2.5,19,15,16,15,16,22,12,25,16,28,16,35,19,35)
                p.c.translate(47,0)
                p.c.scale(-1,1)
        else:
            p.line(tone,2.5,17,20,11,25,17,30)
            p.line(tone,2.5,30,20,36,25,30,30)
            if stem == "text-html":
                p.line(tone,2.5,26,17,21,33)
            else:
                p.line(tone,2.5,20,19,21,17,25,17,27,19,27,22,23,25,23,27)
                p.oval(tone,23,32,1.6,1.6)
    elif stem == "font-x-generic":
        paper(p)
        for color,dy in (("aaa6be",1),("28205e",0)):
            p.line(color,2.6,13,36+dy,32,14+dy,32,36+dy)
            p.line(color,2,10,36+dy,18,36+dy)
            p.line(color,2,28,36+dy,36,36+dy)
            p.line(color,2,21,27+dy,32,27+dy)
    elif stem == "image":
        paper(p)
        p.box("85d2ff",10,19,27,19,INK)
        p.oval("fff09d",30,24,3,3)
        p.poly("4f986e",11,31,18,24,29,37,11,37,edge=None)
        p.poly("30625d",19,37,30,27,36,32,36,37,edge=None)
    elif stem in ("audio-x-generic","video-x-generic"):
        paper(p)
        if stem == "audio-x-generic":
            p.poly("a9affc",10,23,16,23,23,16,23,36,16,29,10,29)
            for r in (6,10):
                p.c.arc(23,26,r,-1,1)
                p.finish(None,"484681",1.6)
        else:
            p.box("b4e9fb",2,7,24,8,INK)
            for x in (4,10,16,22):
                p.box(INK,x,9,2,4)
            p.oval("e5e5f4",24,30,11,11,INK)
            p.poly("a6d8fa",24,30,20,20,25,20,edge=None)
            p.poly("a5a2ff",24,30,32,37,29,39,edge=None)
            p.oval(WHITE,24,30,3,3,INK)
    elif stem == "application-x-ms-dos-executable":
        p.box(ramp(0,4,0,40,"949eb5","414e68"),3,3,42,42)
        p.box("505a72",5,5,38,38,INK)
        for _ in range(4):
            p.poly("313b50",16,14,24,6,32,14,24,22,edge="818c9e")
            p.c.translate(48,0)
            p.c.rotate(math.pi/2)
    elif stem == "application-vnd.oasis.opendocument.chart":
        paper(p)
        for x,y,tone in ((12,15,"76a44e"),(21,26,"bc4249"),(30,19,"4f79af")):
            p.box(tone,x,y,6,38-y)
    else:
        return formats(p, stem)
    return True


def formats(p, stem):
    if stem == "application-epub+zip":
        p.box(ramp(0,2,10,43,"bbde52","739431"),6,2,36,44,INK)
        p.box("454e3c",6,2,6,44,INK)
        p.line(WHITE,2,14,6,38,6)
        p.line(WHITE,2,35,23,26,32,17,23,26,14,31,19,25,25)
    elif stem in ("application-msword","application-vnd.ms-access","application-vnd.ms-excel",
                  "application-vnd.ms-powerpoint","application-illustrator","application-javascript"):
        paper(p)
        tone = {"application-msword":"3275bb","application-vnd.ms-access":"b4423f",
                "application-vnd.ms-excel":"478236","application-vnd.ms-powerpoint":"d75525",
                "application-illustrator":"d54d14","application-javascript":"008e79"}[stem]
        p.box(tone,10,14,27,25)
        p.box(WHITE,12,15,23,1)
        if stem.endswith("msword"):
            p.line(WHITE,2.6,14,21,18,33,23,23,28,33,32,21)
        elif stem.endswith("ms-excel"):
            p.line(WHITE,2.8,17,20,30,33)
            p.line(WHITE,2.8,30,20,17,33)
        elif stem.endswith("ms-powerpoint"):
            p.line(WHITE,2.6,19,34,19,20,28,20,30,22,30,26,28,28,19,28)
        elif stem.endswith("javascript"):
            p.line(WHITE,2.1,14,31,16,33,19,33,20,31,20,20)
            p.line(WHITE,2.1,32,21,27,20,25,22,25,25,32,28,32,31,30,33,25,32)
        else:
            p.line(WHITE,2.6,15,33,21,20,27,33)
            p.line(WHITE,2.3,18,28,25,28)
            if stem.endswith("illustrator"):
                p.line(WHITE,2.5,31,26,31,33)
                p.oval(WHITE,31,21,1.5,1.5)
    elif stem == "application-x-desktop":
        paper(p)
        for i in range(8):
            p.c.save()
            p.c.translate(24,27)
            p.c.rotate(i*math.pi/4)
            p.box("5c6881",-2,-12,4,5)
            p.c.restore()
        p.oval("5c6881",24,27,9,9)
        p.oval(WHITE,24,27,4,4,INK)
    elif stem == "libreoffice-formula":
        paper(p)
        p.line(INK,2.5,10,24,14,24,18,34,22,17,36,17)
        p.line(INK,2,24,23,34,33)
        p.line(INK,2,24,33,34,23)
    elif stem == "libreoffice-database":
        paper(p,"693481")
        p.box("bf98ca",12,18,24,18,"693481")
        for i in (35,29,23,17):
            p.oval("dba8df" if i != 17 else "f7dbfc",24,i,12,4,"693481")
    elif stem == "audio-x-playlist":
        paper(p,"ae5125")
        p.line("ae5125",3,16,32,16,18,32,14,32,29)
        p.oval("ae5125",13,32,4,3)
        p.oval("ae5125",29,29,4,3)
    elif stem in ("internet-feed","application-rss+xml"):
        paper(p)
        p.oval("d46b1c",15,36,3,3)
        for r in (12,21):
            p.c.arc(12,39,r,-math.pi/2,0)
            p.finish(None,"eb7518",3)
    elif stem == "model":
        paper(p)
        p.poly("f4ad75",11,20,23,14,36,20,36,33,23,39,11,32,edge="a6502a",width=1.6)
        p.poly("ffe7c7",11,20,23,14,36,20,23,26,edge="a6502a")
        p.line("a6502a",1.5,23,26,23,39)
    elif stem == "extension":
        p.box("a6c64e",7,12,34,32,INK)
        p.oval("a6c64e",24,8,6,6,INK)
        p.box("a6c64e",20,10,8,6)
        p.oval("526835",7,27,6,6)
        p.oval("506b32",24,42,6,6)
        p.oval("d2eb6d",40,27,6,6,INK)
    elif stem == "text-x-python":
        paper(p)
        for tone in ("3671a2","f5cb46"):
            p.poly(tone,24,27,18,27,15,30,15,32,12,32,10,30,10,24,13,21,24,21,
                   24,20,17,20,17,16,20,14,28,14,31,16,31,24,29,26,24,26,edge=None)
            p.oval(WHITE,21,17,1,1)
            p.c.translate(48,54)
            p.c.rotate(math.pi)
    else:
        return False
    return True
