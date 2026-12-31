"""Optional X11 menu mirror. Never register an appmenu service or hide local commands."""
from pathlib import Path
import sys

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('GdkX11', '3.0')
gi.require_version('Wnck', '3.0')
gi.require_version('Atspi', '2.0')
from gi.repository import Atspi, Gdk, GdkX11, Gio, GLib, Gtk, Pango, Wnck

import panel_slot
import thunar_menu

HERE = Path(__file__).resolve().parent
XFCONF = 'org.xfce.Xfconf'
PANEL = 'xfce4-panel'
ROLE = Atspi.Role
STATE = Atspi.StateType


def children(node, limit=64):
    for index in range(min(limit, node.get_child_count())):
        child = node.get_child_at_index(index)
        if child:
            yield child


def application(win):
    pid = win.get_pid()
    if pid:
        for app in children(Atspi.get_desktop(0), 256):
            try:
                if app.get_process_id() == pid:
                    return app
            except GLib.Error:
                continue


def has(node, state):
    return node.get_state_set().contains(state)


def visible_bar(win):
    """Only inspect containers near the active frame. Never read document text."""
    app = application(win)
    if not app:
        return
    frame = next((f for f in children(app) if has(f, STATE.ACTIVE)
                  and f.get_role() == ROLE.FRAME and f.get_name() == win.get_name()), None)
    if not frame:
        return
    queue = [frame]
    for _ in range(32):
        if not queue:
            return
        item = queue.pop(0)
        for node in children(item, 16):
            kind = node.get_role()
            if kind == ROLE.MENU_BAR and has(node, STATE.SHOWING):
                return node
            if kind in (ROLE.PANEL, ROLE.FILLER, ROLE.ROOT_PANE, ROLE.LAYERED_PANE,
                        ROLE.SECTION, ROLE.SPLIT_PANE) and has(node, STATE.SHOWING):
                queue.append(node)


