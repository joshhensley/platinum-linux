"""Keyboard navigation and GTK accessible names in an isolated Xfce login."""
from pathlib import Path
import subprocess
import sys
from input_x11 import Gtk, key, shot, wait

sys.path.insert(0, '/repo')
import setup
sys.path.insert(0, str(Path.home()/'.local/share/platinum'))
import appearance as app


def reach(win, target):
    for _ in range(42):
        focused = win.get_focus()
        if focused and (focused == target or focused.is_ancestor(target)):
            return
        key('Tab')
    raise AssertionError(f'Unreachable {target}, focus {win.get_focus()}')


def page(win, tabs, index):
    reach(win, tabs)
    for _ in range(tabs.get_n_pages()):
        if tabs.get_current_page() == index:
            return
        key('Control_L','Page_Down')
    raise AssertionError(f'Cannot switch to {index}')


ui = setup.launch()
wait(.5)
missing = []
for title, widget in [('Highlight',ui.accent),('Wallpaper',ui.pattern),('Display',ui.monitor),
                      ('Scale',ui.scale),('Session pack',ui.media)]:
    name = widget.get_accessible().get_name()
    print('ATK', title, repr(name), flush=True)
    if name != title:
        missing.append(title)
page(ui.win, ui.pages, 1)
reach(ui.win, ui.monitor)
shot('display-focus')
page(ui.win, ui.pages, 2)
reach(ui.win, ui.buttons['Status'])
shot('status-focus')
key('space')
text = lambda: ui.status.get_text(*ui.status.get_bounds(), True)
assert 'Installed:' in text(), text()
reach(ui.win, ui.buttons['Restore'])
key('space')
assert 'Log out' in text(), text()
print('PASS Setup and Recovery keyboard status and active-session restore guard',flush=True)
key('Alt_L','F4')
wait()
panel = app.Appearance()
panel.show_all()
wait(.4)
page(panel, panel.tabs, 1)
reach(panel, panel.font)
assert panel.font.get_accessible().get_name() == 'Typography preset'
key('End')
assert panel.font.get_active_id() == 'Large Text'
reach(panel, panel.apply_button)
shot('apply-focus')
key('space')
wait(.6)
assert app.current(app.BODY) == app.FONT_PRESETS['Large Text'][0]
shot('large-text')
key('Escape')
assert not panel.get_visible()
print('PASS Appearance keyboard large text, Apply and Escape',flush=True)
folder = Path.home()/'Café'
folder.mkdir()
for name in ('Résumé.txt','München.txt','São Paulo.txt','Ångström.txt'):
    (folder/name).write_text(name)
subprocess.run(['thunar',str(folder)],check=True,timeout=8)
wait(2)
shot('accented')
if missing:
    raise AssertionError(f'Missing accessible names: {missing}')
