"""Test the Thunarx provider's ownership, focus and stale command handling."""
import subprocess as sp
from pathlib import Path

from input_x11 import wait
import gi

gi.require_version('Wnck', '3.0')
from gi.repository import Gio, GLib, Wnck

screen = Wnck.Screen.get_default()
folder = Path.home()/'Private'
folder.mkdir()
sp.Popen(['thunar', str(folder)])
wait(2)
screen.force_update()
win = screen.get_active_window()
assert win and 'Thunar' in win.get_name(), win
service = f'com.notjoshing.Platinum.Thunar.p{win.get_pid()}'
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
dbus = 'org.freedesktop.DBus'

def owns_service():
    return bus.call_sync(dbus, '/org/freedesktop/DBus', dbus, 'NameHasOwner',
                         GLib.Variant('(s)', (service,)), None, Gio.DBusCallFlags.NONE,
                         1000, None).unpack()[0]

assert not owns_service(), 'Thunar exposes commands before enabling the menu'
app = Gio.Application(application_id='com.notjoshing.Platinum.MenuBar')
app.register(None)
assert not app.get_is_remote()
wait(.4)
assert owns_service()
path = '/com/notjoshing/Platinum/Thunar'
interface = 'com.notjoshing.Platinum.Thunar'

def call(method, token, xid=None, connection=bus):
    reply = connection.call_sync(service, path, interface, method,
                          GLib.Variant('(uu)', (win.get_xid() if xid is None else xid, token)),
                          None, Gio.DBusCallFlags.NO_AUTO_START, 1000, None)
    return reply.unpack()

def blocked(method, token, xid=None):
    try:
        call(method, token, xid)
    except GLib.Error:
        return
    raise AssertionError(f'{method} accepted an invalid window or command')

other = Gio.DBusConnection.new_for_address_sync(
    Gio.dbus_address_get_for_bus_sync(Gio.BusType.SESSION, None),
    Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,
    None, None)
try:
    call('List', 0, connection=other)
except GLib.Error as exc:
    assert 'window is unavailable' in exc.message
else:
    raise AssertionError('Thunar accepted an unrelated caller')
finally:
    other.close_sync(None)
blocked('List',0,0)
roots, = call('List', 0)
headings = {label.replace('_', ''): token for token, label, *_ in roots}
assert {'File','Edit','View','Go'} <= headings.keys()
file, = call('List', headings['File'])
new_window = next(token for token,label,*_ in file if label.replace('_','') == 'New Window')
# Keep the same headings across more than the provider's historical token cap.
# A new popup retires previous commands but must not expire the menu bar.
issued = 0
while issued <= 4096:
    rows, = call('List', headings['File'])
    count = sum(token != 0 for token, *_ in rows)
    assert count
    issued += count
edit, = call('List', headings['Edit'])
assert any(label.replace('_', '') == 'Copy' for _, label, *_ in edit)
blocked('Activate', new_window)
print('PASS more than 4096 command tokens without losing headings or retaining stale actions')
file, = call('List', headings['File'])
new_window = next(token for token,label,*_ in file if label.replace('_','') == 'New Window')
call('List', 0)
blocked('Activate', new_window)
print('PASS provider is opt-in and rejects unrelated callers, wrong windows and expired commands')
