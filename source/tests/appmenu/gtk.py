import sys
import gi
gi.require_version("Gtk","3.0")
from gi.repository import Gtk
header = sys.argv[1] == "header"
window = Gtk.Window(title="Header bar probe" if header else "GTK menu probe")
window.set_default_size(430,190)
window.connect("destroy",Gtk.main_quit)
box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
status = Gtk.Label(label="Waiting for action")
window.add(box)
menu = Gtk.Menu()
item = Gtk.MenuItem(label="Test action")
item.connect("activate",lambda *_:status.set_text("GTK action invoked"))
menu.append(item)
menu.show_all()
if header:
    bar = Gtk.HeaderBar(title="Header bar probe",show_close_button=True)
    button = Gtk.MenuButton(label="Options",popup=menu)
    bar.pack_start(button)
    window.set_titlebar(bar)
else:
    bar = Gtk.MenuBar()
    top = Gtk.MenuItem.new_with_mnemonic("_File")
    top.set_submenu(menu)
    bar.append(top)
    box.pack_start(bar,False,False,0)
box.pack_start(status,True,True,0)
window.show_all()
Gtk.main()
