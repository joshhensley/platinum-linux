"""On-demand GTK 3 preferences for an activated Platinum desktop."""
import fcntl
import tempfile
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import cairo
import finder
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib, Pango, Gio

HOME = Path.home()

def xdg(key, fallback):
    value = Path(os.getenv(key, ''))
    return value if value.is_absolute() else HOME/fallback


SYSTEM = Path(__file__).resolve().parent == Path('/usr/share/platinum')
DATA = Path('/usr/share') if SYSTEM else xdg('XDG_DATA_HOME', '.local/share')
STATE = xdg('XDG_STATE_HOME', '.local/state')/'platinum-theme'
RENDERING = xdg('XDG_CONFIG_HOME', '.config')/'fontconfig/conf.d/99-platinum-rendering.conf'


def rendering():
    if RENDERING.is_symlink() or any(p.is_symlink() for p in RENDERING.parents):
        return 'Custom'
    if not RENDERING.exists():
        return 'Smooth'
    if RENDERING.is_file() and RENDERING.read_bytes() == (DATA/'platinum/classic.conf').read_bytes():
        return 'Classic'
    return 'Custom'


def set_rendering(mode):
    if rendering() == 'Custom':
        raise ValueError('A custom rendering file already exists.')
    if mode == 'Smooth':
        RENDERING.unlink(missing_ok=True)
    elif mode == 'Classic' and not RENDERING.exists():
        RENDERING.parent.mkdir(parents=True, exist_ok=True)
        data = (DATA/'platinum/classic.conf').read_bytes()
        with tempfile.NamedTemporaryFile(dir=RENDERING.parent, delete=False) as tmp:
            tmp.write(data)
        try:
            os.link(tmp.name, RENDERING)
        finally:
            Path(tmp.name).unlink()


THEME = ('xsettings', '/Net/ThemeName')
ACCENTS = ('Classic', 'Lagoon', 'Fern', 'Ochre', 'Berry', 'Plum')
PICTURES = ('Mac OS Background','Quantum Foam','Cheetah Puma')
TILES = ('Weave', 'Graph', 'Tartan', 'Dunes', 'Confetti', 'Slate')


PRESETS = {'Classic Platinum': ('Classic','Weave'), 'Lagoon Grid': ('Lagoon','Graph'),
           'Highland': ('Fern','Tartan'), 'Evening': ('Plum','Slate')}
PROFILE_FILE = STATE/'appearance-profiles.json'


BODY = ('xsettings', '/Gtk/FontName')
TITLE = ('xfwm4', '/general/title_font')
LABEL_SIZE = ('xfce4-desktop', '/desktop-icons/font-size')
FONT_PRESETS = {
    'Platinum': ('Geneva 10px,Geneva,Barlow 7.5', 'Charcoal,Fira Sans 9', '7.5'),
    'Chicago': ('Geneva 10px,Geneva,Barlow 7.5', 'Chicago,Charcoal 9', '7.5'),
    'Smooth': ('Barlow Medium 9', 'Fira Sans Bold 9.75', '9'),
    'Large Text': ('Barlow Medium 12', 'Fira Sans Bold 12', '12'),
}


def valid_name(name):
    return (0 < len(name) <= 30 and name == name.strip() and name.isprintable()
            and not any(c in name for c in '/\\') and name not in ('.','..')
            and name.casefold() not in {n.casefold() for n in PRESETS})


def valid_choice(choice):
    return (isinstance(choice, list) and len(choice) in (2, 3)
            and choice[0] in ACCENTS and choice[1] in (None, *TILES, *PICTURES)
            and (len(choice) == 2 or choice[2] in tuple(FONT_PRESETS)))


def export_profile(path, name, choice):
    if not valid_name(name) or not valid_choice(choice):
        raise ValueError('Choose a saved profile first.')
    data = json.dumps(dict(format='Platinum-1', name=name, choice=choice), indent=2)
    # Create a new private file. Never overwrite a profile or follow a link.
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as out:
        out.write(data + '\n')


