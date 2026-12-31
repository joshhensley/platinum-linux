"""Confirm the actual Xfce session reloads and restores a conflicting launcher ID."""
import json
from pathlib import Path
import subprocess
import sys
import time

assert Path('/run/.containerenv').exists() and Path.home() == Path('/home/test')
sys.path.insert(0, '/usr/share/platinum')
import native
from native import panels, appearance, Gtk, Gdk

step = int(sys.argv[1])
assert panels.running()
values = panels.current(native.call)
settings = Gtk.Settings.get_default()
original = Path('original.json')
personal = panels.FOLDER/'launcher-25/personal.desktop'
if step in (1, 3):
    assert values['/panels'].unpack() == [1]
    assert values['/panels/panel-1/size'].unpack() == 39
    assert values['/plugins/plugin-25/items'].unpack() == ['personal.desktop']
    assert personal.read_bytes() == Path('saved.desktop').read_bytes()
    assert not panels.SAVE.exists() and not native.SAVE.exists()
    style = [settings.props.gtk_theme_name, settings.props.gtk_icon_theme_name,
             settings.props.gtk_font_name]
    if step == 1:
        original.write_text(json.dumps(style))
        native.update('classic')
        assert panels.running()
        print('PASS first login replaced a customized launcher panel')
    else:
        assert style == json.loads(original.read_text()), style
        print('PASS third login restored theme, icons, fonts, 39 px panel and personal launcher')
else:
    assert values['/panels'].unpack() == [1,2]
    assert values['/plugins/plugin-1'].unpack() == 'applicationsmenu'
    assert settings.props.gtk_theme_name == settings.props.gtk_icon_theme_name == 'Platinum'
    assert not personal.exists()
    root = Gdk.get_default_root_window()
    for _ in range(40):
        rgb = Gdk.pixbuf_get_from_window(root,25,150,1,1).get_pixels()[:3]
        if min(rgb)>170 and rgb[2]>rgb[0]:
            break
        time.sleep(.2)
    else:
        raise AssertionError(('Missing Mac OS Background', rgb))
    for _ in range(2):
        subprocess.run([sys.executable, panels.HERE/'strip-toggle.py'], check=True)
    print('PASS second login loaded classic panels, wallpaper and folding Control Strip')
    native.update('restore')
    assert panels.running()
