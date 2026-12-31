"""Exercise the real Thunar commands mirrored into the live Xfce panel."""
import os
from pathlib import Path
import subprocess as sp
import sys

native = os.environ.get('PLATINUM_NATIVE_TEST') == '1'
if native:
    sys.path.insert(0, '/checks-input')
from input_x11 import check_panel_surface, click, key, shot, wait
import gi

gi.require_version('Atspi', '2.0')
gi.require_version('GdkX11', '3.0')
gi.require_version('Wnck', '3.0')
from gi.repository import Atspi, Gdk, GdkX11, Gio, GLib, Gtk, Wnck

sp.run(['dbus-update-activation-environment', 'ATSPI_DBUS_IMPLEMENTATION=dbus-daemon'], check=True)
os.environ.pop('NO_AT_BRIDGE', None)
Atspi.init()
sp.run(['xfce4-panel', '--quit'], check=True)
wait(.8)
native_preview = not native and Path('/out/use-native-panel').is_file()
if native_preview:
    for index, module in ((2, 'platinum-menubar'), (5, 'platinum-switcher')):
        sp.run(['xfconf-query', '-c', 'xfce4-panel', '-p', f'/plugins/plugin-{index}',
                '-s', module], check=True)
sp.Popen(['xfce4-panel'])
wait(1)
share = Path('/usr/share/platinum') if native else Path.home()/'.local/share/platinum'
script = [sys.executable, '-B', '-Es', str(share/'menubar.py')]
sp.run(script+['--stop'], check=True)
wait(.5)
bridge = sp.Popen(script)
wait(1)
assert bridge.poll() is None
fixture = Path.home()/'One'
fixture.mkdir()
(fixture/'Two').mkdir()
(fixture/'.hidden').touch()
sp.run(["thunar", "--quit"], check=True)
wait(.6)
sp.Popen(['thunar', str(fixture/'Two')])
wait(2)
screen = Wnck.Screen.get_default()

def active():
    screen.force_update()
    return screen.get_active_window()

def nodes(item, depth=0):
    yield item
    if depth < 8:
        for i in range(min(item.get_child_count(), 160)):
            node = item.get_child_at_index(i)
            if node:
                yield from nodes(node, depth+1)

def exposed(pid):
    desktop = Atspi.get_desktop(0)
    for index in range(desktop.get_child_count()):
        app = desktop.get_child_at_index(index)
        if app and app.get_process_id() == pid:
            app.clear_cache()
            return [(n.get_name(), n) for n in nodes(app)
                    if n.get_state_set().contains(Atspi.StateType.SHOWING)]
    return []

last_click = None

def choose(pid, label, *alternates):
    global last_click
    labels = {s.casefold() for s in (label, *alternates)}
    for _ in range(12):
        try:
            visible = exposed(pid)
            node = next((node for name, node in visible if (name or "").casefold() in labels), None)
            if node:
                break
        except GLib.Error:
            visible = []
        wait(.15)
    else:
        if Path('/out').is_dir():
            shot('thunar-command-failure')
        names = [name for name, _ in visible]
        raise AssertionError(f'Expected {label}. Visible labels: {names}. Previous click: {last_click}')
    area = node.get_component_iface().get_extents(Atspi.CoordType.SCREEN)
    scale = Gdk.get_default_root_window().get_scale_factor()
    point = ((area.x + area.width//2)*scale, (area.y + area.height//2)*scale)
    last_click = (label, point)
    click(*point)
    wait(.3)


def resize_during_selection():
    # Reproduce a clock rollover on demand. Keep seconds visible for the
    # remaining commands so the panel keeps issuing geometry notifications.
    sys.path.insert(0, str(share))
    import panel_slot
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)

    def slot():
        return bus.call_sync(panel_slot.NAME, panel_slot.PATH, panel_slot.NAME,
                             'GetBounds', None, None, Gio.DBusCallFlags.NONE, 500, None).unpack()

    before = slot()
    sp.run(['xfconf-query', '-c', 'xfce4-panel', '-p', '/plugins/plugin-4/digital-time-format',
            '-s', '%H:%M:%S %p'], check=True)
    for _ in range(20):
        wait(.05)
        if slot()[3] != before[3]:
            break
    else:
        raise AssertionError('Clock did not resize the menu slot')
    # Hold the original popup across the scheduled redraw. Never click twice.
    wait(.25)
    assert any(name in ('Open Parent', 'Open Parent Folder') for name, _ in exposed(bridge.pid)), (
        'A clock resize dismissed the open Go menu')
    print('PASS Thunar Go remains open across a live panel clock resize', flush=True)


thunar_pid = active().get_pid()
assert 'Two' in active().get_name()
for heading in ('File','Edit','View','Go'):
    assert any(name == heading for name, _ in exposed(bridge.pid)), heading
choose(bridge.pid,'Go')
if native or native_preview:
    resize_during_selection()
    check_panel_surface(check_trim=not native)
    print('PASS continuous native panel surface with Thunar menu open', flush=True)
if not native:
    shot('go')
choose(bridge.pid,'Open Parent','Open Parent Folder')
assert 'One' in active().get_name(), active().get_name()
print('PASS Thunar Go opens the parent folder in the same window', flush=True)
choose(bridge.pid,'View')
if not native:
    shot('view')
choose(bridge.pid,'Show Hidden Files')
assert sp.check_output(['xfconf-query','-c','thunar','-p','/last-show-hidden'],text=True).strip() == 'true'
print('PASS Thunar View toggles hidden files', flush=True)
choose(bridge.pid,'Edit')
if not native:
    shot('edit')
choose(bridge.pid,'Select all Files')
choose(bridge.pid,'Edit')
choose(bridge.pid,'Copy')
selection = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).wait_for_contents(
    Gdk.Atom.intern('x-special/gnome-copied-files', False))
