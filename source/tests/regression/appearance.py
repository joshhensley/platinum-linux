from input_x11 import Gdk, shot, wait, key, click
from pathlib import Path
import subprocess
from unittest.mock import patch

import sys
sys.path.insert(0,str(Path.home()/'.local/share/platinum'))
import appearance as app

# Verify the actual desktop has painted the default picture, not just its path.
root=Gdk.get_default_root_window()
for attempt in range(60):
    rgb=Gdk.pixbuf_get_from_window(root,25,150,1,1).get_pixels()[:3]
    if min(rgb)>170 and rgb[2]>rgb[0]:
        break
    wait(.2)
else:
    shot('wrong-background')
    raise AssertionError(rgb)
shot('desktop')
panel=app.Appearance()
panel.show_all()
wait(.5)
shot('initial')
assert len(panel.patterns)==6
assert app.selected(panel.accents)=='Classic'
default = app.DATA/'backgrounds/Platinum/Mac OS Background.jpg'
assert panel.picture == default and app.current(panel.style)=='5'
assert not panel.apply_button.get_sensitive()
panel.accents['Fern'].set_active(True)
assert panel.apply_button.get_sensitive()
panel.accents['Classic'].set_active(True)
assert not panel.apply_button.get_sensitive()
panel.accents['Classic'].set_active(False)
assert not panel.save_as.get_sensitive()
panel.accents['Classic'].set_active(True)
assert panel.save_as.get_sensitive()
panel.finder_mode.set_active(True)
assert panel.apply_button.get_sensitive()
panel.defaults()
assert not panel.finder_mode.get_active() and not panel.apply_button.get_sensitive()
print('PASS Apply tracks staged changes, reverting a choice and restoring defaults')
assert not (Path.home()/'.config/autostart/platinum-wallpaper.desktop').exists()
for i, name in enumerate(app.PICTURES):
    panel.bundled[name].activate()
    assert panel.picture.stem==name
    panel.save()
    assert not panel.apply_button.get_sensitive()
    wait(1)
    assert app.current(panel.wall)==str(panel.picture)
    shot('wallpaper'+str(i))
panel.defaults()
panel.save()
print('PASS three bundled wallpapers, first login and default reset',flush=True)
backup=app.STATE/'profile.json'
original=backup.read_bytes()
# Generate a local widescreen test picture, separate from managed tile files.
photo=Path.home()/'Desktop picture.png'
surface=app.cairo.ImageSurface(app.cairo.FORMAT_RGB24, 1920, 1080)
cr=app.cairo.Context(surface)
gradient=app.cairo.LinearGradient(0,0,1400,1080)
gradient.add_color_stop_rgb(0,.10,.22,.42)
gradient.add_color_stop_rgb(1,.22,.85,.82)
cr.set_source(gradient)
cr.paint()
for i in range(5):
    cr.arc(1240,660,220+i*66,0,6.29)
    cr.set_source_rgba(1,1,1,.15)
    cr.set_line_width(32)
    cr.stroke()
surface.write_to_png(str(photo))
bad = photo.with_name('Broken.png')
bad.write_text('Not a bitmap')
try:
    panel.select_picture(bad)
except ValueError:
    assert panel.picture == default
else:
    raise AssertionError('Invalid image accepted')
jpeg=photo.with_suffix('.jpg')
app.GdkPixbuf.Pixbuf.new_from_file(str(photo)).savev(str(jpeg),'jpeg',[],[])
panel.select_picture(jpeg)
assert panel.picture == jpeg
print('PASS JPEG preview and malformed PNG rejection', flush=True)
panel.select_picture(photo)
wait(.3)
assert not panel.save_as.get_sensitive() and panel.thumbnail.get_width()<=960
assert app.current(panel.wall)==str(default)
shot('picture')
panel.save()
wait(.6)
assert app.current(panel.wall)==str(photo) and app.current(panel.style)=='5'
panel.destroy()
panel=app.Appearance()
panel.show_all()
assert panel.picture==photo
panel.select_picture(jpeg)
jpeg.rename(jpeg.with_suffix('.old'))
panel.save()
assert 'Could not apply' in panel.status.get_text()
assert panel.apply_button.get_sensitive()
jpeg.with_suffix('.old').rename(jpeg)
panel.select_picture(photo)
assert not panel.apply_button.get_sensitive()
photo.rename(photo.with_suffix('.old'))
app.change({panel.wall: str(default)})
panel.accents['Fern'].set_active(True)
panel.save()
assert panel.status.get_text().startswith('Applied')
assert app.current(panel.wall) == str(default)
print('PASS an external wallpaper change survives an unrelated highlight edit')
panel.accents['Classic'].set_active(True)
photo.with_suffix('.old').rename(photo)
panel.patterns['Weave'].set_active(True)
panel.save()
wait(.5)
assert panel.picture is None and app.current(panel.style)=='2'
assert app.current(panel.wall)==str(app.tile('Weave')) and backup.read_bytes()==original
print('PASS local picture preview, fill, reopen, missing file, tile restore and backup',flush=True)
from gi.repository import GLib, Gtk
def respond(name=None,accept=True):
    def answer():
        dialog=next(w for w in Gtk.Window.list_toplevels() if isinstance(w,Gtk.Dialog) and w.get_visible())
        if name is not None:
            entry=next(w for w in dialog.get_content_area().get_children() if isinstance(w,Gtk.Entry))
            entry.set_text(name)
        dialog.response(Gtk.ResponseType.OK if accept else Gtk.ResponseType.CANCEL)
        return False
    GLib.timeout_add(110,answer)
