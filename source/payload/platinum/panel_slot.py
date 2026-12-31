"""Find the classic native panel's menu bounds on the session bus."""
from gi.repository import Gio, GLib

NAME = 'com.notjoshing.Platinum.Panel'
PATH = '/com/notjoshing/Platinum/Panel'
DBUS = 'org.freedesktop.DBus'
DBUS_PATH = '/org/freedesktop/DBus'


def native_bounds(bus, panel):
    """Verify the owning panel process and window before using the slot."""
    def daemon(method, name):
        return bus.call_sync(DBUS, DBUS_PATH, DBUS, method,
                             GLib.Variant('(s)', (name,)), None,
                             Gio.DBusCallFlags.NO_AUTO_START, 500, None).unpack()[0]

    owner = daemon('GetNameOwner', NAME)
    if panel.get_pid() <= 0 or daemon('GetConnectionUnixProcessID', owner) != panel.get_pid():
        return None
    xid, x, y, width, height = bus.call_sync(
        owner, PATH, NAME, 'GetBounds', None, GLib.VariantType.new('(uiiii)'),
        Gio.DBusCallFlags.NO_AUTO_START, 500, None).unpack()
    if xid == panel.get_xid() and min(x, y) >= 0 and min(width, height) > 0:
        return x, y, width, height
    return None
