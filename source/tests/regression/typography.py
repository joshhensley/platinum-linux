"""Exercise the installed preferences window under tests/xfce/preview."""
import json
from pathlib import Path
import sys
from input_x11 import Gdk, key, move, shot, wait

sys.path.insert(0, str(Path.home()/'.local/share/platinum'))
import appearance as app

panel = app.Appearance()
panel.show_all()
wait(.4)
backup = app.STATE/'profile.json'
original = backup.read_bytes()
root = Gdk.get_default_root_window()
scale = root.get_scale_factor()
move(24*scale, 260*scale)  # Keep hover tooltips off the previews.
assert panel.tabs.get_n_pages() == 4
panel.tabs.set_current_page(3)
wait(.2)
assert len(panel.symbols)==19
for path, button in panel.symbols.items():
    computer = path.endswith('/mark.svg')
    icon = button.get_image() if computer else button.get_child()
    size = 16 if computer else 32
    assert icon.get_mapped() and icon.get_preferred_width()[1] == icon.get_preferred_height()[1] == size, path
    surface = icon.props.surface
    assert surface.get_device_scale() == (scale, scale), path
    assert surface.get_width() == surface.get_height() == size * scale, path
print(f'PASS 19 menu previews at {scale}× display density with fixed logical sizes')
shot('menu-symbols')
# Collect the actual applicationsmenu button after each change. The strip uses
# the same order as the picker, with the computer in the final slot.
strip = app.GdkPixbuf.Pixbuf.new(app.GdkPixbuf.Colorspace.RGB, False, 8,
                                 len(panel.symbols)*18*scale, 20*scale)
for i, (path, button) in enumerate(panel.symbols.items()):
    button.set_active(True)
    panel.save()
    expected = Path(path)
    if scale > 1 and expected.name.startswith('apple-'):
        expected = expected.parent/'hires'/expected.name
    assert app.current(app.MENU_ICON)==str(expected), panel.status.get_text()
    wait(.35)
    icon = Gdk.pixbuf_get_from_window(root, 0, 0, 18, 20)
    icon.copy_area(0, 0, 18*scale, 20*scale, strip, i*18*scale, 0)
    if path.endswith(('apple-color.svg','apple-black.svg')):
        shot(Path(path).stem)
        reopened = app.Appearance()
        assert reopened.symbols[path].get_active() and reopened.menu_choice is None
        reopened.destroy()
strip.savev('/out/menu-panel.png', 'png', [], [])
print('PASS all 18 symbol variants and original computer via live Xfce panel')

# A saved Apple selection from the other display density can be refreshed
# without temporarily choosing another symbol or touching unrelated settings.
apple = app.DATA/'platinum/menu/apple-color.svg'
detailed = apple.parent/'hires'/apple.name
other, target = (detailed, apple) if scale == 1 else (apple, detailed)
app.change({app.MENU_ICON: str(other)})
reopened = app.Appearance()
selected = reopened.symbols[str(apple)]
assert selected.get_active() and not reopened.apply_button.get_sensitive()
assert app.current(app.MENU_ICON) == str(other)
selected.clicked()
assert reopened.apply_button.get_sensitive()
reopened.save()
assert app.current(app.MENU_ICON) == str(target)
reopened.symbols[str(app.DATA/'platinum/mark.svg')].set_active(True)
reopened.save()
reopened.destroy()
assert app.current(app.MENU_ICON) == panel.menu_start
print('PASS saved Apple selection, density refresh and computer restore')

panel.tabs.set_current_page(1)
assert panel.rendering.get_active_id() == 'Classic'
for mode in ('Smooth', 'Classic'):
    panel.rendering.set_active_id(mode)
    assert panel.apply_button.get_sensitive()
    panel.save()
    assert app.rendering() == mode, panel.status.get_text()
    assert original == backup.read_bytes()
print('PASS Classic and Smooth rendering without replacing the restore snapshot')
shot('rendering')
panel.font.grab_focus()
wait(.2)
key('End')
assert panel.font.get_active_id() == 'Large Text'
assert app.current(app.BODY) == app.FONT_PRESETS['Platinum'][0]
shot('font-preview')
panel.apply_button.grab_focus()
key('space')
wait(.4)
assert app.current(app.BODY) == app.FONT_PRESETS['Large Text'][0], panel.status.get_text()
assert panel.get_size()[0] <= root.get_width() and panel.get_size()[1] <= root.get_height()-42, panel.get_size()
shot('large')
print('PASS keyboard selection, live apply and large-text geometry', panel.get_size(), flush=True)
for name, (body,title,size) in app.FONT_PRESETS.items():
    panel.font.set_active_id(name)
    panel.save()
    wait(.4)
    assert app.current(app.BODY)==body and app.current(app.TITLE)==title, panel.status.get_text()
    assert float(app.current(app.LABEL_SIZE))==float(size)
    assert original == backup.read_bytes()
    print('PASS',name,body,title,size,flush=True)
panel.destroy()
panel=app.Appearance()
panel.show_all()
wait(.2)
assert panel.font.get_active_id()=='Large Text'
panel.tabs.set_current_page(2)
data=['Lagoon','Quantum Foam','Chicago']
panel.saved=app.store_profile('Autumn',data)
panel.list_profiles('Autumn')
assert panel.picture.stem=='Quantum Foam' and panel.font.get_active_id()=='Chicago'
assert panel.export_button.get_sensitive()
wait(.3)
shot('profiles-transfer')
path=Path.home()/'Autumn.json'
app.export_profile(path,'Autumn',data)
assert path.stat().st_mode & 0o777 == 0o600
try:
    app.export_profile(path,'Autumn',data)
    raise AssertionError('Overwrote file')
except FileExistsError:
    pass
app.store_profile('Autumn',None,data)
name,items=app.import_profile(path)
assert items == {name:data} and name=='Autumn'
assert app.current(app.BODY)==app.FONT_PRESETS['Large Text'][0]
prior=app.PROFILE_FILE.read_bytes()
bad=Path.home()/'bad.json'
for value in (path.read_bytes(), b'X'*4097, b'invalid', b'[]', b'{"name":"X"}',
              *[json.dumps(dict(format='Platinum-1',name='Test',choice=value)).encode()
                for value in [['Fern','../picture'],['Classic','Weave','Not a font'],[None,None],[]]]):
    bad.write_bytes(value)
    try:
        app.import_profile(bad)
        raise AssertionError(value)
    except ValueError:
        assert app.PROFILE_FILE.read_bytes()==prior
print('PASS JSON import/export, duplicate, oversized and invalid file rejection',flush=True)
panel.defaults()
panel.save()
wait(.4)
assert app.current(app.BODY)==app.FONT_PRESETS['Platinum'][0]
assert app.current(app.THEME)=='Platinum'
assert app.current(panel.wall).endswith('/Mac OS Background.jpg')
assert app.PROFILE_FILE.read_bytes()==prior and backup.read_bytes()==original
key('Escape')
assert not panel.get_visible()
print('PASS defaults, preserved saved profiles and Escape')
