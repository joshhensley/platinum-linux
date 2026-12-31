"""Native toolkit file dialog, bypassing external desktop portals."""
import sys
import gi
version, action = sys.argv[1:]
gi.require_version('Gtk',version+'.0')
from gi.repository import Gtk, Gio, GLib
Gtk.init()
dialog=Gtk.FileChooserDialog(title='Open Document',action=Gtk.FileChooserAction.OPEN)
dialog.add_buttons('_Cancel',Gtk.ResponseType.CANCEL,'_Open',Gtk.ResponseType.ACCEPT)
dialog.set_default_response(Gtk.ResponseType.ACCEPT)
path='/home/test/Documents/Notes.txt'
if version=='4':
    dialog.set_file(Gio.File.new_for_path(path))
else:
    dialog.set_filename(path)
loop=GLib.MainLoop()
responses=[]
def done(widget,result):
    responses.append(result)
    loop.quit()
dialog.connect('response',done)
if version=='3':
    dialog.resize(860,540)
else:
    dialog.set_default_size(860,540)
dialog.present()
if version=="3":
    def fit():
        dialog.resize(860,540)
        dialog.move(100,80)
        return False
    GLib.timeout_add(300,fit)
GLib.timeout_add_seconds(12,loop.quit)
loop.run()
assert responses
if action=='open':
    assert responses[0]==Gtk.ResponseType.ACCEPT and dialog.get_file().get_path()==path, responses
else:
    assert responses[0] in (Gtk.ResponseType.CANCEL,Gtk.ResponseType.DELETE_EVENT), responses
dialog.destroy()