def spacer(panel):
    """Only draw inside the actual second plugin on a matching horizontal dock."""
    app = application(panel)
    if not app:
        return
    x, y, w, h = panel.get_geometry()
    scale = Gdk.get_default_root_window().get_scale_factor()
    x, y, w, h = (v//scale for v in (x, y, w, h))
    for frame in children(app):
        if frame.get_role() != ROLE.FRAME:
            continue
        area = frame.get_extents(Atspi.CoordType.SCREEN)
        if (area.x, area.y, area.width, area.height) != (x, y, w, h):
            continue
        for box in children(frame, 2):
            if box.get_child_count() != 5:
                continue
            space = box.get_child_at_index(1)
            if not space or space.get_role() != ROLE.PANEL or space.get_child_count():
                continue
            r = space.get_extents(Atspi.CoordType.SCREEN)
            if x < r.x and y <= r.y and r.x+r.width < x+w and r.y+r.height <= y+h:
                return r.x-x, r.y-y, r.width, r.height


def command(parent, label, callback=None):
    item = Gtk.MenuItem(label=label)
    if callback:
        item.connect('activate', lambda *_: callback())
    else:
        item.set_sensitive(False)
    parent.append(item)
    return item


def submenu(parent, label, fill):
    # Build on demand so applications can change their actions between clicks.
    menu = Gtk.Menu()
    item = Gtk.MenuItem(label=label)
    parent.append(item)
    item.set_submenu(menu)

    def opened(*_):
        for old in menu.get_children():
            old.destroy()
        try:
            fill(menu)
        except GLib.Error:
            pass
        if not menu.get_children():
            command(menu, 'Use the window menu')
        menu.show_all()
    menu.connect('show', opened)
    return item


def error(text):
    dialog = Gtk.MessageDialog(message_type=Gtk.MessageType.WARNING,
                               buttons=Gtk.ButtonsType.CLOSE, text=text)
    dialog.connect('response', lambda d, *_: d.destroy())
    dialog.show()


def launch(*argv):
    try:
        GLib.spawn_async(list(argv), flags=GLib.SpawnFlags.SEARCH_PATH)
    except GLib.Error as exc:
        error(exc.message)


def new_folder(path):
    dialog = Gtk.Dialog(title='New Folder')
    dialog.set_position(Gtk.WindowPosition.CENTER)
    dialog.set_resizable(False)
    dialog.add_button('Cancel', Gtk.ResponseType.CANCEL)
    create = dialog.add_button('Create', Gtk.ResponseType.OK)
    dialog.set_default_response(Gtk.ResponseType.OK)
    dialog.set_border_width(12)
    entry = Gtk.Entry(text='Untitled Folder', activates_default=True)
    entry.set_width_chars(36)
    label = Gtk.Label.new_with_mnemonic('Folder _name')
    label.set_mnemonic_widget(entry)
    label.set_xalign(0)
    status = Gtk.Label(xalign=0, wrap=True, max_width_chars=40)
    area = dialog.get_content_area()
    area.set_spacing(6)
    for widget in (label, entry, status):
        area.add(widget)

    def validate(field):
        name = field.get_text()
        valid = name.strip() not in ('', '.', '..') and '/' not in name
        create.set_sensitive(valid)
        status.set_text('' if valid else 'Enter a name without “/”. The names “.” and “..” are reserved.')

    entry.connect('changed', validate)
    entry.select_region(0, -1)
    dialog.show_all()
    entry.grab_focus()
    while dialog.run() == Gtk.ResponseType.OK and create.get_sensitive():
        try:
            (path / entry.get_text()).mkdir()
            break
        except FileExistsError:
            status.set_text('That name is already in use. Choose another name.')
        except OSError as exc:
            status.set_text(f'Could not create the folder. {exc.strerror}')
        entry.grab_focus()
        entry.select_region(0, -1)
    dialog.destroy()


class Mirror:
    def __init__(self, app):
        self.app = app
        self.bus = app.get_dbus_connection()
        self.window = self.watch = self.pending = None
        self.layout = None
        self.rebuild = self.deferred = False
        self.native_slot = False
        self.screen = Wnck.Screen.get_default()
        self.screen.force_update()
        self.bus.signal_subscribe(XFCONF, XFCONF, None, '/org/xfce/Xfconf', PANEL,
                                  Gio.DBusSignalFlags.NONE, self.changed)
        self.bus.signal_subscribe('org.freedesktop.DBus', 'org.freedesktop.DBus',
                                  'NameOwnerChanged', '/org/freedesktop/DBus',
                                  thunar_menu.INTERFACE, Gio.DBusSignalFlags.MATCH_ARG0_NAMESPACE,
                                  self.thunar_changed)
        self.bus.signal_subscribe(panel_slot.DBUS, panel_slot.DBUS, 'NameOwnerChanged',
                                  panel_slot.DBUS_PATH, panel_slot.NAME,
                                  Gio.DBusSignalFlags.NONE, self.schedule)
        self.bus.signal_subscribe(panel_slot.NAME, panel_slot.NAME, 'BoundsChanged',
                                  panel_slot.PATH, None, Gio.DBusSignalFlags.NONE,
                                  self.layout_changed)
        for signal in ('active-window-changed', 'window-opened', 'window-closed',
                       'showing-desktop-changed'):
            self.screen.connect(signal, self.schedule)
        self.schedule()

    def owned(self):
        props = self.bus.call_sync(XFCONF, '/org/xfce/Xfconf', XFCONF, 'GetAllProperties',
                                   GLib.Variant('(ss)', (PANEL, '/')), None,
                                   Gio.DBusCallFlags.NONE, 1000, None).unpack()[0]
        slot = props.get('/plugins/plugin-2')
        self.native_slot = slot == 'platinum-menubar'
        return (props.get('/plugins/plugin-1/custom-menu-file') == str(HERE/'desktop.menu')
                and props.get('/panels/panel-1/plugin-ids') == [1, 2, 3, 4, 5]
                and ((self.native_slot and props.get('/plugins/plugin-5') == 'platinum-switcher')
                     or (slot == 'separator' and props.get('/plugins/plugin-2/expand'))))

    def changed(self, *args):
        if not self.owned():
            self.app.quit()
        else:
            self.schedule()

    def thunar_changed(self, _bus, _sender, _path, _interface, _signal, parameters):
        win = self.active()
        if win and parameters.unpack()[0] == thunar_menu.destination(win.get_pid()):
            # Tokens belong to a specific bus owner, even for the same X window.
            self.clear()
            self.schedule()

    def schedule(self, *_):
        self.rebuild = True
        self.layout_changed()

    def layout_changed(self, *_):
        if self.pending:
            GLib.source_remove(self.pending)
        self.pending = GLib.timeout_add(125, self.refresh, 0)

    def menu_closed(self, *_):
        if self.deferred:
            self.deferred = False
            self.schedule()

    def clear(self):
        self.deferred = False
        self.layout = None
        if self.window:
            # X11 destroys a child when its parent panel exits. GTK may still
            # try to unmap that XID before it processes the destroy event.
            window, self.window = self.window, None
            display = window.get_display()
            display.error_trap_push()
            try:
                window.destroy()
            finally:
                display.error_trap_pop_ignored()
        if self.watch:
            for obj, signal in self.watch:
                obj.disconnect(signal)
            self.watch = None

    def refresh(self, attempt):
        self.pending = None
        if not self.owned():
            self.app.quit()
            return
        for panel in self.screen.get_windows():
            if panel.get_window_type() != Wnck.WindowType.DOCK or panel.get_name() != PANEL:
                continue
            try:
                if self.native_slot:
                    slot = panel_slot.native_bounds(self.bus, panel)
                    if slot:
                        self.build(panel, slot)
                        return
                else:
                    bounds = spacer(panel)
                    if bounds:
                        self.build(panel, bounds)
                        return
            except GLib.Error:
                continue
        self.clear()
        if attempt < 4:
            self.pending = GLib.timeout_add(600, self.refresh, attempt+1)

    def active(self):
        if self.screen.get_showing_desktop():
            return None
        win = self.screen.get_active_window()
        if win and win.get_window_type() != Wnck.WindowType.DESKTOP:
            return win

    def build(self, panel, bounds):
        win = self.active()
        if self.window and self.window.get_window() and self.layout[:2] == (panel, win):
            # Xfce's clock can signal geometry changes on every tick even when
            # the menu slot is unchanged. Replacing the bar loses the GTK grab.
            if not self.rebuild and self.layout[2] == bounds:
                return
            # A real resize or title change must not interrupt a selection.
            # Focus changes and panel replacement always bypass this deferral.
            if self.window.get_child().get_selected_item():
                self.deferred = True
                return
        self.clear()
        self.rebuild = False
        self.layout = panel, win, bounds
        self.watch = [(panel, panel.connect('geometry-changed', self.layout_changed))]
        bar = Gtk.MenuBar()
        bar.connect('deactivate', self.menu_closed)
        bar.set_name('platinum-menus')
        if win:
            self.watch.append((win, win.connect('name-changed', self.schedule)))
            if (win.get_class_group_name() or '').casefold() == 'thunar':
                try:
                    menu = thunar_menu.Menu(self.bus, self.screen, win)
                    menu.fill(bar, 0, submenu, error)
                except (GLib.Error, ValueError):
                    pass
            if not bar.get_children():
                source = visible_bar(win)
                if source:
                    self.mirror(bar, win, source, 0)
        else:
            self.finder(bar)
        if not bar.get_children():
            label = win.get_class_group_name() or 'Window'
        else:
            label = ('Switch' if any(i.get_label() == 'Window' for i in bar.get_children())
                     else 'Window')
        submenu(bar, label[:30], self.windows)
        if not win:
            submenu(bar, 'Help', lambda m: command(m, 'About This Computer…',
                    lambda: launch(sys.executable, '-B', '-Es', str(HERE/'system.py'), 'about')))
        window = Gtk.Window(type=Gtk.WindowType.POPUP)
        window.set_accept_focus(False)
        self.window = window
        window.add(bar)
        bar.show_all()
        window.realize()
        width, height = bar.get_preferred_size()[1].width, bar.get_preferred_size()[1].height
        x, y, available, depth = bounds
        available -= max(0, 30-x)
        x = max(30, x)
        if height > depth or width > available:
            for item in bar.get_children():
                item.destroy()
            submenu(bar, 'Window', self.windows)
            bar.show_all()
            width = bar.get_preferred_size()[1].width
            if width > available or bar.get_preferred_size()[1].height > depth:
                self.clear()
                return
        display = window.get_display()
        foreign = GdkX11.X11Window.foreign_new_for_display(display, panel.get_xid())
        if not foreign:
            self.clear()
            return
        window.resize(width, depth)
        window.show()
        # An X11 child cannot float above a different application, cover a
        # fullscreen window, or survive destruction of the panel's X window.
        # The panel can also disappear between the bounds query and reparent.
        display.error_trap_push()
        try:
            window.get_window().reparent(foreign, x, y)
            window.get_window().show()
        finally:
            failed = display.error_trap_pop()
        if failed:
            self.clear()

    def mirror(self, parent, win, source, depth):
        if self.active() != win or depth > 6:
            return
        for node in children(source):
            role = node.get_role()
            if role == ROLE.SEPARATOR and depth:
                parent.append(Gtk.SeparatorMenuItem())
                continue
            if role not in (ROLE.MENU, ROLE.MENU_ITEM, ROLE.CHECK_MENU_ITEM, ROLE.RADIO_MENU_ITEM):
                continue
            name = node.get_name()
            if not name or not has(node, STATE.VISIBLE):
                continue
            if node.get_child_count():
                item = submenu(parent, name[:80], lambda m, n=node: self.mirror(m, win, n, depth+1))
            elif depth and node.get_action_iface() and node.get_n_actions():
                # Top-level dynamic menu headings without exposed children
                # (e.g. Thunar) stay local. Never guess a shortcut for these.
                label = ('✓ ' if has(node, STATE.CHECKED) else '') + name
                item = command(parent, label[:100], lambda n=node, text=name: self.invoke(win, n, text))
            else:
                continue
            item.set_sensitive(has(node, STATE.ENABLED) and has(node, STATE.SENSITIVE))

    def invoke(self, win, node, name):
        try:
            self.screen.force_update()
            if (self.active() == win and has(node, STATE.ENABLED) and has(node, STATE.SENSITIVE)
                    and has(node, STATE.VISIBLE) and node.get_name() == name
                    and node.get_process_id() == win.get_pid() and node.do_action(0)):
                return
        except GLib.Error:
            pass
        self.schedule()
        error('The command changed or is unavailable. Use the menu inside the window.')

    def finder(self, bar):
        desktop = Path(GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DESKTOP)
                       or Path.home()/'Desktop')
        submenu(bar, 'File', lambda m: (
            command(m, 'New Folder…', lambda: new_folder(desktop)),
            command(m, 'Open Desktop', lambda: launch('thunar', str(desktop))),
            command(m, 'Find Applications…', lambda: launch('xfce4-appfinder'))))
        submenu(bar, 'Edit', lambda m: (
            command(m, 'Desktop Settings…', lambda: launch('xfdesktop-settings')),
            command(m, 'Panel Preferences…', lambda: launch('xfce4-panel', '--preferences'))))
        submenu(bar, 'View', lambda m: (
            command(m, 'Home', lambda: launch('thunar', str(Path.home()))),
            command(m, 'Computer', lambda: launch('thunar', 'computer:///')),
            command(m, 'Trash', lambda: launch('thunar', 'trash:///'))))
        submenu(bar, 'Special', lambda m: (
            command(m, 'Control Panels…', lambda: launch(
                sys.executable, '-B', '-Es', str(HERE/'system.py'), 'panels')),
            command(m, 'Log Out…', lambda: launch('xfce4-session-logout'))))

    def windows(self, menu):
        def choose(win):
            now = Gtk.get_current_event_time()
            workspace = win.get_workspace()
            if workspace and workspace != self.screen.get_active_workspace():
                workspace.activate(now)
            win.activate(now)
        showing = self.screen.get_showing_desktop()
        command(menu, 'Show Windows' if showing else 'Show Desktop',
                lambda: self.screen.toggle_showing_desktop(not showing))
        active = self.active()
        for win in reversed(self.screen.get_windows_stacked()):
            if win.is_skip_tasklist() or win.get_window_type() not in (
                    Wnck.WindowType.NORMAL, Wnck.WindowType.DIALOG):
                continue
            label = ('✓ ' if win == active else '') + win.get_name()
            item = command(menu, label, lambda w=win: choose(w))
            title = item.get_child()
            title.set_max_width_chars(48)
            title.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
            item.set_tooltip_text(win.get_name())


def main():
    app = Gio.Application(application_id='com.notjoshing.Platinum.MenuBar')
    stop = Gio.SimpleAction.new('stop', None)
    stop.connect('activate', lambda *_: app.quit())
    app.add_action(stop)
    app.register(None)
    if sys.argv[1:] == ['--stop']:
        if app.get_is_remote():
            app.activate_action('stop', None)
            app.get_dbus_connection().flush_sync(None)
        return 0
    if app.get_is_remote():
        return 0
    if Atspi.init() == 2:
        return 1
    Atspi.set_timeout(250, 500)
    style = Gtk.CssProvider()
    style.load_from_data(b'''
        #platinum-menus { background: #ddd; padding: 0; border: none; box-shadow: inset 0 1px white,
                         inset 0 -1px #999; }
        #platinum-menus > menuitem { padding: 0 7px; min-height: 18px; }
    ''')
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), style,
                                             Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    app.hold()
    mirror = Mirror(app)
    app.connect('activate', mirror.schedule)
    app.connect('shutdown', lambda *_: mirror.clear())
    return app.run([sys.argv[0]])


if __name__ == '__main__':
    raise SystemExit(main())
