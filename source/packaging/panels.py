"""Switch the live Xfce panel while keeping its typed settings and launchers together."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

from gi.repository import Gio, GLib
import core
import render

HERE = Path(__file__).resolve().parent
CHANNEL = 'xfce4-panel'
FOLDER = core.CONFIG/'panel'
SAVE = core.STATE/'native-panels.json'


def running():
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    return bus.call_sync('org.freedesktop.DBus', '/org/freedesktop/DBus',
                         'org.freedesktop.DBus', 'NameHasOwner',
                         GLib.Variant('(s)', ('org.xfce.Panel',)), None,
                         Gio.DBusCallFlags.NONE, 3000, None).unpack()[0]


def switch(start):
    if running() == start:
        return
    if start:
        subprocess.Popen(['xfce4-panel'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    else:
        subprocess.run(['xfce4-panel','--quit'], timeout=7, check=True)
    for _ in range(80):
        time.sleep(.1)
        if running() == start:
            time.sleep(.3)
            if running() == start:
                return
    raise ValueError('Xfce Panel did not respond. Reopen Platinum to restore your panels.')


def current(call):
    items = call('GetAllProperties', '(ss)', CHANNEL, '/').get_child_value(0)
    return {key: items.lookup_value(key, None) for key in items.keys()}


def replace(call, settings):
    before = current(call)
    for key in sorted(before.keys() - settings.keys(), reverse=True):
        call('ResetProperty', '(ssb)', CHANNEL, key, False)
    for key, value in settings.items():
        if key not in before or not value.equal(before[key]):
            call('SetProperty', '(ssv)', CHANNEL, key, value)
    result = current(call)
    if any(k not in result or not v.equal(result[k]) for k,v in settings.items()):
        raise ValueError('Xfce could not save the panel layout.')


def layout():
    result = {}

    def scalar(node):
        kind, text = node.get('type'), node.get('value')
        if kind == 'string':
            if text in ('platinum-about.desktop','platinum-switch.desktop'):
                text = (HERE/'applications'/text).as_uri()
            return GLib.Variant('s', text)
        if kind == 'bool':
            return GLib.Variant('b', text == 'true')
        return GLib.Variant({'uint':'u','int':'i'}[kind], int(text))

    def visit(parent, prefix):
        for prop in parent.findall('property'):
            key = prefix+'/'+prop.get('name')
            if prop.get('type') == 'array':
                result[key] = GLib.Variant('av', [scalar(v) for v in prop.findall('value')])
            elif prop.get('type') != 'empty':
                result[key] = scalar(prop)
            visit(prop, key)

    visit(ET.fromstring(render.compose(HERE, True)), '')
    catalog = HERE.parent/'xfce4/panel/plugins'
    if all((catalog/f'platinum-{plugin}.desktop').is_file() for plugin in ('menubar', 'switcher')):
        result['/plugins/plugin-2'] = GLib.Variant('s', 'platinum-menubar')
        result['/plugins/plugin-5'] = GLib.Variant('s', 'platinum-switcher')
        for key in list(result):
            if key.startswith(('/plugins/plugin-2/', '/plugins/plugin-5/')):
                del result[key]
    return result


def record(data):
    core.write(SAVE, *core.record(data))


def restore(call):
    if not SAVE.exists():
        return
    data = json.loads(core.read(SAVE))
    backup = Path(data['directory'])
    if (backup.parent != core.CONFIG or not backup.name.startswith('.platinum-panel-')
            or backup.is_symlink() or not backup.is_dir() or FOLDER.is_symlink()):
        raise ValueError('Cannot locate the original panel backup in this Xfce account.')
    original = backup/'original'
    settings = {k:GLib.Variant.parse(None,v,None,None) for k,v in data['values'].items()}
    if data['phase'] == 'active' and not original.is_dir():
        raise ValueError('The saved panel folder is missing. Your current panels are unchanged.')
    switch(False)
    try:
        data['phase'] = 'restoring'
        record(data)
        if original.exists():
            # Keep any launchers edited while Platinum was active.
            if FOLDER.exists():
                FOLDER.rename(backup/'classic')
            original.rename(FOLDER)
        replace(call, settings)
    finally:
        switch(True)
    SAVE.unlink()


def layout_problem(call):
    """Explain why the classic layout is unavailable before replacing any settings."""
    if not running():
        return 'Start Xfce Panel and reopen Platinum to use the classic layout.'
    if FOLDER.is_symlink() or core.CONFIG.is_symlink():
        return 'The classic layout needs a local panel folder. Yours is a symbolic link.'
    if not call('PropertyExists', '(ss)', CHANNEL, '/panels').unpack()[0]:
        return 'Save a layout in Panel Preferences and reopen Platinum to use the classic layout.'
    return None


def activate(call):
    if SAVE.exists():
        raise ValueError('Restore your saved panels before switching layouts again.')
    problem = layout_problem(call)
    if problem:
        raise ValueError(problem)
    settings = layout()
    FOLDER.mkdir(parents=True, exist_ok=True)
    switch(False)
    try:
        backup = Path(tempfile.mkdtemp(prefix='.platinum-panel-', dir=core.CONFIG))
        values = {k:v.print_(True) for k,v in current(call).items()}
        if '/panels' not in values:
            raise ValueError('Xfce has no saved panel layout yet. Open Panel Preferences first.')
        data = {'directory':str(backup), 'values':values, 'phase':'switching'}
        record(data)
        FOLDER.rename(backup/'original')
        shutil.copytree(HERE/'strip-launchers', FOLDER)
        replace(call, settings)
        switch(True)
        data['phase'] = 'active'
        record(data)
    except Exception:
        if SAVE.exists():
            restore(call)
        else:
            switch(True)
        raise
