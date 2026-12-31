"""Run against a throwaway X11 display with no active Xfce session."""
from pathlib import Path
import os
import sys
import subprocess

if Path.home()!=Path('/home/test') or not Path('/out').is_dir() or os.environ.get('PLATINUM_TEST')!='1':
    raise SystemExit('Use the disposable test harness.')
sys.path.insert(0,str(Path.cwd()))
import setup
from gi.repository import GLib
ui=setup.launch()
from gi.repository import Gtk, Gdk
import install
from time import monotonic,sleep


def wait():
    end=monotonic()+.15
    while monotonic()<end:
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        sleep(.005)


def text(buf):
    return buf.get_text(*buf.get_bounds(),True)


def shot(name):
    wait()
    win=ui.win.get_window()
    w,h=ui.win.get_size()
    assert w<=800 and h<=565,(w,h)
    buf=Gdk.pixbuf_get_from_window(win,0,0,w,h)
    buf.savev('/out/setup-'+name+'.png','png',[],[])


def confirm(action, accept=True):
    answers=[]
    def respond():
        dialogs=[w for w in Gtk.Window.list_toplevels() if isinstance(w,Gtk.MessageDialog) and w.get_visible()]
        if not dialogs:
            # Setup keeps dispatching GTK events while inspecting the files.
            return True
        dialog=dialogs[0]
        assert dialog.get_default_widget()==dialog.get_widget_for_response(Gtk.ResponseType.CANCEL)
        assert dialog.get_widget_for_response(Gtk.ResponseType.OK).get_label()==action
        if action == 'Upgrade':
            summary=dialog.get_property('secondary-text')
            assert 'files to add' in summary and len(summary.splitlines()) <= 5
            assert dialog.get_size()[1] <= 565
        answers.append(action)
        dialog.response(Gtk.ResponseType.OK if accept else Gtk.ResponseType.CANCEL)
        return False
    GLib.timeout_add(120,respond)
    ui.buttons[action].clicked()
    assert answers==[action],text(ui.status)
    wait()


assert not install.TRACK.exists()
assert ui.pages.get_current_page()==0
assert not ui.buttons['Show command'].get_sensitive()
ui.options['theme'].set_active(False)
assert ui.selected()==['icons','desktop']
assert not ui.accent.get_sensitive() and not ui.scale.get_sensitive()
ui.options['strip'].set_active(True)
assert ui.selected()==list(install.DEFAULTS)
ui.buttons['Preview'].clicked()
assert 'managed files' in text(ui.status) and not install.TRACK.exists(),text(ui.status)
shot('install')
ui.pages.set_current_page(3)
shot('checks')
print(text(ui.report),flush=True)
assert 'Missing' not in text(ui.report)
ui.pages.set_current_page(0)
confirm('Install',False)
assert not install.TRACK.exists()
confirm('Install')
assert install.TRACK.exists() and not install.BACKUP.exists(),text(ui.status)
assert ui.pages.get_current_page()==1
assert ui.buttons['Show command'].get_sensitive()
assert 'Activate' in text(ui.status)
assert not ui.media.get_sensitive() and not ui.sounds.get_sensitive()
ui.welcome.set_active(True)
assert ui.media.get_sensitive() and ui.sounds.get_sensitive()
ui.welcome.set_active(False)
ui.accent.set_active(2)
assert ui.pattern.get_active_text()=='Mac OS Background'
assert 'Mac OS Background' in ui.activation()
assert ui.monitor.get_placeholder_text()=='Automatic · screen' and '--monitor' not in ui.activation()
ui.pattern.set_active(3)
assert not ui.monitor.get_sensitive()
assert '--keep-wallpaper' in ui.activation()
ui.pattern.set_active(5)
assert ui.monitor.get_sensitive()
ui.monitor.set_text('screen')
ui.run('Show command')
assert '--accent Fern' in text(ui.status) and '--pattern Graph' in text(ui.status)
assert 'Ctrl+Alt+F3' in text(ui.status)
shot('desktop')
confirm('Activate')
assert install.BACKUP.exists(),text(ui.status)
assert ui.pages.get_current_page()==2
shot('recovery')
assert not ui.buttons['Uninstall'].get_sensitive()
confirm('Restore',False)
assert install.BACKUP.exists()
confirm('Restore')
assert not install.BACKUP.exists(),text(ui.status)
confirm('Uninstall')
assert not install.TRACK.exists(),text(ui.status)
assert ui.pages.get_current_page()==0
ui.win.destroy()
print('PASS GUI preview, dependency selection, cancellation, install, activate, restore and removal',flush=True)

# Exercise a real 0.7.0 receipt using only the verified local release.
import hashlib
import tarfile
from tempfile import TemporaryDirectory
archive=Path('dist/Platinum-0.7.0.tar.gz')
assert hashlib.sha256(archive.read_bytes()).hexdigest()==Path(str(archive)+'.sha256').read_text().split()[0]
with TemporaryDirectory() as tmp:
    with tarfile.open(archive) as tar:
        tar.extractall(tmp,filter='data')
    subprocess.run([sys.executable,str(Path(tmp)/'Platinum-0.7.0/install.py'),'install'],check=True)
    before=install.TRACK.read_bytes()
    ui=setup.launch()
    assert ui.pages.get_current_page()==2
    ui.run('Status')
    assert 'Installed: 0.7.0' in text(ui.status),text(ui.status)
    shot('upgrade')
    confirm('Upgrade',False)
    assert install.TRACK.read_bytes()==before
    confirm('Upgrade')
    ui.run('Status')
    assert 'Installed: '+install.VERSION in text(ui.status),text(ui.status)
    assert not ui.buttons['Upgrade'].get_sensitive()
    confirm('Uninstall')
    ui.win.destroy()
    assert not install.TRACK.exists()
print('PASS graphical status, upgrade cancellation, upgrade and removal',flush=True)
