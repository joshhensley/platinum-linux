"""Exercise GTK button callbacks, rollback and retry inside a disposable session."""
from pathlib import Path
import sys

if Path.home() != Path('/home/test'):
    raise SystemExit('Run in the package fixture')
sys.path.insert(0, '/usr/share/platinum')
import native
from native import Gtk, GLib, appearance

# Fail after some real writes. Check that both missing and existing properties return.
original = native.call
count = 0


def failing(method, *args):
    global count
    if method == 'SetProperty':
        count += 1
        if count == 10:
            raise GLib.Error('Fixture write failure')
    return original(method, *args)


native.call = failing
try:
    native.update('apply')
except GLib.Error as error:
    assert 'Fixture write failure' in str(error)
else:
    raise AssertionError('Failure was not exercised')
finally:
    native.call = original
assert not native.SAVE.exists() and appearance.current(appearance.THEME) == 'Before'


def respond(number, label, then=None):
    dialog, = [w for w in Gtk.Window.list_toplevels() if isinstance(w, Gtk.MessageDialog) and w.get_visible()]
    button = dialog.get_widget_for_response(number)
    assert button.get_label() == label
    if label == 'Apply Platinum':
        # This fixture starts xfsettingsd without a running panel.
        toggle, = [w for w in dialog.get_message_area().get_children() if isinstance(w, Gtk.CheckButton)]
        assert not toggle.get_sensitive() and button.get_sensitive()
        assert 'Start Xfce Panel' in dialog.props.secondary_text
    if label == 'Customize…':
        assert not dialog.get_widget_for_response(4).get_sensitive()
    if label == 'Restore Previous Settings':
        assert dialog.props.text == 'Finish restoring your desktop'
    button.clicked()
    if then:
        GLib.idle_add(respond, *then)
    return False


def customize():
    windows = [w for w in Gtk.Window.list_toplevels() if isinstance(w, appearance.Appearance)]
    if not windows:
        return True
    window, = windows
    assert window.rendering.get_active_id() == 'Classic'
    window.rendering.set_active_id('Smooth')
    window.save()
    assert appearance.rendering() == 'Smooth'
    window.rendering.set_active_id('Classic')
    window.accents['Plum'].set_active(True)
    window.save()
    assert appearance.rendering() == 'Classic'
    window.destroy()
    return False


GLib.idle_add(respond, Gtk.ResponseType.CANCEL, 'Cancel')
native.preferences()
assert not native.SAVE.exists() and appearance.current(appearance.THEME) == 'Before'
GLib.idle_add(respond, 2, 'Apply Platinum', (2, 'Done'))
native.preferences()
assert appearance.current(appearance.THEME) == 'Platinum'
GLib.idle_add(respond, 3, 'Customize…')
GLib.timeout_add(100, customize)
native.preferences()
assert appearance.current(appearance.THEME) == 'Platinum-Plum'


def fail_restore(method, *args):
    if method in ('ResetProperty', 'SetProperty'):
        raise GLib.Error('Fixture restore failure')
    return original(method, *args)


native.call = fail_restore
try:
    native.update('restore')
except GLib.Error as error:
    assert 'Fixture restore failure' in str(error)
else:
    raise AssertionError('Restore failure was not exercised')
finally:
    native.call = original
assert native.status() == 'Restore needed'
GLib.idle_add(respond, 1, 'Restore Previous Settings', (2, 'Done'))
native.preferences()
assert appearance.current(appearance.THEME) == 'Before' and not native.SAVE.exists()
assert native.status() == 'Inactive'
assert not appearance.RENDERING.exists()
print('PASS appearance-only activation without a panel and recovery after an interrupted restore')
print('PASS Classic / Smooth selection and removal on restore')
print('PASS GTK apply, accent, restore and injected write failure')
