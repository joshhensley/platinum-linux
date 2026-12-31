"""Per-user appearance preferences for system-wide Platinum installations."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sys
import subprocess

import gi
gi.require_version('GdkX11', '3.0')
import appearance
import core
import panels
import finder
from appearance import Gtk, Gdk, GLib
from gi.repository import Gio, GdkX11

SAVE = core.STATE/'native.json'
ERRORS = (OSError, GLib.Error, ValueError, subprocess.SubprocessError)


def call(method, signature, *args):
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    return bus.call_sync('org.xfce.Xfconf', '/org/xfce/Xfconf', 'org.xfce.Xfconf',
                         method, GLib.Variant(signature, args), None,
                         Gio.DBusCallFlags.NONE, 5000, None)


def encode(item):
    kind, value = item if isinstance(item, tuple) else ('string', item)
    if kind == 'bool':
        value = value == 'true'
    return GLib.Variant(dict(string='s', bool='b', int='i', uint='u', double='d')[kind], value)


def capture(channel, key):
    if call('PropertyExists', '(ss)', channel, key).unpack()[0]:
        return call('GetProperty', '(ss)', channel, key).get_child_value(0).get_variant().print_(True)
    return None


def restore():
    # Keep the snapshot until every property has been restored, including on retry.
    saved = json.loads(SAVE.read_text())
    if saved['active']:
        saved['active'] = False
        core.write(SAVE, json.dumps(saved).encode(), 0o600)
    finder.set_enabled(False)
    for channel, key, text in reversed(saved['values']):
        if text is None and (channel, key) == ('xfwm4', '/general/button_layout'):
            # Older receipts may lack a layout. Resetting this live crashes xfsettingsd.
            defaults = Path('/usr/share/xfwm4/defaults')
            layout = 'O|SHMC'
            if defaults.is_file():
                layout = next((line.partition('=')[2] for line in defaults.read_text().splitlines()
                               if line.startswith('button_layout=')), layout)
            text = GLib.Variant('s', layout).print_(True)
        if text is None:
            if call('PropertyExists', '(ss)', channel, key).unpack()[0]:
                call('ResetProperty', '(ssb)', channel, key, False)
        else:
            call('SetProperty', '(ssv)', channel, key, GLib.Variant.parse(None, text, None, None))
    if not saved.get('keep_rendering') and appearance.rendering() == 'Classic':
        core.RENDERING.unlink()
    SAVE.unlink()


def apply():
    screen = Gdk.Screen.get_default()
    primary = screen.get_primary_monitor()
    monitor = screen.get_monitor_plug_name(primary)
    scale = screen.get_monitor_scale_factor(primary)
    settings = core.channel_settings(('theme','icons','cursors','desktop'), monitor, scale,
                                     data=Path('/usr/share'))
    # A theme should leave file navigation and desktop icon placement alone.
    del settings['thunar']
    desktop = settings['xfce4-desktop']
    settings['xfce4-desktop'] = {
        k:v for k,v in desktop.items() if k.startswith('backdrop/') or k.endswith('font-size')
    }
    # Keep the selected image visible even if the previous wallpaper rotated.
    # The usual snapshot restores cycling and workspace preferences on undo.
    if monitor:
        props = settings['xfce4-desktop']
        prefix = f'backdrop/screen0/monitor{monitor}/workspace0/'
        props[prefix+'backdrop-cycle-enable'] = ('bool','false')
        if capture('xfce4-desktop', '/backdrop/single-workspace-mode') != 'false':
            props['backdrop/single-workspace-number'] = ('int',0)
    # An uninitialized window manager has no layout to restore safely.
    if capture('xfwm4', '/general/button_layout') is None:
        del settings['xfwm4']['general/button_layout']
    changes = [(ch, '/'+key, encode(value)) for ch, props in settings.items()
               for key, value in props.items()]
    before = [(ch, key, capture(ch, key)) for ch, key, _ in changes]
    snapshot = {'values': before, 'active': False, 'keep_rendering': appearance.rendering() != 'Smooth'}
    core.write(SAVE, json.dumps(snapshot).encode(), 0o600)
    try:
        for ch, key, value in changes:
            call('SetProperty', '(ssv)', ch, key, value)
        if not snapshot['keep_rendering']:
            appearance.set_rendering('Classic')
        snapshot['active'] = True
        core.write(SAVE, json.dumps(snapshot).encode(), 0o600)
    except ERRORS:
        restore()
        raise


def switch_from_setup():
    """Retire only a recognized, inactive per-user install after explicit consent."""
    if any(p.exists() for p in (SAVE, panels.SAVE, core.BACKUP, core.JOURNAL)):
        raise ValueError('Open the original Platinum Setup and use Recovery before switching.')
    info = json.loads(core.read(core.TRACK))
    core.check_roots(info)
    parts = info['parts']
    core.validate_components(parts)
    if (not parts or not set(parts) <= set(core.COMPONENTS)
            or not core.previous_receipt(info)):
        version = info.get('version', '0.7.0')
        raise ValueError(f'The file list for Platinum {version} does not match a known installation. '
                         f'Components: {", ".join(parts)}. No files were removed. '
                         'Use Recovery in the original Platinum Setup to review the installation.')
    # Do not remove edited files or rely on the receipt for directory ownership.
    parents = set()
    for name, digest in info['files'].items():
        path = core.DATA/name
        existing = core.read(path)
        if existing is not None and core.digest(existing) != digest:
            raise ValueError(f'Your local copy has changes in {path}. No files were removed.')
        parents.update(str(parent.relative_to(core.DATA)) for parent in path.parents
                       if core.DATA in parent.parents)
    info['dirs'] = sorted(parents.intersection(info['dirs']))
    core.uninstall(info)


def update(action):
    if not isinstance(Gdk.Display.get_default(), GdkX11.X11Display):
        raise ValueError('Sign in to Xfce on X11, then reopen Platinum.')
    core.STATE.mkdir(parents=True, mode=0o700, exist_ok=True)
    lock = os.open(core.STATE, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Another Platinum window is updating your desktop. Try again when it finishes.') from None
        if action == 'switch':
            if core.read(core.TRACK) is not None:
                switch_from_setup()
            return
        if any(p.exists() for p in (core.TRACK, core.BACKUP, core.JOURNAL)):
            raise ValueError('Restore and remove the portable installation first.')
        initial = not SAVE.exists()
        if action in ('apply', 'classic'):
            if not SAVE.exists():
                apply()
            elif not json.loads(SAVE.read_text())['active']:
                raise ValueError('The last change was interrupted. Restore previous settings first.')
            if action == 'classic':
                try:
                    panels.activate(call)
                except Exception:
                    if initial and not panels.SAVE.exists():
                        restore()
                    raise
        elif action in ('restore', 'panels'):
            if panels.SAVE.exists() and appearance.bar_enabled():
                appearance.set_bar(False)
            panels.restore(call)
            if action == 'restore' and SAVE.exists():
                restore()
    finally:
        os.close(lock)


def status():
    if panels.SAVE.exists():
        if not SAVE.exists() or json.loads(panels.SAVE.read_text())['phase'] != 'active':
            return 'Restore needed'
    if not SAVE.exists():
        return 'Inactive'
    return 'Active' if json.loads(SAVE.read_text())['active'] else 'Restore needed'


def prompt(heading, detail, buttons, offer_layout=False, layout_problem=None):
    dialog = Gtk.MessageDialog(title='Platinum', text=heading)
    dialog.set_position(Gtk.WindowPosition.CENTER_ALWAYS)
    dialog.set_icon_name('platinum')
    dialog.format_secondary_text(detail)
    area = dialog.get_action_area()
    area.set_layout(Gtk.ButtonBoxStyle.END)
    area.set_border_width(8)
    area.set_spacing(8)
    if offer_layout:
        option = Gtk.CheckButton.new_with_label('Include classic menu and Control Strip')
        option.set_sensitive(not layout_problem)
        dialog.get_message_area().pack_start(option, False, False, 4)
        option.show()
    for label, response in buttons:
        button = dialog.add_button(label, response)
        area.set_child_non_homogeneous(button, True)
        if response == 1:
            area.set_child_secondary(button, True)
        if response == 4 and layout_problem:
            button.set_sensitive(False)
        if response == 2:
            button.get_style_context().add_class('suggested-action')
            dialog.set_default_response(response)
    result = dialog.run()
    if offer_layout and result == 2 and option.get_active():
        result = 4
    dialog.destroy()
    return result


def preferences():
    close = ('Close', Gtk.ResponseType.CLOSE)
    undo = ('Restore Previous Settings', 1)
    display = Gdk.Display.get_default()
    if not display:
        raise ValueError('Open Platinum from your Xfce desktop.')
    if not isinstance(display, GdkX11.X11Display):
        prompt('Platinum needs Xfce on X11',
               'Sign out, select an Xfce X11 session at login, then open Platinum again.', [close])
        return
    if core.JOURNAL.exists() or core.BACKUP.exists():
        action = 'Recover' if core.JOURNAL.exists() else 'Restore'
        prompt('Finish switching from Platinum Setup',
               f'In the original Platinum Setup, choose Recovery → {action}. '
               'Follow the steps there, then reopen Platinum.', [close])
        return
    if core.TRACK.exists():
        if prompt('Switch to the installed Platinum app?',
                  'This removes the inactive portable copy, its old shortcut and any optional '
                  'GTK 4 and Qt files. Your saved profiles stay here.',
                  [('Cancel', Gtk.ResponseType.CANCEL), ('Switch to Platinum', 4)]) != 4:
            return
        update('switch')
    state = status()
    if state == 'Restore needed':
        result = prompt('Finish restoring your desktop',
                        'A previous change was interrupted. Restore your saved settings to continue.',
                        [close, undo])
    else:
        if state == 'Inactive':
            problem = panels.layout_problem(call)
            result = prompt('Apply Platinum to this account?',
                            'Change your theme, icons, fonts, pointer and wallpaper. ' +
                            (problem or 'The classic layout saves your panels before replacing them.'),
                            [('Cancel', Gtk.ResponseType.CANCEL), ('Apply Platinum', 2)],
                            offer_layout=True, layout_problem=problem)
            if result not in (2, 4):
                return
            update('classic' if result == 4 else 'apply')
        while True:
            classic = panels.SAVE.exists()
            layout = ('Restore My Panels', 5) if classic else ('Classic Desktop…', 4)
            problem = None if classic else panels.layout_problem(call)
            detail = ('The classic menu and Control Strip are on. Restore My Panels keeps the theme.'
                      if classic else 'Your panels are in place. Classic Desktop adds the top menu and Control Strip.')
            result = prompt('Platinum is active', problem or detail,
                            [undo, layout, ('Customize…', 3), ('Done', 2)], layout_problem=problem)
            if result == 5:
                update('panels')
            elif result == 4:
                if prompt('Switch to the classic desktop?',
                          'Platinum saves your panels and launchers before switching. '
                          'Use Restore My Panels to bring them back.',
                          [('Cancel', Gtk.ResponseType.CANCEL), ('Switch Layout', 2)]) == 2:
                    update('classic')
            else:
                break
    if result == 1:
        update('restore')
        prompt('Your previous settings are back',
               'Open Platinum again whenever you want to reapply the theme.', [('Done', 2)])
    elif result == 3:
        window = appearance.Appearance()
        window.connect('destroy', Gtk.main_quit)
        window.show_all()
        Gtk.main()


def main():
    parser = argparse.ArgumentParser(prog='platinum', description=__doc__)
    parser.add_argument('action', choices=['apply','restore','status'], nargs='?')
    action = parser.parse_args().action
    try:
        if action == 'status':
            print(status())
        elif action:
            update(action)
        else:
            preferences()
    except ERRORS as error:
        if action or not Gdk.Display.get_default():
            sys.exit(str(error))
        dialog = Gtk.MessageDialog(message_type=Gtk.MessageType.ERROR, buttons=Gtk.ButtonsType.CLOSE,
                                   text='Could not change Platinum settings')
        dialog.format_secondary_text(str(error))
        dialog.run()
        sys.exit(1)
