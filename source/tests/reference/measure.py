"""Read native guest PNGs with ImageMagick and emit reproducible pixel measurements."""
from pathlib import Path
from itertools import groupby
from subprocess import check_output
from sys import argv

def load(name):
    path = Path(argv[1]) / (name + ".png")
    data = check_output(["magick", str(path), "-depth", "8", "rgb:-"])
    if check_output(["magick", "identify", "-format", "%wx%h", str(path)]) != b"640x480":
        raise ValueError(f"Expected native 640x480 guest pixels in {path}")
    print(f"\n[{name}]")
    def pixel(x,y):
        offset = 3 * (640*y+x)
        return data[offset:offset+3].hex()
    return pixel

def scan(label,x,y,n,vertical=True):
    values = (pixel(x,y+i) if vertical else pixel(x+i,y) for i in range(n))
    runs = [f"{color}×{len(list(group))}" for color, group in groupby(values)]
    print(label, (x,y), 'down' if vertical else 'right', *runs)

def ink(label,x,y,w,h,color='000000'):
    xs,ys = zip(*[(i,j) for j in range(y,y+h) for i in range(x,x+w) if pixel(i,j)==color])
    print(label, color, (min(xs),min(ys)), max(xs)-min(xs)+1, max(ys)-min(ys)+1)

for name in ["overlap","old2"]:
    pixel = load(name)
    scan("parent",22,54,7,False)
    scan("bar",330,0,21)
    scan("frame",97,51,61)
    scan("close",40,72,20,False)
    scan("right",390,72,38,False)
    scan("scroll",412,111,31)
    scan("track",404,157,24,False)
    ink("File",43,3,27,14)
    ink("Developer",209,72,69,15)
    ink("ADB Parser",71,148,60,13)
    ink("Infinite HD",194,56,68,13,"777777")
pixel = load("open")
scan("left",34,23,11,False)
scan("highlight",42,0,38)
scan("separator",145,99,9)
scan("right",205,42,12,False)
scan("bottom",195,306,9)
ink("Open",52,38,90,13)
ink("Print",54,52,85,16,"777777")
pixel = load("setup")
scan("alert",149,63,132)
scan("button",442,151,35)
scan("left",428,165,12,False)
scan("right",488,165,21,False)
ink("OK",450,161,30,15)
for y in [98,114,130]:
    ink("message",210,y,289,16)
pixel = load("unshade")
scan("restored frame",97,51,61)
pixel = load("shade")
scan("shaded",110,84,12)
for name in ["main","collapsed","restored"]:
    pixel = load(name)
    scan("strip",2,453,27)
    scan("tip",0 if name=="collapsed" else 160,468,21 if name=="collapsed" else 24,False)