def import_profile(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Choose a local profile file.')
    with path.open('rb') as src:
        data = src.read(4097)
    if len(data) > 4096:
        raise ValueError('Profile exceeds 4 KiB.')
    try:
        item = json.loads(data.decode('utf-8'))
    except RecursionError as error:
        raise ValueError('Invalid profile structure.') from error
    if (not isinstance(item, dict) or set(item) != {'format', 'name', 'choice'}
            or item['format'] != 'Platinum-1' or not isinstance(item['name'], str)
            or not valid_choice(item['choice'])):
        raise ValueError('Invalid Platinum profile.')
    return item['name'], store_profile(item['name'], item['choice'])


def profiles():
    if PROFILE_FILE.is_symlink():
        raise ValueError('Refusing a linked profile file.')
    if not PROFILE_FILE.exists():
        return {}
    items = json.loads(PROFILE_FILE.read_text())
    if not isinstance(items,dict) or not all(
            valid_name(k) and valid_choice(v) for k,v in items.items()):
        raise ValueError('Invalid saved appearance profiles.')
    return items


def store_profile(name, choice, expected=None):
    if not valid_name(name):
        raise ValueError('Choose a unique name of 1–30 characters without slashes.')
    lock = os.open(STATE,os.O_RDONLY|os.O_DIRECTORY)
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        items = profiles()
        if choice is None:
            if name not in items or items[name]!=expected:
                raise ValueError('Profile changed. Reopen Appearance.')
            del items[name]
        else:
            if not valid_choice(choice):
                raise ValueError('Select a highlight color first.')
            if name.casefold() in {n.casefold() for n in items}:
                raise ValueError('This name is already in use.')
            items[name]=choice
        with tempfile.NamedTemporaryFile(dir=STATE,mode='w',delete=False) as out:
            temp=Path(out.name)
            try:
                json.dump(items,out,indent=2,sort_keys=True)
                out.flush()
                os.fsync(out.fileno())
                os.replace(temp,PROFILE_FILE)
            finally:
                temp.unlink(missing_ok=True)
        return items
    finally:
        os.close(lock)


def theme(name):
    return 'Platinum' if name == 'Classic' else 'Platinum-' + name


def tile(name):
    return DATA/'backgrounds/Platinum'/(name+'.png')


def channel(key, *args):
    return subprocess.check_output(['xfconf-query','-c',key[0],'-p',key[1],*args],
                                   text=True, stderr=subprocess.STDOUT, timeout=5).rstrip()


def current(key):
    paths = channel((key[0], '/'), '-l').splitlines()
    return channel(key) if key[1] in paths else None


MENU_NAMES = dict(apple='Apple', suse='SUSE', ubuntu='Ubuntu', redhat='Red Hat',
                  debian='Debian', archlinux='Arch', fedora='Fedora', linuxmint='Linux Mint', gentoo='Gentoo')
BAR_ENTRY = xdg('XDG_CONFIG_HOME', '.config')/'autostart/platinum-menubar.desktop'
BAR_SCRIPT = DATA/'platinum/menubar.py'


def bar_entry():
    template = BAR_SCRIPT.with_suffix('.desktop').read_bytes()
    if SYSTEM:
        return template.split(b'Exec=')[0] + b'Exec=/usr/bin/python3 -B -Es /usr/share/platinum/menubar.py\n'
    return template


def bar_enabled():
    if BAR_ENTRY.is_symlink() or any(p.is_symlink() for p in BAR_ENTRY.parents):
        return None
    if not BAR_ENTRY.exists():
        return False
    if BAR_ENTRY.is_file() and BAR_ENTRY.read_bytes() == bar_entry():
        return True
    return None


def bar_running(bus):
    return bus.call_sync('org.freedesktop.DBus', '/org/freedesktop/DBus', 'org.freedesktop.DBus',
                         'NameHasOwner', GLib.Variant('(s)', ('com.notjoshing.Platinum.MenuBar',)),
                         None, Gio.DBusCallFlags.NONE, 2000, None).unpack()[0]


def set_bar(enabled):
    if bar_enabled() is None:
        raise ValueError('A custom menu bar startup entry already exists.')
    command = [sys.executable, '-B', '-Es', str(BAR_SCRIPT)]
    if not enabled:
        if bar_enabled():
            # Stop an existing helper even if its optional Python libraries were removed.
            bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
            if bar_running(bus):
                bus.call_sync('com.notjoshing.Platinum.MenuBar', '/com/notjoshing/Platinum/MenuBar',
                              'org.gtk.Actions', 'Activate', GLib.Variant('(sava{sv})', ('stop', [], {})),
                              None, Gio.DBusCallFlags.NO_AUTO_START, 2000, None)
            BAR_ENTRY.unlink(missing_ok=True)
        return
    spacer = current(('xfce4-panel', '/plugins/plugin-2'))
    valid_slot = spacer == 'platinum-menubar' or (
        spacer == 'separator' and current(('xfce4-panel','/plugins/plugin-2/expand')) == 'true')
    plugins = current(('xfce4-panel','/panels/panel-1/plugin-ids')) or ''
    if not platinum_menu() or not valid_slot or [int(n) for n in plugins.splitlines() if n.isdecimal()] != [1,2,3,4,5]:
        raise ValueError('The menu needs the original Platinum panel layout.')
    BAR_ENTRY.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=BAR_ENTRY.parent, delete=False) as tmp:
        tmp.write(bar_entry())
    try:
        os.link(tmp.name, BAR_ENTRY)
    finally:
        Path(tmp.name).unlink()
    try:
        proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            if proc.wait(timeout=.45) or not bar_running(Gio.bus_get_sync(Gio.BusType.SESSION, None)):
                raise ValueError('Check AT-SPI and libwnck support in your Xfce session.')
        except subprocess.TimeoutExpired:
            pass
    except Exception:
        BAR_ENTRY.unlink(missing_ok=True)
        raise


MENU_ICON = ('xfce4-panel','/plugins/plugin-1/button-icon')


def platinum_menu():
    return ((DATA/'platinum/menu').is_dir()
            and current(('xfce4-panel','/plugins/plugin-1')) == 'applicationsmenu'
            and current(('xfce4-panel','/plugins/plugin-1/custom-menu-file')) == str(DATA/'platinum/desktop.menu'))


