"""Render focused Thunar's native GTK menus through its optional Thunarx provider."""
from gi.repository import Gio, GLib, Gtk

INTERFACE = 'com.notjoshing.Platinum.Thunar'
PATH = '/com/notjoshing/Platinum/Thunar'
BUS = 'org.freedesktop.DBus'


def destination(pid):
    return f'{INTERFACE}.p{pid}'


class Menu:
    def __init__(self, bus, screen, win):
        self.bus = bus
        self.screen = screen
        self.win = win
        owner, = bus.call_sync(BUS, '/org/freedesktop/DBus', BUS, 'GetNameOwner',
                               GLib.Variant('(s)', (destination(win.get_pid()),)), None,
                               Gio.DBusCallFlags.NO_AUTO_START, 250, None).unpack()
        pid, = bus.call_sync(BUS, '/org/freedesktop/DBus', BUS, 'GetConnectionUnixProcessID',
                             GLib.Variant('(s)', (owner,)), None,
                             Gio.DBusCallFlags.NO_AUTO_START, 250, None).unpack()
        if pid != win.get_pid():
            raise ValueError('The menu provider does not own this Thunar window.')
        self.owner = owner

    def call(self, method, token):
        return self.bus.call_sync(self.owner, PATH, INTERFACE, method,
                                  GLib.Variant('(uu)', (self.win.get_xid(), token)),
                                  None, Gio.DBusCallFlags.NO_AUTO_START, 500, None).unpack()

    def fill(self, parent, token, submenu, error, depth=0):
        if depth > 6:
            return
        rows, = self.call('List', token)
        for item_token, label, nested, enabled, checked, kind in rows:
            if nested:
                item = submenu(parent, label, lambda menu, n=item_token:
                               self.fill(menu, n, submenu, error, depth+1))
                item.set_use_underline(True)
            elif kind == 3:
                item = Gtk.SeparatorMenuItem()
                parent.append(item)
            else:
                if kind in (1, 2):
                    item = Gtk.CheckMenuItem.new_with_mnemonic(label)
                    item.set_draw_as_radio(kind == 2)
                    item.set_active(checked)
                else:
                    item = Gtk.MenuItem.new_with_mnemonic(label)
                item.connect('activate', lambda _, n=item_token: self.invoke(n, error))
                parent.append(item)
            item.set_sensitive(enabled)

    def invoke(self, token, error):
        self.screen.force_update()
        if self.screen.get_active_window() == self.win:
            try:
                self.call('Activate', token)
                return
            except GLib.Error:
                pass
        error('The command or its window changed. Reopen the menu and try again.')
