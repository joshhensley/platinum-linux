"""Capture the integrated desktop after the top bar and strip tests."""
from pathlib import Path
import subprocess
import sys
from input_x11 import Gdk, click, drag, key, move, shot, wait
sys.path.insert(0, '/repo/tests/desktop')
from profile import finder, settings

settings['thunar']['/last-window-width']=('int','458')
settings['thunar']['/last-window-height']=('int','235')
disk=Path.home()/'Studio'
disk.mkdir()
for folder in ['Applications','Documents','Library','Pictures','Projects','Utilities','Web Pages']:
    (disk/folder).mkdir()
projects=disk/'Projects'
for folder in ['Archive','Artwork','Notes','Samples']:
    (projects/folder).mkdir()
for name in ['Catalog.txt','Ideas.txt','Palette.txt','Read Me.txt']:
    (projects/name).write_text('Test document')
def open_folder(path,x,y):
    subprocess.Popen(['thunar',str(path)])
    wait(1)
    active=Gdk.Screen.get_default().get_active_window()
    _,left,top=active.get_origin()
    drag((left+176,top-11),(x+176,y))
    wait(.35)
    return active.get_origin()[1:]

with finder():
    wait(.7)
    subprocess.run(['xfdesktop','--arrange'],check=True)
    x,y=open_folder(disk,72,83)
    click(x+40,y+139)
    x,y=open_folder(projects,348,235)
    click(x+120,y+69)
    move(10,599)
    wait(1)
    shot('desktop')
    click(10,9)
    shot('menu')
    key('Escape')
