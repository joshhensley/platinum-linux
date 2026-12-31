"""Exercise the optional menu mirror in tests/xfce/preview with disposable profiles."""
import os
import subprocess as sp
from pathlib import Path

from input_x11 import click, key, shot, wait
import gi

gi.require_version('Atspi', '2.0')
gi.require_version('Wnck', '3.0')
from gi.repository import Atspi, Wnck

os.environ.pop('NO_AT_BRIDGE', None)
sp.run(['dbus-update-activation-environment', 'ATSPI_DBUS_IMPLEMENTATION=dbus-daemon'], check=True)
Atspi.init()
Atspi.set_timeout(500, 1000)
screen = Wnck.Screen.get_default()
record = Path('/out/compat.txt')
record.write_text('')


def log(*args):
    with record.open('a') as f:
        print(*args, file=f)


def active():
    screen.force_update()
    return screen.get_active_window()


def labels(pid):
    """Report only top level accessible menu bar labels from our own mirror."""
    desktop = Atspi.get_desktop(0)
    for index in range(desktop.get_child_count()):
        app = desktop.get_child_at_index(index)
        if app and app.get_process_id() == pid:
            queue = [app]
            while queue:
                node = queue.pop(0)
                children = [node.get_child_at_index(i) for i in range(node.get_child_count())]
                if node.get_role() == Atspi.Role.MENU_BAR:
                    return [child.get_name() for child in children if child]
                queue.extend(child for child in children if child)
    return []


def capture(name):
    wait(.6)
    win = active()
    if not win:
        raise RuntimeError(name)
    menus = labels(bar.pid)
    if not menus or 'Special' in menus:
        raise RuntimeError((name, 'missing or stale panel menus', menus))
    log(name, win.get_class_group_name(), win.get_name(), 'mirror', menus)
    shot(name)


def start(name, argv, token):
    p = sp.Popen(argv)
    for _ in range(32):
        wait(.4)
        win = active()
        if win and token.lower() in (win.get_class_group_name()+' '+win.get_name()).lower():
            break
        if win and 'keyring' in win.get_name().lower():
            key('Escape')
    else:
        raise RuntimeError((name, 'did not focus'))
    # Firefox displays a splash with the same class and title as the empty tab.
    wait(7 if name == 'firefox' else 1)
    capture(name)
    return p


sp.run(['xfce4-panel', '--quit'])
wait(1)
sp.Popen(['xfce4-panel'])
wait(1)
script = ['python', '-B', '-Es', str(Path.home()/'.local/share/platinum/menubar.py')]
bar = sp.Popen(script)
wait(1)
for name, argv, token in [
    ('terminal', ['xfce4-terminal', '--disable-server', '--show-menubar',
                  '--command=/usr/bin/sleep 120'], 'terminal'),
    ('xournal', ['xournalpp'], 'xournal'),
]:
    p = start(name, argv, token)
    click(42, 9)
    shot(name+'-panel')
    if name == 'xournal':
        main = active()
        if 'File' not in labels(bar.pid):
            raise RuntimeError('Xournal++ File menu missing')
        key('Down')
        key('Down')
        key('Return')
        wait(1)
        shot('xournal-open')
        dialog = active()
        if not dialog or dialog == main or 'open' not in dialog.get_name().lower():
            raise RuntimeError(('Open command failed', dialog and dialog.get_name()))
        log('PASS Xournal++ mirror invoked', dialog.get_name())
    key('Escape')
    wait(.5)
    key('Alt_L', 'f')
    shot(name+'-local')
    key('Escape')
    p.terminate()
    wait(.7)
header = start('header', ['python', 'tests/appmenu/gtk.py', 'header'], 'header bar')
x, y, _, _ = active().get_geometry()
click(x+48, y+22)
key('Down')
key('Return')
shot('header-action')
header.terminate()
wait(.5)
qt = start('qt', ['/out/qt-probe'], 'qt menu')
click(42, 9)
shot('qt-panel')
key('Escape')
sp.run(['xfce4-panel', '--quit'])
wait(.8)
key('Alt_L', 'p')
shot('qt-local')
key('Down')
key('Return')
shot('qt-action')
qt.terminate()
wait(.5)
sp.Popen(['xfce4-panel'])
wait(2)
accessible = start('qt-accessible', ['env', 'QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1',
                                     '/out/qt-probe'], 'qt menu')
click(42, 9)
shot('qt-accessible-panel')
key('Escape')
accessible.terminate()
wait(.6)
for name, argv, token in [
    ('chromium', ['chromium', '--user-data-dir=/tmp/chrome', '--no-first-run', '--disable-gpu',
                  '--disable-background-networking', '--no-default-browser-check',
                  '--password-store=basic', 'about:blank'], 'chromium'),
    ('firefox', ['firefox', '--no-remote', '--profile', '/tmp/firefox', 'about:blank'], 'firefox'),
    ('writer', ['libreoffice', '-env:UserInstallation=file:///tmp/office', '--writer',
                '--nologo', '--norestore', '--nofirststartwizard'], 'libreoffice'),
]:
    if name == 'firefox':
        profile = Path('/tmp/firefox')
        profile.mkdir()
        (profile/'user.js').write_text('user_pref("browser.shell.checkDefaultBrowser", false);\n'
                                      'user_pref("browser.aboutwelcome.enabled", false);\n')
    p = start(name, argv, token)
    key('Escape')
    wait(.5)
    key('Alt_L', 'f')
    shot(name+'-local')
    key('Escape')
    key('Alt_L', 'F4')
    wait(.5)
    if p.poll() is None:
        p.terminate()
    wait(.5)
sp.run(script+['--stop'], check=True)
if bar.wait(timeout=5):
    raise RuntimeError('Mirror stopped abnormally')
log('PASS focus and switcher across panel restart, clean shutdown')
