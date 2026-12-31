"""Native GTK gallery and end-to-end input checks for the Xfce preview."""
import ctypes as C
import os
from pathlib import Path
import time

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk

if os.environ.get('DISPLAY') != ':79' or not Path('/out').is_dir() or os.getuid() != 1001:
    raise SystemExit('Please run via tests/xfce/preview')
assert Gtk.Settings.get_default().get_property("gtk-theme-name") == "Platinum"
provider = Gtk.CssProvider()
errors = []
provider.connect("parsing-error", lambda _,section,error:
                 errors.append(f"{section.get_file().get_path()}:{section.get_start_line()+1} {error}"))
provider.load_from_path(str(Path.home()/".local/share/themes/Platinum/gtk-3.0/gtk.css"))
assert not errors, errors

# Real X events through the disposable X server only.
x11 = C.CDLL('libX11.so.6')
xt = C.CDLL('libXtst.so.6')
x11.XOpenDisplay.restype = C.c_void_p
display = C.c_void_p(x11.XOpenDisplay(None))
assert display.value


def wait(seconds=.18):
    x11.XSync(display, 0)
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        time.sleep(.005)


def move(widget):
    x, y = widget.translate_coordinates(window, 0, 0)
    _, wx, wy = window.get_window().get_origin()
    xt.XTestFakeMotionEvent(display, -1, x+wx+widget.get_allocated_width()//2,
                            y+wy+widget.get_allocated_height()//2, 0)
    wait()


def button(number, down):
    xt.XTestFakeButtonEvent(display, number, int(down), 0)
    wait()


def capture(name):
    wait()
    root = Gdk.get_default_root_window()
    rect = window.get_window().get_frame_extents()
    pixels = Gdk.pixbuf_get_from_window(root, rect.x, rect.y, rect.width, rect.height)
    pixels.savev('/out/'+name+'.png', 'png', [], [])


def label(text):
    return Gtk.Label(label=text, xalign=0)


window = Gtk.Window(title="Appearance")
window.set_position(Gtk.WindowPosition.CENTER)
window.set_resizable(False)
outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=14)
window.add(outer)
tabs = Gtk.Notebook()
outer.pack_start(tabs, True, True, 0)
page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=12)
tabs.append_page(page, label("Appearance"))
for title in ("Desktop", "Fonts", "Options"):
    tabs.append_page(label(title), label(title))
line = Gtk.Box(spacing=10)
page.add(line)
line.add(label("Theme name:"))
entry = Gtk.Entry(text="Platinum")
line.pack_start(entry, True, True, 0)
save = Gtk.Button(label="Save As…")
line.add(save)
columns = Gtk.Box(spacing=16)
page.add(columns)
left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
columns.add(left)
left.add(label("Highlight color:"))
scroll = Gtk.ScrolledWindow()
scroll.set_overlay_scrolling(False)
scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.ALWAYS)
scroll.set_shadow_type(Gtk.ShadowType.IN)
scroll.set_size_request(176,128)
left.add(scroll)
choices = Gtk.ListBox()
scroll.add(choices)
for name in ("Lavender", "Blueberry", "Graphite", "Tangerine", "Sage", "Seafoam", "Rose",
             "Grape", "Cinnamon", "Sand", "Thistle", "Lime", "Poppy", "Aqua", "Olive", "Violet"):
    choices.add(label(name))
right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
columns.pack_start(right, True, True, 0)
right.add(label("Scroll arrows:"))
single = Gtk.RadioButton.new_with_label(None, "At opposite ends")
right.add(single)
paired = Gtk.RadioButton.new_with_label_from_widget(single, "Together at bottom")
paired.set_active(True)
right.add(paired)
right.add(Gtk.Separator())
for name,active,sensitive in [('Double-click to collapse', True, True),
                              ('Smooth scrolling', False, True),
                              ('Play sound effects', False, False)]:
    check = Gtk.CheckButton(label=name, active=active, sensitive=sensitive)
    right.add(check)
page.add(Gtk.Separator())
values = Gtk.Grid(column_spacing=10, row_spacing=4)
page.add(values)
values.attach(label('Tracking speed:'),0,0,1,1)
speed = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,0,10,1)
speed.set_draw_value(False)
speed.set_value(6)
speed.set_hexpand(True)
values.attach(speed,1,0,1,1)
values.attach(label('Progress:'),0,1,1,1)
values.attach(Gtk.ProgressBar(fraction=.66, valign=Gtk.Align.CENTER),1,1,1,1)
actions = Gtk.Box(spacing=10)
outer.add(actions)
actions.add(Gtk.Button(label="Revert", sensitive=False))
apply = Gtk.Button(label="Apply", can_default=True)
actions.pack_end(apply, False, False, 0)
actions.pack_end(Gtk.Button(label="Cancel"), False, False, 0)
apply.grab_default()
window.show_all()
window.present()
wait(.5)
choices.select_row(choices.get_row_at_index(0))
entry.grab_focus()
entry.select_region(0,0)
assert entry.has_focus() and apply.has_default()
capture("normal")

tab = x11.XKeysymToKeycode(display,Gdk.KEY_Tab)
for down in (1,0):
    xt.XTestFakeKeyEvent(display,tab,down,0)
wait()
assert save.has_focus() and window.get_focus_visible()
capture("keyboard")
move(save)
button(1,True)
assert save.get_state_flags() & Gtk.StateFlags.ACTIVE
capture("pressed")
button(1,False)
assert not (save.get_state_flags() & Gtk.StateFlags.ACTIVE)
move(choices.get_row_at_index(2))
button(1,True)
button(1,False)
assert choices.get_selected_row().get_index()==2
capture("selected")
adj = scroll.get_vadjustment()
before = adj.get_value()
for _ in range(2):
    button(5,True)
    button(5,False)
assert adj.get_value() > before
capture("scrolled")
result = (f"GTK {Gtk.MAJOR_VERSION}.{Gtk.MINOR_VERSION}.{Gtk.MICRO_VERSION}\n"
          "PASS Platinum loaded with zero CSS parsing errors\n"
          "PASS Default action, Tab from entry to Save As, focus visible\n"
          "PASS Press and release, selection moved from row 0 to row 2\n"
          f"PASS Wheel changed vertical offset from {before:.1f} to {adj.get_value():.1f}\n")
print(result)
Path('/out/results.txt').write_text(result)
window.destroy()
x11.XCloseDisplay(display)
