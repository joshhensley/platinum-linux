"""Drive the installed native launcher through AT-SPI and isolated keyboard events."""
from pathlib import Path
import subprocess
import sys
import time

if Path.home() != Path('/home/test') or Path('/proc/1/comm').read_text().strip() != 'bwrap':
    raise SystemExit('Use tests/packages/arch')
sys.path.insert(0, '/checks-input')
from input_x11 import key
import gi
gi.require_version('Atspi', '2.0')
from gi.repository import Atspi

Atspi.init()


def nodes(root):
    yield root
    for i in range(root.get_child_count()):
        child = root.get_child_at_index(i)
        if child:
            yield from nodes(child)


def buttons(proc, expected):
    desktop = Atspi.get_desktop(0)
    for _ in range(40):
        time.sleep(.15)
        assert proc.poll() is None, 'Platinum exited early'
        for i in range(desktop.get_child_count()):
            app = desktop.get_child_at_index(i)
            if app and app.get_process_id() == proc.pid:
                app.clear_cache()
                found = {n.get_name(): n for n in nodes(app)
                         if n.get_role() in (Atspi.Role.PUSH_BUTTON, Atspi.Role.CHECK_BOX)}
                if expected <= found.keys():
                    return found
    raise AssertionError(f'Missing buttons {expected}')


def exercise(steps):
    proc = subprocess.Popen(['platinum'])
    try:
        for expected, label in steps:
            items = buttons(proc, expected)
            for _ in range(10):
                if items[label].get_state_set().contains(Atspi.StateType.FOCUSED):
                    break
                key('Tab')
            else:
                raise AssertionError(f'No keyboard focus on {label}')
            key('space')
            print('PASS AT-SPI button and keyboard activation', label, flush=True)
        assert proc.wait(timeout=5) == 0
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)


def theme():
    return subprocess.check_output(['xfconf-query','-c','xsettings','-p','/Net/ThemeName'],text=True).strip()


wm = subprocess.Popen(['xfwm4', '--compositor=off'])
try:
    time.sleep(1)
    original = theme()
    option = 'Include classic menu and Control Strip'
    start = {'Cancel','Apply Platinum',option}
    active = {'Customize…','Restore Previous Settings','Done'}
    exercise([(start, 'Cancel')])
    assert theme() == original
    exercise([(start, 'Apply Platinum'), (active, 'Done')])
    assert theme() == 'Platinum'
    exercise([(active, 'Restore Previous Settings'), ({'Done'}, 'Done')])
    assert theme() == original
    print('PASS original theme restored through packaged launcher')
    # Reuse the customized Xfce profile created by layout.py in the first bus.
    subprocess.Popen(['xfce4-panel'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    classic = active | {'Restore My Panels'}
    regular = active | {'Classic Desktop…'}
    exercise([(start,option),(start,'Apply Platinum'),(classic,'Done')])
    exercise([(classic,'Restore My Panels'),(regular,'Done')])
    assert theme() == 'Platinum'
    exercise([(regular,'Classic Desktop…'),({'Cancel','Switch Layout'},'Switch Layout'),
              (classic,'Restore Previous Settings'),({'Done'},'Done')])
    assert theme() == original
    # Wait for the replacement panel to release the display before stopping Xfwm.
    sys.path.insert(0, '/usr/share/platinum')
    import panels
    panels.switch(False)
    print('PASS keyboard classic layout, panel-only undo and full restore')
finally:
    wm.terminate()
    wm.wait(timeout=15)
