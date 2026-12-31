"""Exercise installed Platinum in one fresh X11 preview. No simulated screenshots."""
from pathlib import Path
import os
from collections import Counter
import subprocess as sp

from input_x11 import Gtk, Gdk, key, move, click, wait, drag
import gi

gi.require_version("GdkX11", "3.0")
from gi.repository import GdkX11

root = Gdk.get_default_root_window()
screen = Gdk.Screen.get_default()
s = root.get_scale_factor()
W, H = root.get_width(), root.get_height()
out = Path('/out')
log = []
folders = []


def record(*args):
    line = ' '.join(map(str, args))
    print(line, flush=True)
    log.append(line)


def query(*cmd):
    return sp.check_output(cmd, text=True, timeout=8).strip()


def title(window):
    return query('xprop', '-id', str(window.get_xid()), '_NET_WM_NAME')


def geometry(window):
    _, x, y = window.get_origin()
    _,_,width,height = window.get_geometry()
    return x, y, width, height


def capture(name):
    wait(.20)
    buf = Gdk.pixbuf_get_from_window(root, 0, 0, W, H)
    assert (buf.get_width(), buf.get_height()) == (W*s, H*s)
    # Clock digits vary with the test time. Keep launcher and switcher visible.
    buf.new_subpixbuf((W-111)*s, 1*s, 88*s, 17*s).fill(0xDDDDDDFF)
    # The asynchronous folder loading glyph is independent of the skin.
    for i, (x,y,w,h) in enumerate(folders):
        if name == 'shaded' and i == 1:
            continue
        buf.new_subpixbuf((x+w-25)*s, (y+2)*s, 19*s, 16*s).fill(0xDDDDDDFF)
    buf.savev(str(out/(name+'.png')), 'png', [], [])
    return buf


def launcher_check():
    for panel, ids in [(1, range(1, 6)), (2, [25, *range(20, 25), 26])]:
        value = query('xfconf-query', '-c', 'xfce4-panel', '-p', f'/panels/panel-{panel}/plugin-ids')
        assert [int(n) for n in value.splitlines() if n.isdecimal()] == list(ids), value
    rects = [geometry(w) for w in screen.get_window_stack()]
    assert len([r for r in rects if r == (0, 0, W, 20)]) == 1, rects
    record('Panel plugins 1–5, 25, 20–24, 26 and top bar verified')