def change(values):
    before = {k: current(k) for k in values}
    written = []
    try:
        for key, value in values.items():
            if before[key] == value:
                continue
            kind = 'int' if key[1].endswith('/image-style') else 'string'
            if key == LABEL_SIZE:
                kind = 'double'
            channel(key, '-n', '-t', kind, '-s', value)
            written.append(key)
    except (OSError, subprocess.SubprocessError):
        for key in reversed(written):
            if before[key] is None:
                channel(key, '-r')
            else:
                channel(key, '-s', before[key])
        raise


def managed():
    if SYSTEM:
        if not (STATE/'native.json').is_file():
            raise ValueError('Open Platinum in Settings Manager and choose Apply Platinum.')
        return True
    if not (STATE/'profile.json').is_file() or not (STATE/'installed.json').is_file():
        if Path('/usr/bin/platinum').is_file():
            raise ValueError('Open Platinum in Settings Manager to use the installed package.')
        raise ValueError('Open Platinum Setup from the extracted folder to activate your desktop.')
    receipt = json.loads((STATE/'installed.json').read_text())
    backup = json.loads((STATE/'profile.json').read_text())
    config = xdg('XDG_CONFIG_HOME', '.config')/'xfce4'
    if (receipt['data'], receipt['config']) != (str(DATA), str(config)):
        raise ValueError('Use the XDG paths from installation.')
    for part, name in [('theme','xsettings'), ('theme','xfwm4'), ('desktop','xfce4-desktop')]:
        if part in receipt['parts'] and f'xfconf/xfce-perchannel-xml/{name}.xml' not in backup:
            raise ValueError('The active profile is missing its original settings.')
    if 'theme' not in receipt['parts']:
        raise ValueError('Activate the Platinum theme first.')
    for name, digest in receipt['files'].items():
        if name.startswith(('themes/Platinum', 'backgrounds/Platinum/')) and (
                hashlib.sha256((DATA/name).read_bytes()).hexdigest() != digest):
            raise ValueError('Changed installation file: ' + name)
    return 'desktop' in receipt['parts']


def picture_preview(path):
    if not path.is_file():
        raise ValueError('Choose an existing local image.')
    info = GdkPixbuf.Pixbuf.get_file_info(str(path))
    if not info or not info[0] or info[0].get_name() not in ('jpeg','png'):
        raise ValueError('Choose a PNG or JPEG image.')
    return GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 960, 540, True).apply_embedded_orientation()


def paint(area, cr, color, pattern, picture=None):
    w, h = area.get_allocated_width(), area.get_allocated_height()
    if picture:
        cr.save()
        scale = max(w/picture.get_width(), h/picture.get_height())
        cr.translate((w-picture.get_width()*scale)/2, (h-picture.get_height()*scale)/2)
        cr.scale(scale,scale)
        Gdk.cairo_set_source_pixbuf(cr,picture,0,0)
        cr.paint()
        cr.restore()
    elif pattern:
        texture = cairo.SurfacePattern(pattern)
        texture.set_extend(cairo.EXTEND_REPEAT)
        cr.set_source(texture)
    else:
        cr.set_source_rgb(.79,.79,.79)
    if not picture:
        cr.paint()

    def box(x,y,width,height,hexcolor):
        cr.set_source_rgb(*(c/255 for c in bytes.fromhex(hexcolor)))
        cr.rectangle(x,y,width,height)
        cr.fill()

    # A life-size sample of a selected document and a striped title.
    x, y = (w-206)//2, (h-88)//2
    box(x+2,y+2,206,88,'222222')
    box(x,y,206,88,'000000')
    box(x+1,y+1,204,86,'DDDDDD')
    for i in range(6):
        box(x+6,y+5+i*2,194,1,'FFFFFF')
        box(x+6,y+6+i*2,194,1,'777777')
    box(x+5,y+22,196,61,'555555')
    box(x+6,y+23,194,59,'FFFFFF')
    box(x+17,y+30,172,21,color)
    cr.select_font_face('Charcoal', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(12)
    for text, baseline, value in [('Selected text',45,1), ('Desktop preview',70,0)]:
        cr.set_source_rgb(value,value,value)
        cr.move_to(x+24,y+baseline)
        cr.show_text(text)


def symbol_art(path, pixels):
    # Keep the original 16px Apple on 1x panels. Larger previews and
    # high-density panels use the same scalable artwork.
    if pixels > 16 and path.name in ('apple-black.svg', 'apple-color.svg'):
        return path.parent/'hires'/path.name
    return path


def symbol_preview(path, size):
    """Rasterize the SVG at the display's pixel density without enlarging the button."""
    def render(image, *_):
        scale = image.get_scale_factor()
        pixels = size * scale
        pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), pixels, pixels, True)
        image.set_from_surface(Gdk.cairo_surface_create_from_pixbuf(pixbuf, scale, None))

    image = Gtk.Image()
    image.connect('notify::scale-factor', render)
    render(image)
    return image


