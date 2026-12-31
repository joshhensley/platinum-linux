"""Reversible, per-account defaults for the Platinum file manager layout."""
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from gi.repository import Gio, GLib

state_home = Path(os.environ.get('XDG_STATE_HOME', ''))
RECEIPT = (state_home if state_home.is_absolute() else Path.home()/'.local/state')
RECEIPT = RECEIPT/'platinum-theme/finder.json'
CHANNEL = 'thunar'
SERVICE = 'org.xfce.Xfconf'
OBJECT = '/org/xfce/Xfconf'

# Keep the local menu usable, including when the panel and accessibility bus are down.
PROFILE = {
    '/last-view': ('s', 'ThunarIconView'),
    '/last-icon-view-zoom-level': ('s', 'THUNAR_ZOOM_LEVEL_50_PERCENT'),
    '/last-side-pane': ('s', 'void'),
    '/last-location-bar': ('s', 'void'),
    '/last-menubar-visible': ('b', True),
    '/last-statusbar-visible': ('b', True),
    '/last-image-preview-visible': ('b', False),
    '/misc-always-show-tabs': ('b', False),
    '/misc-open-new-window-as-tab': ('b', False),
    '/misc-open-new-windows-in-split-view': ('b', False),
    '/misc-full-path-in-title': ('b', False),
    '/misc-window-title-style': ('s', 'THUNAR_WINDOW_TITLE_STYLE_FOLDER_NAME_WITHOUT_THUNAR_SUFFIX'),
}


TITLE_PROPERTIES = {'/misc-full-path-in-title', '/misc-window-title-style'}


def profile():
    output = subprocess.check_output(
        ['thunar', '--version'], text=True, timeout=5,
        env={**os.environ, 'LC_ALL': 'C'},
    )
    version = re.search(r'^thunar (\d+)\.(\d+)', output, re.MULTILINE)
    if not version:
        raise ValueError('Could not determine the installed Thunar version.')
    ignored = ('/misc-full-path-in-title' if tuple(map(int, version.groups())) >= (4, 20)
               else '/misc-window-title-style')
    return {key: value for key, value in PROFILE.items() if key != ignored}


def available():
    return shutil.which('thunar') is not None


def _safe_path():
    if any(path.is_symlink() for path in (RECEIPT, *RECEIPT.parents)):
        raise ValueError('The file manager settings backup path is a symbolic link.')


def _load():
    _safe_path()
    try:
        data = json.loads(RECEIPT.read_text())
    except FileNotFoundError:
        return None
    if (not isinstance(data, dict) or set(data) != {'phase', 'before'}
            or data['phase'] not in ('applying', 'active')
            or not isinstance(data['before'], dict) or set(data['before']) not in (set(PROFILE)-{key} for key in TITLE_PROPERTIES)):
        raise ValueError('The file manager settings backup is invalid.')
    return data


def enabled():
    return _load() is not None


def _save(data):
    with tempfile.NamedTemporaryFile(mode='w', dir=RECEIPT.parent, delete=False) as output:
        path = Path(output.name)
        try:
            json.dump(data, output)
            output.flush()
            os.fsync(output.fileno())
            os.replace(path, RECEIPT)
        finally:
            path.unlink(missing_ok=True)


def _call(method, signature, *args):
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    return bus.call_sync(SERVICE, OBJECT, SERVICE, method,
                         GLib.Variant(signature, (CHANNEL, *args)),
                         None, Gio.DBusCallFlags.NONE, 5000, None)


def _get(key):
    if _call('PropertyExists', '(ss)', key).unpack()[0]:
        return _call('GetProperty', '(ss)', key).get_child_value(0).get_variant()
    return None


def _write(key, value):
    if value is None:
        _call('ResetProperty', '(ssb)', key, False)
    else:
        _call('SetProperty', '(ssv)', key, value)


def _restore(saved):
    # Validate every entry before touching settings.
    original = {}
    for key, text in saved['before'].items():
        if text is not None and not isinstance(text, str):
            raise ValueError('The file manager settings backup is invalid.')
        original[key] = GLib.Variant.parse(None, text, None, None) if text is not None else None
    for key in original:
        kind, value = PROFILE[key]
        if _get(key) == GLib.Variant(kind, value):
            _write(key, original[key])
    RECEIPT.unlink()


def set_enabled(active):
    """Apply the profile or restore the settings that still match it."""
    _safe_path()
    if not active and not RECEIPT.exists():
        return
    RECEIPT.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = RECEIPT.with_suffix('.lock')
    fd = os.open(lock, os.O_CREAT | os.O_NOFOLLOW | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        saved = _load()
        if saved and (not active or saved['phase'] == 'applying'):
            _restore(saved)
            saved = None
        if not active or saved:
            return
        if not available():
            raise ValueError('Install Thunar to use the classic file manager layout.')
        settings = profile()
        before = {}
        for key in settings:
            value = _get(key)
            before[key] = value.print_(True) if value is not None else None
        saved = {'phase': 'applying', 'before': before}
        _save(saved)
        try:
            for key, (kind, value) in settings.items():
                _write(key, GLib.Variant(kind, value))
            _save({'phase': 'active', 'before': before})
        except (GLib.Error, OSError, ValueError):
            _restore(saved)
            raise
    finally:
        os.close(fd)
