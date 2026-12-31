"""Query Setup and Appearance from an external AT-SPI client on isolated X11."""
import os
from pathlib import Path
import subprocess
import sys
import time

if Path('/proc/1/comm').read_text().strip() != 'bwrap' or Path.home()!=Path('/home/test'):
    raise SystemExit('Run through tests/xfce/preview only')
os.environ.pop('NO_AT_BRIDGE',None)
# The isolated login has no system journal for dbus-broker.
subprocess.run(['dbus-update-activation-environment','ATSPI_DBUS_IMPLEMENTATION=dbus-daemon'],check=True)
import gi
gi.require_version('Atspi','2.0')
from gi.repository import Atspi
Atspi.init()


def tree(node, depth=0):
    yield node
    if depth < 12:
        for index in range(node.get_child_count()):
            child=node.get_child_at_index(index)
            if child:
                yield from tree(child,depth+1)


def controls(pid):
    desktop = Atspi.get_desktop(0)
    for index in range(desktop.get_child_count()):
        app = desktop.get_child_at_index(index)
        if app and app.get_process_id() == pid:
            app.clear_cache()
            return {item.get_name(): item for item in tree(app)}
    return {}


if len(sys.argv) == 2:
    button = controls(int(sys.argv[1]))['Save As…']
    assert button.do_action(0)
    print('PASS Save As action returned',flush=True)
    sys.exit()


for file, expected in [
    ('/repo/setup.py', {'Highlight','Wallpaper','Scale','Display','Session pack',
                        'Dependency checks','Setup status','Restore','Recover'}),
    (str(Path.home()/'.local/share/platinum/appearance.py'),
     {'Appearance profile','Typography preset','Apply','Save As…'})]:
    proc=subprocess.Popen([sys.executable,file])
    action = None
    try:
        for attempt in range(30):
            if proc.poll() is not None:
                raise RuntimeError("Window quit early")
            time.sleep(.25)
            items = controls(proc.pid)
            if expected <= items.keys():
                break
        else:
            raise AssertionError(f'Missing AT-SPI names {expected-items.keys()}')
        print('PASS AT-SPI',Path(file).name,sorted(expected),flush=True)
        if 'Save As…' in expected:
            from input_x11 import key
            for mode in ('keyboard', 'direct action'):
                if mode == 'keyboard':
                    assert items['Save As…'].grab_focus()
                    key('space')
                else:
                    # GTK can hold the caller while its modal loop is running.
                    action = subprocess.Popen([sys.executable, __file__, str(proc.pid)])
                for _ in range(30):
                    time.sleep(.2)
                    dialog = controls(proc.pid)
                    if {'Profile name','Cancel','Save'} <= dialog.keys():
                        break
                else:
                    raise AssertionError('Missing profile dialog controls')
                entry = dialog['Profile name']
                assert entry.get_state_set().contains(Atspi.StateType.EDITABLE)
                if mode == 'keyboard':
                    key('Escape')
                else:
                    print('Profile dialog visible via AT-SPI',flush=True)
                    assert dialog['Cancel'].do_action(0)
                    assert action.wait(timeout=5) == 0
                for _ in range(20):
                    time.sleep(.1)
                    items = controls(proc.pid)
                    if 'Save As…' in items and 'Profile name' not in items:
                        break
                else:
                    raise AssertionError('Profile dialog did not dismiss')
                print('PASS AT-SPI Save As, editable Profile name and Cancel via', mode, flush=True)
    finally:
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=5)
        if action and action.poll() is None:
            action.terminate()
            action.wait(timeout=5)
