"""Exercise the reversible profile and a real Thunar window in tests/xfce/preview."""
from pathlib import Path
import subprocess as sp
import sys

from input_x11 import key, shot, wait
import gi

gi.require_version('Wnck', '3.0')
from gi.repository import GLib, Wnck

sys.path.insert(0, '/repo/payload/platinum')
import finder

queries = ['xfconf-query', '-c', 'thunar', '-p']
def query(prop, *args):
    return sp.check_output(queries + [prop, *args], text=True, timeout=5).strip()


def open_folder(folder):
    sp.Popen(['thunar', str(folder)])
    wait(2)
    screen.force_update()
    window = screen.get_active_window()
    assert window
    return window.get_name()


print(sp.check_output(['thunar', '--version'], text=True).splitlines()[0], flush=True)
settings = finder.profile()
modern = '/misc-window-title-style' in settings
suffix = '' if modern else ' - Thunar'
original_pane = 'THUNAR_SIDEPANE_TYPE_SHORTCUTS' if modern else 'ThunarShortcutsPane'
screen = Wnck.Screen.get_default()
folder = Path.home()/'Folder Test'
folder.mkdir()
(folder/'Orchard.txt').touch()
sp.run(['thunar', '--quit'], timeout=5, check=True)
query('/last-location-bar', '-n', '-t', 'string', '-s', 'ThunarLocationEntry')
query('/last-view', '-n', '-t', 'string', '-s', 'ThunarDetailsView')
query('/last-side-pane', '-n', '-t', 'string', '-s', original_pane)
if modern:
    query('/misc-window-title-style', '-n', '-t', 'string', '-s',
          'THUNAR_WINDOW_TITLE_STYLE_FOLDER_NAME_WITH_THUNAR_SUFFIX')

assert not finder.enabled()
assert open_folder(folder).endswith('Thunar')
shot('before')
sp.run(['thunar', '--quit'], timeout=5, check=True)
wait(1)
before = {key: finder._get(key) for key in settings}

# Fail one write and verify that both existing and absent values roll back.
write = finder._write
def fail(prop, value):
    if prop == '/last-location-bar' and value == GLib.Variant('s', 'void'):
        raise OSError('simulated failure')
    write(prop, value)


finder._write = fail
try:
    finder.set_enabled(True)
except OSError as exc:
    assert str(exc) == 'simulated failure'
else:
    raise AssertionError('Expected a write failure')
finally:
    finder._write = write
assert not finder.enabled()
assert before == {key: finder._get(key) for key in settings}
print('PASS rollback after a partial update', flush=True)

finder.set_enabled(True)
assert finder.enabled() and finder.RECEIPT.stat().st_mode & 0o777 == 0o600
for prop, (kind, value) in settings.items():
    assert finder._get(prop) == GLib.Variant(kind, value), prop
assert open_folder(folder) == 'Folder Test' + suffix
shot('classic')
key('Control_L', 'l')
wait(.4)
shot('location')
for symbol in ('slash', 't', 'm', 'p', 'Return'):
    key(symbol)
wait(.5)
screen.force_update()
assert screen.get_active_window().get_name() == 'tmp' + suffix
key('Alt_L', 'f')
wait(.3)
shot('local-menu')
key('Escape')
sp.run(['thunar', '--quit'], timeout=5, check=True)
wait(1)
print('PASS actual Thunar with folder title, local menu and Ctrl+L address entry', flush=True)

# Keep independently changed settings and restore the rest.
query('/last-view', '-s', 'ThunarCompactView')
finder.set_enabled(False)
assert not finder.enabled()
assert query('/last-view') == 'ThunarCompactView'
assert query('/last-location-bar') == 'ThunarLocationEntry'
assert query('/last-side-pane') == original_pane
assert open_folder(folder).endswith('Thunar')
shot('restored')
print('PASS original preferences restored and manual view change preserved', flush=True)

# A power loss after one write leaves a receipt used by the next operation.
before = {key: finder._get(key) for key in settings}
finder._save({'phase': 'applying', 'before': {k: v.print_(True) if v is not None else None
                                              for k, v in before.items()}})
write('/last-view', GLib.Variant('s', 'ThunarIconView'))
finder.set_enabled(False)
assert not finder.enabled()
assert before == {key: finder._get(key) for key in settings}
print('PASS interrupted profile restored on retry', flush=True)