def folder(path, left, top):
    sp.Popen(['thunar', str(path)])
    for _ in range(35):
        wait(.1)
        w = screen.get_active_window()
        if w and path.name in title(w):
            break
    else:
        raise AssertionError('Thunar window missing: '+path.name)
    wait(.65)
    # Size the open folder to G09's 288px specimen without overwriting preferences.
    w.resize(600,288)
    wait(.3)
    x, y, width, height = geometry(w)
    top = min(top,H-height-30)
    # Xfwm uses fixed bitmap decorations. Use the measured top extent for moves.
    f = w.get_frame_extents()
    offset = max(1, (y-f.y)//2)
    drag(((x+120)*s, (y-offset)*s), ((left+120)*s, (top-offset)*s))
    wait(.2)
    x, y, width, height = geometry(w)
    title_height = y-w.get_frame_extents().y
    record(path.name, (x,y,width,height), 'title physical pixels', title_height*s)
    assert title_height == 22, 'Wrong Xfwm frame scale'
    folders.append((x,y,width,height))
    assert 0 <= x and x+width <= W and 20 <= y and y+height <= H, geometry(w)
    return w


def selected_ink(buf, win):
    # Upper-left icon name. Count foreground and selection pixels together.
    x, y, _, _ = geometry(win)
    area = buf.new_subpixbuf((x+6)*s, (y+87)*s, 70*s, 19*s)
    raw = area.get_pixels()
    n, stride = area.get_n_channels(), area.get_rowstride()
    dark = light = 0
    for row in range(area.get_height()):
        for i in range(row*stride, row*stride+n*area.get_width(), n):
            r,g,b = raw[i:i+3]
            dark += r < 110 and g < 110 and b < 190
            light += min(r,g,b) > 234
    record('Selection dark / light', dark, light)
    assert dark > 180*s*s and light > 12*s*s


record('Logical geometry', W, H, 'scale', s)
if Path.home().joinpath('.local/share/fonts/Platinum/Geneva10px').is_dir():
    from gi.repository import Pango
    name = Gtk.Settings.get_default().get_property('gtk-font-name')
    layout = Gtk.Label().create_pango_layout('ADB Parser')
    layout.set_font_description(Pango.FontDescription.from_string(name))
    actual = layout.get_iter().get_run().item.analysis.font.describe()
    record('GTK font', name, 'resolved', actual.to_string())
    assert actual.get_family() == 'Geneva 10px'
assert s == int(os.environ['GDK_SCALE'])
for prop in ('misc-always-show-tabs','last-image-preview-visible','misc-open-new-windows-in-split-view','misc-small-toolbar-icons'):
    assert query('xfconf-query','-c','thunar','-p','/'+prop) == ('true' if prop=='misc-small-toolbar-icons' else 'false')
record('PASS compact Thunar preferences')
settings = Gtk.Settings.get_default()
assert settings.get_property('gtk-theme-name') == settings.get_property('gtk-icon-theme-name') == 'Platinum'
theme = Gtk.IconTheme.get_default()
icons = {line[5:] for path in Path('/usr/share/applications').glob('*.desktop')
         for line in path.read_text(errors='replace').splitlines()
         if line.startswith(('Icon=org.xfce.', 'Icon=xfsm-logout'))}
assert 'org.xfce.thunar' in icons and 'org.xfce.settings.appearance' in icons
for name in icons | {'folder','text-x-generic','user-trash','drive-harddisk','go-previous','go-next'}:
    info = theme.lookup_icon_for_scale(name,32,s,Gtk.IconLookupFlags.FORCE_SIZE)
    assert info and '/Platinum/' in info.get_filename(), name
    assert info.load_icon().get_width() == 32*s
record(f'PASS six critical GTK icons and {len(icons)} Xfce launcher names resolved and decoded')
launcher_check()
parent = Path.home()/'Infinite HD'
child = parent/'Developer'
child.mkdir(parents=True)
for space, names in ((parent, ['Applications', 'Documents', 'Games', 'Graphics', 'Library']),
                       (child, ['ADB Parser', 'Amend', 'Appearance SDK', 'Utilities'])):
    for name in names:
        (space/name).mkdir()
long_name = 'Quarterly overview — Montréal résumés and production drawings, revision 014.txt'
(child/long_name).write_text('Preview only')
move((W-7)*s,(H-50)*s)
back = folder(parent, max(15,(W-800)//4), 66)
bx, by, _, _ = geometry(back)
click((bx+40)*s,(by+70)*s)
active = capture('active')
front = folder(child, max(100,(W-640)*2//3), min(231,H-340))
fx, fy, fw, fh = geometry(front)
click((fx+40)*s,(fy+70)*s)
move((W-8)*s,(H-8)*s)
overlap = capture('overlap')
assert screen.get_active_window().get_xid() == front.get_xid() != back.get_xid()
assert bx < fx < bx+back.get_width() and by < fy < by+back.get_height()
selected_ink(active,back)
selected_ink(overlap,back)
selected_ink(overlap,front)

# Double-click the title away from controls and verify both state changes.
def shaded():
    return '_NET_WM_STATE_SHADED' in query('xprop','-id',str(front.get_xid()),'_NET_WM_STATE')

title_y = (fy + front.get_frame_extents().y) * s // 2
click((fx + 110)*s, title_y, 2)
assert shaded()
capture('shaded')
wait(.5)
click((fx + 110)*s, title_y, 2)
assert not shaded()
record('PASS shade and restore')

# A long display name may ellipsize. Access its entire text with Rename.
key('End')
key('F2')
wait(.45)
rename = screen.get_active_window()
record('Rename',title(rename),geometry(rename))
assert rename.get_xid() != front.get_xid() and 'Rename' in title(rename)
rx,ry,rw,rh = geometry(rename)
assert rx >= 0 and ry >= 20 and rx+rw <= W and ry+rh <= H
key('Control_L','a')
key('Control_L','c')
assert Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).wait_for_text() == long_name
capture('long-name')
key('Escape')
wait(.4)
assert (child/long_name).exists()
# Keep a folder selected so the free-space counter and host file handlers
# do not introduce unrelated differences in the status bar and File menu.
click((fx+40)*s,(fy+70)*s)
move((W-8)*s,(H-8)*s)

# Real application menu, reached entirely from the keyboard.
key('F10')
key('Down')
menu = capture('menu')
def selected_area(image):
    # Inspect the first dropdown row below File, independent of keyboard accelerators.
    rect = image.new_subpixbuf(fx*s, (fy+20)*s, 175*s, 24*s)
    data = rect.get_pixels()
    colors = Counter()
    for y in range(rect.get_height()):
        i = y*rect.get_rowstride()
        for x in range(i,i+rect.get_width()*rect.get_n_channels(),rect.get_n_channels()):
            colors[data[x:x+3]] += 1
    return colors[bytes.fromhex('333399')]

assert selected_area(menu) - selected_area(overlap) > 600*s*s, 'No File highlight'
key('Escape')
key('Escape')
assert screen.get_active_window().get_xid() == front.get_xid()
# The second Escape also clears selection in Thunar, which would expose
# the volatile free space field. Restore a stable selection after the menu.
key('Home')
wait(.3)

# Missing-printer fixture, leaving CUPS and real printers untouched.
dialog = Gtk.Dialog(title='Page Setup', modal=True)
dialog.set_position(Gtk.WindowPosition.CENTER)
dialog.add_button('OK',Gtk.ResponseType.OK)
dialog.set_default_response(Gtk.ResponseType.OK)
message = Gtk.Label(label='Page Setup needs a printer.\nSelect an available printer in Settings,\nthen try again.',margin=16,xalign=0)
dialog.get_content_area().add(message)
responses = []
dialog.connect('response', lambda w,r: responses.append(r))
dialog.show_all()
dialog.present()
wait(.4)
assert message.get_layout().get_line_count() == 3
assert message.get_layout().get_pixel_size()[0] <= message.get_allocated_width()
capture('dialog')
key('Return')
wait(.4)
assert responses == [Gtk.ResponseType.OK]
dialog.destroy()
error = Gtk.MessageDialog(message_type=Gtk.MessageType.ERROR, buttons=Gtk.ButtonsType.OK,
                          text='Page Setup needs a printer.')
error.set_default_response(Gtk.ResponseType.OK)
error.set_position(Gtk.WindowPosition.CENTER)
error.show_all()
error.get_style_context().add_class("error")
stop = capture('error')
assert stop.get_pixels().count(bytes.fromhex('ff6666')) > 120*s*s
error.destroy()
wait(.3)
record('PASS complete long filename, keyboard navigation and alert default')

query('xfce4-panel', '--restart')
wait(2)
launcher_check()
move(12*s,H*s-1)
wait(.8)
rects = [geometry(w) for w in screen.get_window_stack()]
assert len([r for r in rects if r[0]==0 and r[1]==H-24 and 80<=r[2]<=320 and r[3]==24]) == 1,rects
move((W-15)*s,H*s//2)
opened = capture('strip')
def bottom(buf,x,w):
    region = buf.new_subpixbuf(x*s,(H-24)*s,w*s,24*s)
    raw, stride = region.get_pixels(), region.get_rowstride()
    return b''.join(raw[i*stride:i*stride+w*s*region.get_n_channels()] for i in range(24*s))
def toggle():
    click(9*s,(H-12)*s)
    move((W-15)*s,H*s//2)
    wait(.5)
toggle()
closed = capture('hidden')
assert bottom(closed,0,18) == bottom(opened,0,18)
assert bottom(closed,18,96) != bottom(opened,18,96)
# Verify the exposed area forwards clicks to the window beneath the folded dock.
probe = Gtk.Window(type=Gtk.WindowType.POPUP)
probe.set_default_size(64,24)
probe.move(28,H-24)
received = []
probe.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
probe.connect('button-press-event', lambda *_: received.append(True))
probe.show_all()
wait()
click(52*s,(H-12)*s)
assert received
probe.destroy()
wait()
toggle()
assert bottom(capture('unfolded'),0,64) == bottom(opened,0,64)
record('PASS clickable 18x24 tab and restored controls')
assert 'Theme parsing error' not in Path('/tmp/session.log').read_text()
record('PASS panel restart, strip reveal and collapse')
(out/'results.txt').write_text('\n'.join(log)+'\n')
