"""Exercise a local GTK menu, a CSD header and a modal dialog."""
from input_x11 import Gtk, Gdk, shot, wait, key
from pathlib import Path

provider = Gtk.CssProvider()
errors = []
provider.connect('parsing-error',lambda _,section,e:errors.append(str(e)))
provider.load_from_path('/repo/payload/themes/Platinum/gtk-3.0/gtk.css')
assert not errors,errors
w=Gtk.Window(title='Projects')
w.move(130,130)
w.set_default_size(410,230)
box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
w.add(box)
bar=Gtk.MenuBar()
box.pack_start(bar,False,False,0)
def item(parent,name):
    i=Gtk.MenuItem.new_with_mnemonic(name)
    parent.append(i)
    return i

def submenu(parent,name):
    i=item(parent,name)
    m=Gtk.Menu()
    i.set_submenu(m)
    return m

menu=submenu(bar,'_File')
new=item(menu,'_New Folder')
accel=Gtk.AccelGroup()
w.add_accel_group(accel)
new.add_accelerator('activate',accel,Gdk.KEY_n,Gdk.ModifierType.CONTROL_MASK,Gtk.AccelFlags.VISIBLE)
item(menu,'_Open')
item(menu,'Print').set_sensitive(False)
menu.append(Gtk.SeparatorMenuItem())
sub=submenu(menu,'Get _Info')
item(sub,'_General Information')
item(sub,'_Sharing')
for s in ['Edit','View','Special','Window','Help']:
    item(submenu(bar,s),'Preferences')
box.pack_start(Gtk.Label(label="Projects"),True,True,0)
w.show_all()
h=Gtk.Window()
h.move(505,280)
h.set_default_size(385,190)
title=Gtk.HeaderBar(title="Document information",show_close_button=True)
title.set_subtitle('Project notes — '+ 'Archive / '*14 + 'Draft')
h.set_titlebar(title)
h.add(Gtk.Label(label='Draft'))
h.show_all()
wait(.5)
print('Header and subtitle',title.get_allocated_height(),h.get_size())
assert title.get_allocated_height()>=26
shot('header')
w.present()
wait()
shot('windows')
key('F10')
key('Down')
assert menu.get_mapped()
key('End')
key('Right')
assert sub.get_mapped()
shot('submenu')
for _ in range(3):
    key('Escape')
assert not menu.get_mapped()
dialog=Gtk.Dialog(title='New Folder',transient_for=w,modal=True)
dialog.add_button('Cancel',Gtk.ResponseType.CANCEL)
dialog.add_button('Create',Gtk.ResponseType.OK)
dialog.set_default_response(Gtk.ResponseType.OK)
entry=Gtk.Entry(text='Untitled Folder',activates_default=True,margin=16)
dialog.get_content_area().add(entry)
result=[]
dialog.connect('response',lambda _,r:result.append(r))
dialog.show_all()
entry.grab_focus()
shot('dialog')
key('Return')
wait(.55)
assert result==[Gtk.ResponseType.OK],result
dialog.destroy()
print('PASS keyboard submenu, Escape and Return')
