"""Draw a compact Finder-style gallery from the actual installed PNGs."""
import sys
import argparse
from pathlib import Path
import cairo
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.icons import THEME, ROOT

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=Path, default=ROOT/"docs/evidence"/("v"+(ROOT/"VERSION").read_text().strip())/"icons.png")
target = parser.parse_args().output

rows = [
 ('Places','user-home folder folder-documents folder-download folder-pictures folder-music folder-remote user-trash-full'),
 ('Control Panels','org.xfce.settings.appearance org.xfce.settings.display org.xfce.settings.keyboard org.xfce.settings.mouse org.xfce.panel org.xfce.workspaces org.xfce.session org.xfce.settings.accessibility'),
 ('Applications','org.xfce.thunar utilities-terminal accessories-calculator accessories-text-editor firefox internet-mail libreoffice-writer gimp'),
 ('Documents','text-x-generic image-x-generic audio-x-generic video-x-generic application-pdf font-x-generic package-x-generic x-office-spreadsheet'),
 ('Devices','drive-harddisk media-floppy media-optical drive-removable-media camera-photo phone scanner video-display'),
 ('Toolbar','go-previous go-next go-up folder-new document-save edit-cut edit-copy edit-paste'),
 ('48 px artwork','user-home folder-videos user-trash-full image-jpeg text-x-generic audio-mpeg application-pdf application-zip')]
height = 56 + len(rows)*80
surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 880, height)
c = cairo.Context(surface)
def box(x,y,w,h,g):
    c.set_source_rgb(g,g,g)
    c.rectangle(x,y,w,h)
    c.fill()
def text(x,y,label,size):
    c.set_source_rgb(.08,.08,.08)
    c.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    c.move_to(x,y)
    c.show_text(label)
box(0,0,880,height,.08)
box(2,2,876,height-4,.8)
for y in range(9,34,4):
    box(14,y,852,2,.55)
    box(14,y+2,852,1,1)
box(337,5,206,32,.8)
text(357,27,'Platinum  •  Icons',17)
box(10,42,860,height-52,.15)
for i,(label,names) in enumerate(rows):
    y = 44+i*80
    box(12,y,856,80,1 if i%2==0 else .95)
    text(27,y+45,label,15)
    for col,name in enumerate(names.split()):
        folder = '24x24@2' if i>=5 else '32x32@2'
        icon = cairo.ImageSurface.create_from_png(str(THEME/folder/(name+'.png')))
        c.set_source_surface(icon,217+col*82-icon.get_width()//2,y+40-icon.get_height()//2)
        c.paint()
target.parent.mkdir(parents=True, exist_ok=True)
surface.write_to_png(str(target))