panel.profile.set_active_id('Highland')
assert app.selected(panel.accents)=='Fern' and app.selected(panel.patterns)=='Tartan'
panel.patterns['Dunes'].set_active(True)
respond('Autumn')
panel.save_as.clicked()
assert app.profiles()=={'Autumn':['Fern','Dunes']}
assert app.PROFILE_FILE.stat().st_mode & 0o777 == 0o600
assert app.current(app.THEME)=='Platinum'
panel.destroy()
panel=app.Appearance()
panel.show_all()
panel.profile.set_active_id('Autumn')
wait(.3)
assert app.selected(panel.accents)=='Fern' and app.selected(panel.patterns)=='Dunes'
shot('profiles')
panel.apply_button.clicked()
wait(.5)
assert app.current(app.THEME)=='Platinum-Fern' and app.current(panel.wall)==str(app.tile('Dunes'))
for name in ('Autumn','../invalid','Evening'):
    respond(name)
    panel.save_as.clicked()
    assert len(app.profiles())==1
respond(accept=False)
panel.remove.clicked()
assert len(app.profiles())==1
respond()
panel.remove.clicked()
assert not app.profiles() and app.current(app.THEME)=='Platinum-Fern'
panel.defaults()
panel.apply_button.clicked()
wait(.4)
assert original==backup.read_bytes()
print('PASS presets, private save, reload, custom pair, apply, rejected duplicates and invalid names, delete cancel and delete')

for accent,pattern in zip(app.ACCENTS,app.TILES,strict=True):
    before=app.current(app.THEME),app.current(panel.wall)
    panel.accents[accent].set_active(True)
    panel.patterns[pattern].set_active(True)
    wait(.2)
    assert before==(app.current(app.THEME),app.current(panel.wall))
    panel.apply_button.clicked()
    wait(.55)
    assert panel.status.get_text().startswith('Applied'),panel.status.get_text()
    assert app.current(app.THEME)==app.theme(accent)
    assert app.current(panel.wall)==str(app.tile(pattern))
    assert app.current(panel.style)=='2'
    ok,color=panel.get_style_context().lookup_color('pt_select')
    assert ok and ''.join(f'{round(v*255):02X}' for v in (color.red,color.green,color.blue))==panel.colors[accent]
    assert original==backup.read_bytes()
    root = Gdk.get_default_root_window()
    assert panel.get_size()[0] <= root.get_width() and panel.get_size()[1] <= root.get_height()-42
    # Verify an unobscured patch of actual Xfdesktop pixels, away from icons and the panel.
    size=32
    buf=Gdk.pixbuf_get_from_window(root,32,64,size,size)
    raw=buf.get_pixels()
    observed={raw[i:i+3] for y in range(buf.get_height())
              for i in range(y*buf.get_rowstride(),y*buf.get_rowstride()+buf.get_width()*buf.get_n_channels(),buf.get_n_channels())}
    source=panel.tiles[pattern]
    pixels=bytes(source.get_data())
    expected={pixels[i:i+3][::-1] for i in range(0,len(pixels),4)}
    assert expected <= observed,(pattern,observed)
    shot(accent)
    print('PASS',accent,pattern,color.to_string(),flush=True)
panel.defaults()
panel.apply_button.clicked()
wait()
assert app.current(app.THEME)=='Platinum'
assert app.current(panel.wall)==str(default)
# Simulate a failed second write after changing the live GTK theme.
real=app.channel
def fail_once(key,*args):
    if key==panel.wall and '-s' in args:
        raise OSError('test failure')
    return real(key,*args)
panel.accents['Fern'].set_active(True)
panel.patterns['Slate'].set_active(True)
with patch.object(app,'channel',fail_once):
    panel.apply_button.clicked()
assert 'test failure' in panel.status.get_text()
assert app.current(app.THEME)=='Platinum' and app.current(panel.wall)==str(default)
print('PASS rollback after simulated second write failure')
key('Escape')
assert not panel.get_visible()
wait()
assert app.current(app.THEME)=='Platinum'
assert 'Theme parsing error' not in Path('/tmp/session.log').read_text()
print('PASS defaults, close without apply and original backup')

from gi.repository import Gio


def wait_for_appearance():
    # Font and wallpaper loading can take over a second on a cold session.
    for _ in range(50):
        wait(.1)
        window = Gdk.Screen.get_default().get_active_window()
        if window and 'Platinum Appearance' in query_window_title(window):
            return
    raise AssertionError('Platinum Appearance did not become active')


def query_window_title(window):
    return subprocess.check_output(['xprop', '-id', str(window.get_xid()), '_NET_WM_NAME'], text=True)


launcher=Gio.DesktopAppInfo.new('platinum-appearance.desktop')
assert launcher and launcher.launch([],None)
wait_for_appearance()
key('Escape')
print('PASS installed settings launcher and Escape')
scale=Gdk.get_default_root_window().get_scale_factor()
click(10*scale,9*scale)
shot('menu')
key('End')
key('Up')
key('Return')
wait_for_appearance()
key('Escape')
print('PASS Platinum launcher menu')