assert selection, 'Thunar did not copy the current selection'
clipboard = selection.get_data().decode()
assert clipboard.splitlines()[0] == 'copy'
assert (fixture/'Two').as_uri() in clipboard and (fixture/'.hidden').as_uri() in clipboard
print('PASS Thunar Edit selects and copies the current folder contents', flush=True)
# Clipboard ownership and selection changes can redraw the focused bar.
wait(.6)
choose(bridge.pid,'Edit')
choose(bridge.pid,'Unselect all Files','Unselect All')
first_window = active().get_xid()
choose(bridge.pid,'File')
if not native:
    shot('file')
choose(bridge.pid,'New Window','Open in New Window')
assert active().get_pid() == thunar_pid
assert active().get_xid() != first_window
assert len([w for w in screen.get_windows() if w.get_pid() == thunar_pid]) >= 2
print('PASS Thunar File creates a second folder window', flush=True)

# A focus change, unlike a geometry notification, must dismiss an open
# popup even when both windows belong to the same Thunar process.
second = active()
first = next(w for w in screen.get_windows() if w.get_xid() == first_window)
clock = Gtk.Invisible()
clock.add_events(Gdk.EventMask.PROPERTY_CHANGE_MASK)
choose(bridge.pid,'Go')
first.activate(GdkX11.x11_get_server_time(clock.get_window()))
wait(.5)
assert active() == first
assert not any(name in ('Open Parent', 'Open Parent Folder') for name, _ in exposed(bridge.pid))
second.activate(GdkX11.x11_get_server_time(clock.get_window()))
wait(.5)
assert active() == second
clock.destroy()
print('PASS Thunar focus change dismisses commands from the previous window', flush=True)

choose(bridge.pid,'Window')
choice = next((w.get_name() for w in screen.get_windows() if w.get_xid() == first_window), '')
choose(bridge.pid,choice)
assert active().get_xid() == first_window
print('PASS Thunar Window menu restores the other folder window', flush=True)
sp.run(['xfce4-panel', '--quit'], check=True)
wait(1)
assert bridge.poll() is None
key('Alt_L', 'g')
wait(.6)
assert any(name == 'Home' for name, _ in exposed(thunar_pid))
key('Escape')
sp.Popen(['xfce4-panel'])
wait(2)
choose(bridge.pid,'Go')
if native or native_preview:
    check_panel_surface(check_trim=not native)
    print('PASS continuous native panel surface after restart', flush=True)
choose(bridge.pid,'Open Parent','Open Parent Folder')
assert active().get_xid() == first_window and 'test' in active().get_name(), active().get_name()
print('PASS Thunar local commands survive panel outage and mirrored commands recover', flush=True)

sp.run(script+['--stop'], check=True)
assert bridge.wait(timeout=5) == 0
