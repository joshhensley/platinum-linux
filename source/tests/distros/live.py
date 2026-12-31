import os
import time
from pathlib import Path
import subprocess as sp
import sys
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk
assert Path.home()==Path('/home/test') and os.environ.get('PLATINUM_TEST')=='1'
sys.path.insert(0,'/repo')
import setup
for name in ('xfdesktop','xfwm4','xfce4-panel','xfsettingsd'):
    assert name in [f.read_text().strip() for f in Path('/proc').glob('[0-9]*/comm') if f.exists()],name
assert Gtk.Settings.get_default().get_property('gtk-theme-name')=='Platinum-Fern'
assert Gtk.Settings.get_default().get_property('gtk-icon-theme-name')=='Platinum'
root=Gdk.get_default_root_window()
prefix='/backdrop/screen0/monitorscreen/workspace0/'
for attempt in range(80):
    rgb=Gdk.pixbuf_get_from_window(root,25,150,1,1).get_pixels()[:3]
    if min(rgb)>170 and rgb[2]>rgb[0] and not (Path.home()/'.config/autostart/platinum-wallpaper.desktop').exists():
        break
    time.sleep(.2)
else:
    Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height()).savev("/out/failed.png","png",[],[])
    sp.run(['xfconf-query','-c','xfce4-desktop','-lv'])
    print(Path('/tmp/session.log').read_text()[-2500:])
    raise AssertionError(('Default picture not visible or startup entry still present',rgb))
wall=sp.check_output(['xfconf-query','-c','xfce4-desktop','-p',prefix+'last-image'],text=True).strip()
assert wall.endswith('/Mac OS Background.jpg'),wall
assert not (Path.home()/'.config/autostart/platinum-wallpaper.desktop').exists()
print('PASS Mac OS Background on primary display and no pending startup entry')
assert any(w.get_height()==20 for w in Gdk.Screen.get_default().get_window_stack())
Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height()).savev('/out/desktop.png','png',[],[])
ui=setup.launch()
ui.run('Restore')
assert 'Log out' in ui.status.get_text(*ui.status.get_bounds(),True)
ui.win.destroy()
assert 'Theme parsing error' not in Path('/tmp/session.log').read_text()
print('PASS live Xfce processes, 20 px panel, GTK and icon themes, active restore guard')
