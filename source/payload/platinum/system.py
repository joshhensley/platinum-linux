"""Short-lived Platinum desktop tools. No global shortcuts or session daemon."""
from pathlib import Path
import os
import platform
import shutil
import subprocess
import sys

import gi
gi.require_version('Gtk','3.0')
gi.require_version('Gdk','3.0')
from gi.repository import Gdk, GLib, Gtk, Pango

HERE = Path(__file__).resolve().parent
STATE = Path(os.getenv('XDG_STATE_HOME', ''))
MEDIA = (STATE if STATE.is_absolute() else Path.home()/'.local/state')/'platinum-theme/session'


def sound(event):
    path = MEDIA/(event+'.wav')
    if path.is_file():
        for player in ('pw-play','paplay','aplay'):
            if shutil.which(player):
                subprocess.Popen([player,str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return


def window(title):
    win = Gtk.Window(title=title)
    win.set_position(Gtk.WindowPosition.CENTER)
    win.set_resizable(False)
    win.connect('destroy', lambda *_: Gtk.main_quit() if Gtk.main_level() else None)
    win.connect('key-press-event', lambda w,e: w.destroy() if e.keyval==Gdk.KEY_Escape else False)
    return win


def welcome():
    image = MEDIA/'welcome.svg'
    if not image.is_file():
        return
    win = window('Welcome to Platinum')
    win.set_decorated(False)
    win.set_skip_taskbar_hint(True)
    win.set_keep_above(True)
    win.add(Gtk.Image.new_from_file(str(image)))
    win.show_all()
    sound('welcome')
    GLib.timeout_add(2400,win.destroy)
    Gtk.main()


def heading(title, subtitle):
    row = Gtk.Box(spacing=14)
    # GTK loads the 64px SVG at the window's current scale, just like Welcome.
    row.add(Gtk.Image.new_from_file(str(HERE/'mark.svg')))
    text = Gtk.Label(xalign=0)
    text.set_markup('<span size="xx-large" weight="bold">'+title+'</span>\n'+GLib.markup_escape_text(subtitle))
    row.add(text)
    return row


def memory():
    values = {}
    for line in Path('/proc/meminfo').read_text().splitlines():
        key, amount, *_ = line.split()
        if key in ('MemTotal:', 'MemAvailable:'):
            values[key] = int(amount)
    return values['MemTotal:'], values['MemAvailable:']


def about():
    win = window('About This Computer')
    layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=9,margin=15)
    win.add(layout)
    layout.add(heading('Platinum', 'Classic desktop for Xfce  ·  '+(HERE/'version').read_text().strip()))
    layout.add(Gtk.Separator())
    grid = Gtk.Grid(column_spacing=24,row_spacing=5)
    layout.add(grid)
    for i,(label,value) in enumerate([
        ('System', GLib.get_os_info('PRETTY_NAME') or platform.system()),
        ('Kernel', platform.release()),
        ('Processor', f'{platform.machine()}  ·  {os.cpu_count() or 1} logical CPUs'),
        ('Interface', f'GTK {Gtk.get_major_version()}.{Gtk.get_minor_version()}  ·  '+Gtk.Settings.get_default().get_property('gtk-theme-name')),
    ]):
        key = Gtk.Label(xalign=0)
        key.set_markup('<b>'+label+'</b>')
        field = Gtk.Label(label=value,xalign=0,selectable=True)
        field.set_max_width_chars(45)
        field.set_ellipsize(Pango.EllipsizeMode.END)
        field.set_tooltip_text(value)
        grid.attach(key,0,i,1,1)
        grid.attach(field,1,i,1,1)
    layout.add(Gtk.Separator())
    label = Gtk.Label(xalign=0)
    bar = Gtk.ProgressBar()
    layout.add(label)
    layout.add(bar)
    actions = Gtk.Box(spacing=10)
    layout.add(actions)
    credit = Gtk.Label(xalign=0)
    credit.set_markup('Made by <b>not joshing.</b>')
    actions.pack_start(credit,True,True,0)

    def refresh(*_):
        total, free = memory()
        bar.set_fraction((total-free)/total)
        label.set_text(f'Memory in use    {(total-free)/1048576:.2f} GiB of {total/1048576:.2f} GiB')

    refresh()
    for name, action in [('_Refresh',refresh),('_Close',lambda *_:win.destroy())]:
        button = Gtk.Button.new_with_mnemonic(name)
        button.connect('clicked',action)
        actions.pack_end(button,False,False,0)
        if name=='_Close':
            button.grab_focus()
    win.show_all()
    Gtk.main()


def leave():
    dialog = Gtk.Dialog(title='End Session')
    dialog.set_position(Gtk.WindowPosition.CENTER)
    area = dialog.get_content_area()
    area.set_border_width(16)
    area.add(heading('End session?', 'Save your work before leaving.\nChoose an action in the Xfce dialog.'))
    dialog.add_button('_Cancel', Gtk.ResponseType.CANCEL)
    dialog.add_button('_Continue…', Gtk.ResponseType.OK)
    dialog.set_default_response(Gtk.ResponseType.CANCEL)
    dialog.show_all()
    response = dialog.run()
    dialog.destroy()
    if response == Gtk.ResponseType.OK:
        sound('leave')
        # Always leave the final choice and confirmation to Xfce.
        subprocess.Popen(['xfce4-session-logout'])


def panels():
    win = window('Control Panels')
    win.get_style_context().add_class('platinum-panels')
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=12)
    win.add(box)
    box.add(heading('Control Panels', 'Platinum and Xfce settings'))
    grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
    box.add(grid)
    status = Gtk.Label(label='Tab to move    Enter to open    Esc to close')
    status.set_line_wrap(True)
    status.set_max_width_chars(44)
    box.add(status)
    tools = [
        ('_Appearance', 'preferences-desktop-theme', [sys.executable, str(HERE/'appearance.py')]),
        ('_Displays', 'video-display', ['xfce4-display-settings']),
        ('_Keyboard', 'input-keyboard', ['xfce4-keyboard-settings']),
        ('_Mouse', 'input-mouse', ['xfce4-mouse-settings']),
        ('_Windows', 'preferences-system-windows', ['xfwm4-settings']),
        ('A_ll Settings', 'preferences-system', ['xfce4-settings-manager']),
    ]

    def open_tool(button, command):
        try:
            subprocess.Popen(command)
        except OSError as error:
            status.set_text(str(error))
            return
        win.destroy()

    for i, (name, icon, command) in enumerate(tools):
        button = Gtk.Button.new_with_mnemonic(name)
        button.set_image(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.DND))
        button.set_always_show_image(True)
        button.set_image_position(Gtk.PositionType.TOP)
        button.set_size_request(112,72)
        button.connect('clicked',open_tool,command)
        if not shutil.which(command[0]):
            button.set_sensitive(False)
            button.set_tooltip_text('Missing program: '+command[0])
        grid.attach(button,i%3,i//3,1,1)
    win.show_all()
    Gtk.main()


def switch():
    try:
        gi.require_version('Wnck','3.0')
        from gi.repository import Wnck
    except (ValueError,ImportError):
        subprocess.Popen(['xfce4-panel','--plugin-event=windowmenu-5:popup:bool:false'])
        return
    screen = Wnck.Screen.get_default()
    screen.force_update()
    clients = [w for w in reversed(screen.get_windows_stacked()) if not w.is_skip_tasklist()
               and w.get_window_type() in (Wnck.WindowType.NORMAL,Wnck.WindowType.DIALOG)]
    win = window('Application Switcher')
    win.get_style_context().add_class('platinum-switcher')
    win.set_skip_taskbar_hint(True)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=7,margin=10)
    win.add(box)
    box.add(Gtk.Label(label='Open windows' if clients else 'No application windows are open.',xalign=0))
    if clients:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        scroll.set_size_request(382,min(288,len(clients)*48+6))
        box.add(scroll)
        rows = Gtk.ListBox()
        scroll.add(rows)
        current = screen.get_active_window()
        for client in clients:
            row = Gtk.Box(spacing=10,margin=5)
            row.add(Gtk.Image.new_from_pixbuf(client.get_icon()))
            label = Gtk.Label(label=client.get_name(), xalign=0)
            label.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
            label.set_max_width_chars(32)
            row.set_tooltip_text(client.get_name())
            row.pack_start(label,True,True,0)
            workspace = client.get_workspace()
            status = 'Minimized' if client.is_minimized() else workspace.get_name() if workspace else 'All'
            if client == current:
                status = '✓ Current'
            row.add(Gtk.Label(label=status))
            rows.add(row)

        def choose(_, row):
            target = clients[row.get_index()]
            screen.force_update()
            if target in screen.get_windows():
                stamp = Gtk.get_current_event_time()
                space = target.get_workspace()
                if space and space != screen.get_active_workspace():
                    space.activate(stamp)
                if target.is_minimized():
                    target.unminimize(stamp)
                target.activate(stamp)
                Gdk.flush()
            win.destroy()

        rows.connect('row-activated',choose)
        initial = rows.get_row_at_index(1 if len(clients)>1 and screen.get_active_window()==clients[0] else 0)
        rows.select_row(initial)
        initial.grab_focus()
    box.add(Gtk.Label(label='↑ ↓  Choose      Return  Switch      Esc  Close' if clients else 'Esc  Close'))
    win.show_all()
    Gtk.main()


if __name__=='__main__':
    {'panels':panels,'about':about,'switch':switch,'leave':leave,'welcome':welcome}[sys.argv[1]]()
