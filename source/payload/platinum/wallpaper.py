"""Apply the offline desktop choice to the primary X11 display on first login."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


def xdg(key, default):
    value = Path(os.environ.get(key, ''))
    return value if value.is_absolute() else Path.home()/default


def managed(entry, profile):
    if any(p.is_symlink() or not p.is_file() for p in (entry, profile)):
        return False
    expected = json.loads(profile.read_text()).get('@wallpaper', {}).get('active')
    return hashlib.sha256(entry.read_bytes()).hexdigest() == expected


def primary():
    import gi
    gi.require_version('Gdk', '3.0')
    from gi.repository import Gdk

    display = Gdk.Display.get_default()
    if not display:
        return None
    while display.has_pending():
        display.get_event()
    screen = display.get_default_screen()
    windows = screen.get_window_stack() or []
    if not any(window.get_type_hint() == Gdk.WindowTypeHint.DESKTOP for window in windows):
        return None
    index = screen.get_primary_monitor()
    if index < 0 and screen.get_n_monitors() == 1:
        index = 0
    if index < 0 or index >= screen.get_n_monitors():
        return None
    output = screen.get_monitor_plug_name(index)
    return output if output and re.fullmatch(r'[\w .:+-]+', output) else None


def apply(output, picture):
    prefix = f'/backdrop/screen0/monitor{output}/workspace0/'

    def query(prop, *args):
        return subprocess.check_output(
            ['xfconf-query', '-c', 'xfce4-desktop', '-p', prefix+prop, *args],
            timeout=2, text=True, stderr=subprocess.DEVNULL).rstrip('\n')

    # Xfdesktop can finish a queued solid-colour redraw after the picture
    # loads. Keep images enabled throughout the refresh, including on 4.18.
    query('last-image', '-n', '-t', 'string', '-s', str(picture))
    query('image-style', '-n', '-t', 'int', '-s', '4')
    try:
        time.sleep(.4)
    finally:
        query('image-style', '-n', '-t', 'int', '-s', '5')
    time.sleep(.4)
    return query('last-image') == str(picture) and query('image-style') == '5'


def first_login(entry, profile, picture):
    # A delayed panel, display hotplug or a slow Xfconf startup can outlast
    # session autostart. Keep the managed entry for the next login on failure.
    for _ in range(4):
        for _ in range(10):
            if not managed(entry, profile):
                return
            output = primary()
            time.sleep(.25)
            if output and primary() == output:
                break
        else:
            continue
        if not managed(entry, profile):
            return
        try:
            if apply(output, picture) and primary() == output and managed(entry, profile):
                entry.unlink()
                return
        except (subprocess.SubprocessError, OSError):
            pass
    sys.exit('Desktop picture not confirmed. Retrying at next login.')


if __name__ == '__main__':
    picture = Path(__file__).resolve().parents[1]/'backgrounds/Platinum'/(
        {'mac':'Mac OS Background.jpg','foam':'Quantum Foam.jpg','puma':'Cheetah Puma.jpg'}[sys.argv[1]])
    if not picture.is_file():
        sys.exit('Missing desktop picture')
    first_login(xdg('XDG_CONFIG_HOME', '.config')/'autostart/platinum-wallpaper.desktop',
                xdg('XDG_STATE_HOME', '.local/state')/'platinum-theme/profile.json', picture)
