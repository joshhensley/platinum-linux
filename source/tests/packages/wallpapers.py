"""Run only in the disposable package session with Xvfb and a private bus."""
from pathlib import Path
import sys

if Path.home() != Path('/home/test') or not (Path('/run/.containerenv').exists() or Path('/proc/1/comm').read_text().strip() == 'bwrap'):
    raise SystemExit('Use a disposable package session')
sys.path.insert(0, '/usr/share/platinum')
import native
from native import core, GLib, Gio

root = Path('/usr/share/backgrounds')
expected = {n+'.jpg' for n in core.PICTURES} | {n+'.png' for n in core.TILES}
folder = Gio.File.new_for_path(str(root/'xfce'))
images = folder.enumerate_children('standard::name,standard::content-type', Gio.FileQueryInfoFlags.NONE, None)
visible = {item.get_name() for item in images if item.get_content_type().startswith('image/')}
for name in expected:
    assert 'Platinum - '+name in visible, name
    assert (root/'xfce'/('Platinum - '+name)).samefile(root/'Platinum'/name)
channel = 'xfce4-desktop'
prefix = '/backdrop/screen0/monitorscreen/workspace0/'
before = {prefix+'last-image': ('s','/tmp/previous.jpg'),
          prefix+'backdrop-cycle-enable': ('b', True),
          '/backdrop/single-workspace-number': ('i', 2)}
for key, (kind,value) in before.items():
    native.call('SetProperty','(ssv)',channel,key,GLib.Variant(kind,value))
native.update('apply')
assert native.capture(channel,prefix+'last-image') == "'/usr/share/backgrounds/Platinum/Mac OS Background.jpg'"
assert native.capture(channel,prefix+'backdrop-cycle-enable') == 'false'
assert native.capture(channel,'/backdrop/single-workspace-number') == '0'
native.update('restore')
for key,(kind,value) in before.items():
    assert native.capture(channel,key) == GLib.Variant(kind,value).print_(True)
print('PASS nine picker images, default Mac OS Background and restored slideshow and workspace')