class Appearance(Gtk.Window):
    def __init__(self):
        super().__init__(title='Platinum Appearance')
        self.connect('key-press-event',self.on_key)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_resizable(False)
        self.set_border_width(8)
        desktop = managed()
        self.loading = False
        self.font_dirty = False
        screen = self.get_screen()
        monitor = screen.get_monitor_plug_name(screen.get_primary_monitor()) if desktop else None
        self.wall = None
        if monitor and re.fullmatch(r'[\w .:+-]+',monitor):
            prefix = f'/backdrop/screen0/monitor{monitor}/workspace0/'
            self.wall = ('xfce4-desktop',prefix+'last-image')
            self.style = ('xfce4-desktop',prefix+'image-style')
        self.colors = {}
        for name in ACCENTS:
            file = 'palette.css' if name == 'Classic' else 'gtk.css'
            css = (DATA/'themes'/theme(name)/'gtk-3.0'/file).read_text()
            self.colors[name] = re.search(r'pt_select #([0-9A-Fa-f]{6});',css)[1]
        self.tiles = {n:cairo.ImageSurface.create_from_png(str(tile(n))) for n in TILES} if self.wall else {}
        layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6)
        self.add(layout)
        choices=Gtk.Box(spacing=6)
        layout.add(choices)
        self.profile=Gtk.ComboBoxText()
        self.profile.get_accessible().set_name('Appearance profile')
        choices.pack_start(self.profile,True,True,0)
        self.save_as=Gtk.Button.new_with_mnemonic('_Save As…')
        self.remove=Gtk.Button.new_with_mnemonic('De_lete…')
        for button in (self.save_as,self.remove):
            choices.add(button)
            button.connect('clicked',self.edit_profile)
        self.profile.connect('changed',self.load_profile)
        self.preview = Gtk.DrawingArea()
        self.preview.set_size_request(444,96)
        self.tabs = Gtk.Notebook()
        layout.add(self.tabs)
        self.page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin=6)
        self.tabs.append_page(self.page, Gtk.Label(label='Desktop'))
        self.page.add(self.preview)
        self.add_fonts()
        self.add_transfers()
        self.add_menu(desktop)
        self.accents = self.row(self.page, 'Highlight color', self.colors)
        self.patterns = self.row(self.page, 'Desktop pattern', self.tiles) if self.wall else {}
        self.picture = self.thumbnail = None
        if self.wall:
            line = Gtk.Box(spacing=8)
            self.page.add(line)
            browse = Gtk.Button.new_with_mnemonic('Choose _Picture…')
            browse.connect('clicked',self.browse)
            pictures = Gtk.MenuButton(label='_Wallpapers', use_underline=True)
            menu = Gtk.Menu()
            self.bundled = {}
            for name in PICTURES:
                item = Gtk.MenuItem(label=name)
                self.bundled[name] = item
                item.connect('activate',self.choose_bundled,name)
                menu.append(item)
            menu.show_all()
            pictures.set_popup(menu)
            line.add(pictures)
            line.add(browse)
            self.caption = Gtk.Label(xalign=0)
            self.caption.set_max_width_chars(23)
            self.caption.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
            line.pack_start(self.caption,True,True,0)
        self.preview.connect('draw', self.draw)
        self.status = Gtk.Label(xalign=0)
        self.status.set_line_wrap(True)
        self.status.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.status.set_max_width_chars(56)
        self.status.set_lines(2)
        self.status.set_ellipsize(Pango.EllipsizeMode.END)
        self.status.connect('notify::label', lambda label, _: label.set_tooltip_text(label.get_text()))
        self.tabs.connect('switch-page', self.page_hint)
        layout.add(self.status)
        actions = Gtk.Box(spacing=10)
        layout.add(actions)
        for label, callback in [('_Defaults',self.defaults),('_Close',lambda *_:self.destroy()),('_Apply',self.save)]:
            button = Gtk.Button.new_with_mnemonic(label)
            button.connect('clicked',callback)
            actions.pack_start(button, label=='_Defaults', label=='_Defaults',0)
            if label == '_Defaults':
                button.set_halign(Gtk.Align.START)
            if label == '_Apply':
                self.apply_button = button
                button.set_can_default(True)
                button.grab_default()
        self.applied_theme = current(THEME)
        self.applied_wall = None
        for name in ACCENTS:
            if theme(name) == self.applied_theme:
                self.accents[name].set_active(True)
        if self.wall:
            image, style = current(self.wall), current(self.style)
            self.applied_wall = (image, style)
            if image and style == '5':
                try:
                    self.select_picture(Path(image))
                except (ValueError, OSError, GLib.Error):
                    pass
            for name in TILES:
                if image == str(tile(name)) and style == '2':
                    self.patterns[name].set_active(True)
        self.changed()

        try:
            self.saved=profiles()
            self.list_profiles()
        except (ValueError,OSError) as error:
            self.saved={}
            self.list_profiles()
            self.profiles_ok=False
            self.save_as.set_sensitive(False)
            self.import_button.set_sensitive(False)
            self.status.set_text('Profiles unavailable. '+str(error))

    def page_hint(self, tabs, page, number):
        if self.apply_button.get_sensitive():
            self.status.set_text('Apply to keep your changes. Close to discard them.')
        elif number == 0 and self.wall:
            self.status.set_text('Backgrounds apply to workspace 1 on the primary display.')
        elif number == 2 and not self.export_button.get_sensitive():
            self.status.set_text('Choose a saved profile to export it.')
        else:
            self.status.set_text('')

    def add_menu(self, desktop):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=8)
        self.tabs.append_page(page, Gtk.Label(label='Menu'))
        self.menu_choice = None
        self.finder_mode = Gtk.CheckButton(label='Use a classic file manager layout')
        self.finder_start = False
        try:
            self.finder_start = finder.enabled()
            self.finder_mode.set_sensitive(finder.available() and desktop)
        except (OSError, ValueError, KeyError):
            self.finder_mode.set_sensitive(False)
        self.finder_mode.set_active(self.finder_start)
        self.finder_mode.set_tooltip_text('Open a new Thunar window to see the layout.')
        self.finder_mode.connect('toggled', lambda *_: self.changed())
        page.add(self.finder_mode)
        if not platinum_menu():
            hint = ('In Platinum, choose Classic Desktop…' if SYSTEM
                    else 'Activate the panel component in Platinum Setup')
            page.add(Gtk.Label(label=hint+'\nto use the top bar and choose its menu symbol.', xalign=0))
            return
        self.bar_start = bar_enabled()
        self.bar = Gtk.CheckButton(label='Show application menus in the top bar')
        self.bar.set_tooltip_text('Show commands from the active window. Local application menus remain available.')
        self.bar.set_active(bool(self.bar_start))
        self.bar.set_sensitive(self.bar_start is not None)
        self.bar.connect('toggled', lambda *_: self.changed())
        page.add(self.bar)
        self.menu_start = current(MENU_ICON)
        page.add(Gtk.Label(label='Top-left menu symbol', xalign=0))
        grid = Gtk.Grid(column_spacing=8, row_spacing=4, column_homogeneous=True)
        page.add(grid)
        self.symbols = {}
        group = None
        selected_symbol = self.menu_start
        for i, (slug, title) in enumerate(MENU_NAMES.items()):
            cell = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            grid.attach(cell, i%3, i//3, 1, 1)
            cell.add(Gtk.Label(label=title))
            row = Gtk.Box(spacing=3, homogeneous=True)
            cell.add(row)
            for variant in ('black','color'):
                path = DATA/'platinum/menu'/(slug+'-'+variant+'.svg')
                label = title+' · '+('Black' if variant=='black' else 'Rainbow' if slug=='apple' else 'Color')
                button = Gtk.RadioButton.new_from_widget(group)
                group = button
                button.set_mode(False)
                button.set_tooltip_text(label)
                button.get_accessible().set_name(label)
                button.set_size_request(-1, 40)
                preview = symbol_art(path, 32)
                button.add(symbol_preview(preview, 32))
                if self.menu_start == str(preview):
                    selected_symbol = str(path)
                row.add(button)
                self.symbols[str(path)] = button
        original = str(DATA/'platinum/mark.svg')
        default = Gtk.RadioButton.new_with_label_from_widget(group, 'Platinum computer')
        default.set_image(symbol_preview(original, 16))
        default.set_always_show_image(True)
        page.add(default)
        self.symbols[original] = default
        self.symbols.get(selected_symbol, default).set_active(True)
        # Clicking an already selected Apple can refresh its size after a
        # scale change. Opening the chooser never changes the panel.
        for path, button in self.symbols.items():
            button.connect('clicked', self.choose_menu, path)

    def choose_menu(self, button, path):
        if button.get_active():
            panel_path = str(symbol_art(Path(path), 16 * self.get_scale_factor()))
            self.menu_choice = panel_path if panel_path != self.menu_start else None
            self.changed()

    def add_fonts(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=12)
        self.tabs.append_page(page, Gtk.Label(label='Fonts'))
        self.font = Gtk.ComboBoxText()
        self.font.get_accessible().set_name('Typography preset')
        self.font.append('', 'Keep current fonts')
        for key in FONT_PRESETS:
            self.font.append(key, key)
        row = Gtk.Box(spacing=8)
        row.add(Gtk.Label(label='Font preset'))
        row.pack_start(self.font,True,True,0)
        page.add(row)
        row = Gtk.Box(spacing=8)
        row.add(Gtk.Label(label='Text rendering'))
        self.rendering = Gtk.ComboBoxText()
        self.rendering.get_accessible().set_name('Text rendering')
        self.original_rendering = rendering()
        for mode in ('Classic', 'Smooth', 'Custom'):
            if mode != 'Custom' or self.original_rendering == mode:
                self.rendering.append(mode, mode)
        self.rendering.set_active_id(self.original_rendering)
        self.rendering.set_sensitive(self.original_rendering != 'Custom')
        self.rendering.connect('changed', lambda _: self.changed())
        row.add(self.rendering)
        page.add(row)
        self.title_sample = Gtk.Label(label='Developer', xalign=0)
        self.text_sample = Gtk.Label(label='File    ADB Parser    Macintosh HD', xalign=0)
        self.font_details = Gtk.Label(xalign=0)
        self.font_details.set_ellipsize(Pango.EllipsizeMode.END)
        for sample in (self.title_sample, self.text_sample, self.font_details):
            page.add(sample)
        page.add(Gtk.Label(label='Classic sharpens Charcoal at 12px.\n'
                           'Smooth uses system font rendering.', xalign=0))
        self.active_fonts = current(BODY), current(TITLE)
        active = next((name for name, values in FONT_PRESETS.items()
                       if values[:2] == self.active_fonts), '')
        self.font.connect('changed', self.choose_font)
        self.loading = True
        self.font.set_active_id(active)
        self.loading = False
        self.font_dirty = False

    def choose_font(self, combo):
        key = combo.get_active_id()
        body, title = FONT_PRESETS[key][:2] if key else self.active_fonts
        for sample, value in [(self.title_sample,title), (self.text_sample,body)]:
            attrs = Pango.AttrList()
            attrs.insert(Pango.attr_font_desc_new(Pango.FontDescription.from_string(value or 'Sans 10')))
            sample.set_attributes(attrs)
        self.font_details.set_text('Window titles   ' + (title or 'System') +
                                   '\nControls           ' + (body or 'System'))
        self.font_dirty = bool(key) and (body, title) != self.active_fonts
        if not self.loading:
            self.profile.set_active(0)
            self.changed()

    def add_transfers(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=12)
        self.tabs.append_page(page, Gtk.Label(label='Profiles'))
        page.add(Gtk.Label(label='Save As… stores your highlight color, background\n'
                           'and font preset. Choose a pattern or bundled picture\n'
                           'to include it in a profile.', xalign=0))
        self.import_button = Gtk.Button.new_with_mnemonic('_Import Profile…')
        self.export_button = Gtk.Button.new_with_mnemonic('_Export Profile…')
        for button in (self.import_button, self.export_button):
            button.connect('clicked', self.transfer)
            page.add(button)
        page.add(Gtk.Label(label='Share saved profiles as JSON. Import adds a profile\n'
                           'to the list and previews it on the Desktop tab.', xalign=0))

    def transfer(self, button):
        importing = button is self.import_button
        action = Gtk.FileChooserAction.OPEN if importing else Gtk.FileChooserAction.SAVE
        title = 'Import' if importing else 'Export'
        dialog = Gtk.FileChooserDialog(title=title+' Profile', transient_for=self, action=action)
        dialog.add_buttons('_Cancel', Gtk.ResponseType.CANCEL, '_'+title, Gtk.ResponseType.OK)
        dialog.set_local_only(True)
        name = self.profile.get_active_id()
        if not importing:
            dialog.set_current_name(name+'.json')
        try:
            if dialog.run() != Gtk.ResponseType.OK or not dialog.get_filename():
                return
            path = Path(dialog.get_filename())
            if importing:
                name, self.saved = import_profile(path)
                self.list_profiles(name)
                self.tabs.set_current_page(0)
                self.status.set_text('Imported '+name+'.')
            else:
                export_profile(path, name, self.saved[name])
                self.status.set_text('Exported '+name+'.')
        except (ValueError, OSError) as error:
            self.status.set_text(str(error))
        finally:
            dialog.destroy()

    def list_profiles(self, name=None):
        self.profile.remove_all()
        self.profile.append('', 'Choose a profile…')
        for key in [*PRESETS,*sorted(self.saved)]:
            self.profile.append(key,key)
        self.profile.set_active_id(name or '')

    def load_profile(self, combo):
        name=combo.get_active_id()
        self.remove.set_sensitive(name in self.saved)
        self.export_button.set_sensitive(name in self.saved)
        if name:
            accent, pattern, *font = (PRESETS if name in PRESETS else self.saved)[name]
            self.loading = True
            try:
                self.accents[accent].set_active(True)
                self.picture = self.thumbnail = None
                if self.wall:
                    self.caption.set_text('')
                for key,button in self.patterns.items():
                    button.set_active(key == pattern)
                if self.wall and pattern in PICTURES:
                    self.choose_bundled(None, pattern)
                self.font.set_active_id(font[0] if font else 'Platinum')
                self.changed()
            finally:
                self.loading = False
            if self.apply_button.get_sensitive():
                self.status.set_text('Previewing '+name+'. Choose Apply to use it.')

    def edit_profile(self, button):
        deleting=button is self.remove
        name=self.profile.get_active_id()
        title='Delete profile' if deleting else 'Save profile'
        dialog=Gtk.Dialog(title=title,transient_for=self,modal=True)
        dialog.set_border_width(10)
        dialog.add_button('Cancel',Gtk.ResponseType.CANCEL)
        dialog.add_button('Delete' if deleting else 'Save',Gtk.ResponseType.OK)
        dialog.set_default_response(Gtk.ResponseType.CANCEL if deleting else Gtk.ResponseType.OK)
        area=dialog.get_content_area()
        area.add(Gtk.Label(label='Delete “'+name+'”?' if deleting else 'Name this desktop and font selection'))
        if not deleting:
            entry=Gtk.Entry(max_length=30,activates_default=True)
            entry.get_accessible().set_name('Profile name')
            area.add(entry)
        dialog.show_all()
        try:
            if dialog.run()!=Gtk.ResponseType.OK:
                return
            if deleting:
                self.saved=store_profile(name,None,self.saved[name])
                self.list_profiles()
                self.status.set_text('Profile deleted. Desktop unchanged.')
            else:
                name=entry.get_text().strip()
                choice = [selected(self.accents), self.bundled_name() or selected(self.patterns)]
                font = self.font.get_active_id()
                if font and font != 'Platinum':
                    choice.append(font)
                self.saved = store_profile(name, choice)
                self.list_profiles(name)
                self.status.set_text('Saved '+name+'.')
        except (ValueError,OSError) as error:
            self.status.set_text(str(error))
        finally:
            dialog.destroy()

    def on_key(self, widget, event):
        if event.keyval == Gdk.KEY_Escape:
            self.destroy()
            return True
        return False

    def row(self, layout, title, choices):
        label = Gtk.Label(xalign=0)
        label.set_markup('<b>'+title+'</b>')
        layout.add(label)
        row = Gtk.Box(spacing=5, homogeneous=True)
        layout.add(row)
        buttons = {}
        for name, sample in choices.items():
            button = Gtk.ToggleButton()
            button.set_tooltip_text(name)
            button.get_accessible().set_name(name)
            content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=3,margin=3)
            swatch = Gtk.DrawingArea()
            swatch.set_size_request(46,22)
            swatch.connect('draw',paint_swatch,sample)
            content.add(swatch)
            content.add(Gtk.Label(label=name))
            button.add(content)
            row.add(button)
            buttons[name] = button
            button.connect('toggled',self.choose,buttons)
        return buttons

    def browse(self, *_):
        dialog = Gtk.FileChooserDialog(title='Desktop Picture', transient_for=self,
                                       action=Gtk.FileChooserAction.OPEN)
        dialog.add_buttons('_Cancel',Gtk.ResponseType.CANCEL,'_Open',Gtk.ResponseType.OK)
        dialog.set_default_response(Gtk.ResponseType.OK)
        dialog.set_local_only(True)
        images = Gtk.FileFilter()
        images.set_name('PNG or JPEG')
        for mime in ('image/png','image/jpeg'):
            images.add_mime_type(mime)
        dialog.add_filter(images)
        try:
            if dialog.run()==Gtk.ResponseType.OK and dialog.get_filename():
                self.select_picture(Path(dialog.get_filename()))
        except (ValueError, OSError, GLib.Error) as error:
            self.status.set_text('Cannot preview picture. '+str(error))
        finally:
            dialog.destroy()

    def choose_bundled(self, _, name):
        try:
            self.select_picture(DATA/'backgrounds/Platinum'/(name+'.jpg'))
        except (ValueError, OSError, GLib.Error) as error:
            self.status.set_text('Cannot preview picture. '+str(error))

    def select_picture(self,path):
        preview = picture_preview(path)
        if not self.loading and self.profile.get_active_id():
            self.profile.set_active(0)
        for button in self.patterns.values():
            button.set_active(False)
        self.picture, self.thumbnail = path, preview
        self.caption.set_text(self.bundled_name() or path.name)
        self.changed()

    def choose(self, button, group):
        if group is self.patterns and button.get_active():
            self.picture = self.thumbnail = None
            self.caption.set_text('')
        if self.profile.get_active_id() and not self.loading:
            self.profile.set_active(0)
        if button.get_active():
            for other in group.values():
                if other is not button:
                    other.set_active(False)
        self.changed()

    def bundled_name(self):
        if self.picture and self.picture.parent == DATA/'backgrounds/Platinum':
            for name in PICTURES:
                if self.picture.name == name+'.jpg':
                    return name
        return None

    def changed(self):
        if not getattr(self, 'profiles_ok', True):
            reason = 'Saved profiles are unavailable.'
        elif not selected(self.accents):
            reason = 'Choose a highlight color before saving a profile.'
        elif self.picture and not self.bundled_name():
            reason = 'Choose a pattern or a bundled wallpaper to save a profile.'
        elif not self.font.get_active_id():
            reason = 'Choose a font preset before saving a profile.'
        else:
            reason = None
        self.save_as.set_sensitive(reason is None)
        self.save_as.set_tooltip_text(reason)
        self.preview.queue_draw()
        changed = (self.finder_changed() or self.bar_changed() or self.menu_choice is not None
                   or self.rendering.get_active_id() != self.original_rendering
                   or self.font_dirty or bool(self.desktop_changes()))
        self.apply_button.set_sensitive(changed)
        self.page_hint(self.tabs, None, self.tabs.get_current_page())

    def desktop_changes(self):
        # Editing a menu or font must leave separately changed Xfce settings alone.
        values = {}
        accent = selected(self.accents)
        if accent and theme(accent) != self.applied_theme:
            values[THEME] = theme(accent)
        pattern = selected(self.patterns)
        if self.picture:
            wallpaper = (str(self.picture), '5')
        elif pattern:
            wallpaper = (str(tile(pattern)), '2')
        else:
            return values
        if wallpaper != self.applied_wall:
            values[self.wall], values[self.style] = wallpaper
        return values

    def draw(self, area, cr):
        accent = selected(self.accents)
        paint(area,cr,self.colors.get(accent,self.colors['Classic']),self.tiles.get(selected(self.patterns)),self.thumbnail)

    def finder_changed(self):
        return self.finder_mode.get_sensitive() and self.finder_mode.get_active() != self.finder_start

    def bar_changed(self):
        return hasattr(self,'bar') and self.bar.get_sensitive() and self.bar.get_active() != self.bar_start

    def defaults(self, *_):
        self.profile.set_active(0)
        if self.finder_mode.get_sensitive():
            self.finder_mode.set_active(False)
        if hasattr(self, 'symbols'):
            self.bar.set_active(False)
            self.symbols[str(DATA/'platinum/mark.svg')].set_active(True)
        if self.rendering.get_sensitive():
            self.rendering.set_active_id('Classic')
        self.font.set_active_id('Platinum')
        self.accents['Classic'].set_active(True)
        if self.wall:
            self.choose_bundled(None, PICTURES[0])
        self.changed()

    def stop_centering(self):
        if self.get_visible():
            self.set_position(Gtk.WindowPosition.NONE)
        return False

    def save(self, *_):
        try:
            desktop = managed()
            values = self.desktop_changes()
            if self.wall in values and not desktop:
                raise ValueError('Reopen Platinum to refresh the desktop settings.')
            if self.wall in values and self.picture:
                picture_preview(self.picture)
            if self.font_dirty:
                body, title, size = FONT_PRESETS[self.font.get_active_id()]
                values[BODY] = body
                values[TITLE] = title
                if desktop:
                    values[LABEL_SIZE] = size
            if self.menu_choice:
                if not platinum_menu() or current(MENU_ICON) != self.menu_start:
                    raise ValueError('The panel changed. Reopen Platinum to choose a menu symbol.')
                values[MENU_ICON] = self.menu_choice
            mode = self.rendering.get_active_id()
            switched = mode != self.original_rendering
            finder_change = self.finder_changed()
            if finder_change and (not desktop or finder.enabled() != self.finder_start):
                raise ValueError('The file manager settings changed. Reopen Platinum to update them.')
            move = self.bar_changed()
            if move:
                if not platinum_menu() or bar_enabled() != self.bar_start:
                    raise ValueError('The panel changed. Reopen Platinum to update it.')
                set_bar(self.bar.get_active())
            finder_applied = False
            try:
                if finder_change:
                    finder.set_enabled(self.finder_mode.get_active())
                    finder_applied = True
                if switched:
                    set_rendering(mode)
                change(values)
            except Exception:
                if finder_applied:
                    finder.set_enabled(self.finder_start)
                if move:
                    set_bar(self.bar_start)
                if switched:
                    set_rendering(self.original_rendering)
                raise
            if self.menu_choice:
                self.menu_start = self.menu_choice
                self.menu_choice = None
            if THEME in values:
                self.applied_theme = values[THEME]
            if self.wall in values:
                self.applied_wall = (values[self.wall], values[self.style])
            if move:
                self.bar_start = self.bar.get_active()
            if finder_change:
                self.finder_start = self.finder_mode.get_active()
            self.original_rendering = mode
            if self.font_dirty:
                self.active_fonts = body, title
                self.font_dirty = False
                # Prevent a larger theme font from pushing Apply off the work area.
                self.set_position(Gtk.WindowPosition.CENTER_ALWAYS)
                GLib.timeout_add(350, self.stop_centering)
            self.changed()
            message = 'Applied.'
            if switched:
                message += ' Sign out and back in to refresh text.'
            if finder_change:
                message += ' Open a new Thunar window to see the layout.'
            self.status.set_text(message)
        except (ValueError, OSError, KeyError, GLib.Error, subprocess.SubprocessError) as error:
            self.status.set_text('Could not apply settings. '+str(error))


def selected(buttons):
    return next((name for name,button in buttons.items() if button.get_active()),None)


def paint_swatch(area,cr,sample):
    if isinstance(sample,str):
        cr.set_source_rgb(*(c/255 for c in bytes.fromhex(sample)))
    else:
        texture = cairo.SurfacePattern(sample)
        texture.set_extend(cairo.EXTEND_REPEAT)
        cr.set_source(texture)
    cr.paint()


if __name__ == '__main__':
    try:
        window = Appearance()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        dialog = Gtk.MessageDialog(message_type=Gtk.MessageType.ERROR, buttons=Gtk.ButtonsType.CLOSE,
                                   text='Could not open Platinum Appearance')
        dialog.format_secondary_text(str(error))
        dialog.run()
        sys.exit(1)
    window.connect('destroy', Gtk.main_quit)
    window.show_all()
    Gtk.main()
