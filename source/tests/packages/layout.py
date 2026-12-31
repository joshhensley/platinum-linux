"""Start a real customized panel, use the shipped GTK choices and verify recovery."""
import os
from pathlib import Path
import subprocess
import sys
import time

if Path.home() != Path('/home/test') or os.environ.get('DISPLAY') != ':79':
    raise SystemExit('Use the isolated package fixture')
sys.path.insert(0, '/usr/share/platinum')
import native
from native import panels, GLib, Gtk, appearance

def setprop(key, value):
    native.call('SetProperty','(ssv)',panels.CHANNEL,key,value)

def ints(*values):
    return GLib.Variant('av',[GLib.Variant('i',i) for i in values])

def respond(label, include=False):
    dialog, = [w for w in Gtk.Window.list_toplevels() if isinstance(w, Gtk.MessageDialog) and w.get_visible()]
    if include:
        toggle, = [w for w in dialog.get_message_area().get_children() if isinstance(w, Gtk.CheckButton)]
        assert toggle.get_label() == 'Include classic menu and Control Strip'
        toggle.set_active(True)
    button, = [b for b in dialog.get_action_area().get_children() if b.get_label()==label]
    button.clicked()
    return False

def gui(*steps):
    todo = iter(steps)
    def next_button():
        step = next(todo, None)
        if step is not None:
            respond(*step)
            GLib.idle_add(next_button)
        return False
    GLib.idle_add(next_button)
    native.preferences()

wm = subprocess.Popen(['xfwm4','--compositor=off'])
try:
    time.sleep(.6)
    setprop('/configver', GLib.Variant('i', 2))
    setprop('/panels', ints(1))
    setprop('/panels/panel-1/position',GLib.Variant('s','p=8;x=0;y=0'))
    setprop('/panels/panel-1/plugin-ids',ints(2))
    setprop('/plugins/plugin-2',GLib.Variant('s','clock'))
    custom = panels.FOLDER/'launcher-21'/'personal.desktop'
    custom.parent.mkdir(parents=True,exist_ok=True)
    custom.write_text('[Desktop Entry]\nType=Application\nName=Personal\nExec=true\n')
    original = custom.read_bytes()
    panels.switch(True)
    time.sleep(.8)
    gui(('Apply Platinum',True), ('Done',))
    assert panels.running() and not custom.exists()
    values = panels.current(native.call)
    assert values['/panels'].unpack() == [1,2]
    assert values['/plugins/plugin-1'].unpack() == 'applicationsmenu'
    assert values['/panels/panel-2/plugin-ids'].unpack() == [25,20,21,22,23,24,26]
    time.sleep(1)
    if Path('/checks-input/input_x11.py').exists():
        sys.path.insert(0, '/checks-input')
        from input_x11 import click, key, wait, Gdk
        click(10,9)
        key('Home')
        key('Return')
        for _ in range(30):
            wait(.1)
            active = Gdk.Screen.get_default().get_active_window()
            if active and 'About This Computer' in subprocess.check_output(
                    ['xprop','-id',str(active.get_xid()),'_NET_WM_NAME'],text=True):
                break
        else:
            raise AssertionError('The first classic menu item did not open About This Computer')
        key('Escape')
        print('PASS launched About This Computer from the classic menu',flush=True)
    for _ in range(2):
        subprocess.run([sys.executable,panels.HERE/'strip-toggle.py'], check=True)
    print('PASS packaged classic menu, live panel and Control Strip fold/unfold',flush=True)
    assert appearance.platinum_menu()
    chooser = appearance.Appearance()
    icon = str(panels.HERE/'menu/apple-color.svg')
    chooser.symbols[icon].set_active(True)
    assert chooser.finder_mode.get_sensitive()
    chooser.finder_mode.set_active(True)
    chooser.save()
    assert appearance.current(appearance.MENU_ICON) == icon
    assert not chooser.bar.get_active()
    chooser.bar.set_active(True)
    chooser.save()
    assert appearance.finder.enabled(), chooser.status.get_text()
    assert appearance.bar_enabled(), chooser.status.get_text()
    assert appearance.bar_running(panels.Gio.bus_get_sync(panels.Gio.BusType.SESSION, None))
    chooser.destroy()
    print('PASS native classic menu symbol replacement')
    appearance.change({appearance.THEME:'Platinum-Fern'})
    gui(('Restore My Panels',),('Done',))
    assert not appearance.BAR_ENTRY.exists()
    assert not appearance.bar_running(panels.Gio.bus_get_sync(panels.Gio.BusType.SESSION, None))
    print('PASS optional menu helper start, login entry and panel restore cleanup')
    assert appearance.current(appearance.THEME) == 'Platinum-Fern'
    assert custom.read_bytes() == original
    assert panels.current(native.call)['/panels/panel-1/size'].unpack()==43
    gui(('Classic Desktop…',),('Switch Layout',),('Done',))
    assert appearance.current(appearance.THEME) == 'Platinum-Fern'
    gui(('Restore Previous Settings',),('Done',))
    assert custom.read_bytes() == original and not panels.SAVE.exists()
    assert not appearance.finder.enabled()
    assert appearance.current(appearance.THEME) == 'Before'
    assert panels.current(native.call)['/panels'].unpack() == [1]
    # A partial channel write must roll back the launchers and restart the old panel.
    def fail_once(method, signature, *args):
        if method == 'SetProperty' and args[1] == '/plugins/plugin-25':
            raise GLib.Error('Injected panel failure')
        return native.call(method, signature, *args)
    try:
        panels.activate(fail_once)
    except GLib.Error as exc:
        assert 'Injected panel failure' in str(exc)
    else:
        raise AssertionError('Expected a panel write failure')
    assert panels.running() and custom.read_bytes() == original and not panels.SAVE.exists()
    assert panels.current(native.call)['/panels'].unpack() == [1]
    print('PASS rollback after interrupted panel write',flush=True)
    # Simulate process termination after the folder swap, bypassing the exception handler.
    original_call = native.call
    def interrupt(method, signature, *args):
        if method == 'SetProperty' and args[1] == '/plugins/plugin-25':
            raise SystemExit('interrupted')
        return original_call(method, signature, *args)
    native.call = interrupt
    try:
        native.update('classic')
    except SystemExit as error:
        assert str(error) == 'interrupted'
    finally:
        native.call = original_call
    assert panels.SAVE.exists() and not panels.running()
    assert native.status() == 'Restore needed'
    gui(('Restore Previous Settings',),('Done',))
    assert panels.running() and custom.read_bytes() == original and not panels.SAVE.exists()
    assert appearance.current(appearance.THEME) == 'Before'
    print('PASS recovery dialog after interruption with no running panel',flush=True)
    print('PASS original launchers, panel dimensions, accent retention and full restore',flush=True)
finally:
    panels.switch(False)
    wm.terminate()
    wm.wait(timeout=5)
