#!/usr/bin/env python3
"""Per-user Platinum installer. Profile changes are made outside the Xfce session."""
import argparse
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import stat
import sys
import tempfile
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parent
PAYLOAD = BASE / "payload"
VERSION = (BASE/"VERSION").read_text().strip()
DEFAULTS = ('theme', 'icons', 'desktop', 'panel', 'strip')
COMPONENTS = DEFAULTS + ('cursors', 'gtk4', 'qt')
ACCENTS = ('Classic','Lagoon','Fern','Ochre','Berry','Plum')
PICTURES = ('Mac OS Background','Quantum Foam','Cheetah Puma')
TILES = ('Weave','Graph','Tartan','Dunes','Confetti','Slate')
HOME = Path.home()


def xdg(name, fallback):
    value = Path(os.environ.get('XDG_' + name + '_HOME') or HOME / fallback)
    if not value.is_absolute():
        return HOME / fallback
    if '..' in value.parts:
        raise ValueError(f'Invalid XDG {name} directory')
    return value


DATA = xdg('DATA', '.local/share')
CONFIG = xdg('CONFIG', '.config') / 'xfce4'
STATE = xdg('STATE', '.local/state') / 'platinum-theme'
TRACK = STATE / 'installed.json'
CHANNELS = CONFIG / 'xfconf/xfce-perchannel-xml'
BACKUP = STATE / 'profile.json'
JOURNAL = STATE / 'transaction.json'


def component(name):
    if name.startswith('platinum/qt/'):
        return 'qt'
    if name.startswith('applications/platinum-') or name in (
            'platinum/classic.conf','platinum/appearance.py','platinum/finder.py','platinum/system.py','platinum/version','platinum/mark.svg'):
        return 'theme'
    if name.startswith('icons/Platinum-Cursors/'):
        return 'cursors'
    if name.startswith('themes/Platinum4/'):
        return 'gtk4'
    if name.startswith('icons/'):
        return 'icons'
    if name.startswith(('themes/', 'fonts/Platinum/')):
        return 'theme'
    if name.startswith('backgrounds/') or name=='platinum/wallpaper.py':
        return 'desktop'
    if name.startswith('platinum/'):
        return 'strip' if name.startswith('platinum/strip') else 'panel'
    raise ValueError('Unexpected payload path ' + name)


def validate_components(selected):
    if 'strip' in selected and 'panel' not in selected:
        raise ValueError('strip requires panel')
    if 'panel' in selected and 'theme' not in selected:
        raise ValueError('panel requires theme')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sources(selected):
    checker = runpy.run_path(str(BASE / 'tools/check-assets.py'))
    checker['check'](PAYLOAD, BASE / 'assets.json')
    files = {}
    for entry in json.loads((BASE / 'assets.json').read_text())['files']:
        name = entry['path']
        if component(name) in selected:
            files[name] = (PAYLOAD / name).read_bytes()
    for part in ('panel', 'strip'):
        if part in selected:
            files['themes/Platinum/gtk-3.0/gtk.css'] += b'\n' + files[
                'platinum/' + ('top' if part == 'panel' else part) + '.css']
    return files


def read(path):
    for p in (path, *path.parents):
        if p.is_symlink():
            raise ValueError(f'Refusing symbolic link {p}')
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError(f'Expected regular file {path}')
    return path.read_bytes()


def write(path, data, mode):
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as output:
        temp = Path(output.name)
        try:
            output.write(data)
            output.flush()
            os.fchmod(output.fileno(),mode)
            os.fsync(output.fileno())
            os.replace(temp,path)
        finally:
            temp.unlink(missing_ok=True)


def snapshot(path):
    data = read(path)
    if data is None:
        return None
    return [base64.b64encode(data).decode(), stat.S_IMODE(path.stat().st_mode)]


def apply(changes):
    """Preflight all targets, then roll back successful writes in reverse order."""
    old = {}
    created = set()
    for path in changes:
        data = read(path)
        old[path] = (data, stat.S_IMODE(path.stat().st_mode) if data is not None else 0o600)
        created.update(p for p in path.parents if not p.exists())
    entries = []
    for path, (before, mode) in old.items():
        after = changes[path][0]
        entries.append([str(path), None if before is None else base64.b64encode(before).decode(),
                        mode, None if after is None else digest(after)])
    write(JOURNAL, *record(dict(schema=1, roots=[str(DATA),str(CONFIG)], entries=entries)))
    done = []
    try:
        for path, (data,mode) in changes.items():
            write(path,data,mode)
            done.append(path)
    except BaseException:
        for path in reversed(done):
            write(path,*old[path])
        JOURNAL.unlink()
        for directory in sorted(created,key=lambda p: -len(p.parts)):
            try:
                directory.rmdir()
            except OSError:
                pass
        raise
    JOURNAL.unlink()


def recover():
    raw = read(JOURNAL)
    if not raw:
        print('No interrupted transaction.')
        return
    offline()
    doc = json.loads(raw)
    if doc['schema'] != 1 or doc['roots'] != [str(DATA),str(CONFIG)]:
        raise ValueError('Recovery requires the original XDG directories')
    work = {}
    for name, encoded, mode, after in doc['entries']:
        path = Path(name)
        if ('..' in path.parts or path == JOURNAL or
                not (any(root in path.parents for root in (DATA,CONFIG,STATE))
                     or path in SESSION_PATHS.values())):
            raise ValueError('Invalid journal path')
        before = base64.b64decode(encoded,validate=True) if encoded is not None else None
        current = read(path)
        if current != before:
            if (digest(current) if current is not None else None) != after:
                raise ValueError(f'Edited since interruption, preserving {path}')
            work[path] = (before,mode)
    for path in reversed(work):
        write(path,*work[path])
    JOURNAL.unlink()
    print('Recovered previous files.')


def repair(info):
    offline()
    check_roots(info)
    files = sources(info['parts'])
    if info['files'] != {name:digest(data) for name,data in files.items()}:
        raise ValueError('Repair requires matching installed and packaged versions')
    missing = {}
    for name,data in files.items():
        path = DATA/name
        current = read(path)
        if current is None:
            missing[path] = (data,0o644)
        elif current != data:
            print('Preserved edited file',path)
    if missing:
        apply(missing)
    print('Repaired missing files:',len(missing))


def record(obj):
    return json.dumps(obj,sort_keys=True,indent=2).encode()+b'\n', 0o600


def primary_output():
    # Record a usable name during graphical installation, before offline activation.
    if not os.environ.get('DISPLAY') or os.environ.get('XDG_SESSION_TYPE')=='wayland':
        return None
    try:
        import gi
        gi.require_version('Gdk','3.0')
        from gi.repository import Gdk
        display=Gdk.Display.open(os.environ['DISPLAY'])
        if display:
            screen=display.get_default_screen()
            output=screen.get_monitor_plug_name(max(0,screen.get_primary_monitor()))
            if output and re.fullmatch(r'[\w .:+-]+',output):
                return output
    except (ImportError,ValueError,RuntimeError):
        pass
    return None


def needs_upgrade(info):
    return (info.get('version') != VERSION or
            ('theme' in info['parts'] and 'fonts/Platinum/Geneva10px/geneva-10px.ttf' not in info['files']))


def install(parts,preview):
    selected = sorted(set(parts or DEFAULTS))
    validate_components(selected)
    files = sources(selected)
    previous = read(TRACK)
    if previous:
        previous = json.loads(previous)
        check_roots(previous)
        if needs_upgrade(previous):
            raise ValueError('Run upgrade --preview before upgrading an older installation.')
        if selected != previous['parts']:
            raise ValueError('Restore and uninstall before changing component selection')
    changes = {}
    for name,data in files.items():
        target = DATA / name
        existing = read(target)
        if existing is None:
            changes[target] = (data,0o644)
        elif not previous or previous['files'].get(name) != digest(existing):
            raise ValueError(f'Conflict at {target}, existing file preserved')
        elif existing != data:
            raise ValueError('Restore and uninstall before upgrading')
    dirs = sorted({str(p.relative_to(DATA)) for path in changes for p in path.parents
                   if p != DATA and DATA in p.parents and not p.exists()})
    info = dict(version=VERSION,data=str(DATA),config=str(CONFIG),parts=selected,
                dirs=previous['dirs'] if previous else dirs,
                files={name:digest(data) for name,data in files.items()})
    print('Components:',', '.join(selected))
    print(f'{DATA} · {len(files)} managed files, {len(changes)} to copy')
    if preview:
        print(f'Activation is separate. Settings: {CONFIG}, backups: {STATE}')
        return
    if changes or not previous:
        if 'desktop' in selected:
            info['output']=primary_output() or (previous or {}).get('output')
        changes[TRACK] = record(info)
        apply(changes)
    print('Installed. No desktop settings changed.')


def check_roots(info):
    if (info['data'], info['config']) != (str(DATA), str(CONFIG)):
        raise ValueError('Use the same XDG directories as the original installation')
    for name in [*info['files'],*info['dirs']]:
        if not name or Path(name).is_absolute() or '..' in Path(name).parts:
            raise ValueError('Invalid tracked path')


def previous_receipt(info):
    version = info.get('version', '0.7.0')
    history = json.loads((BASE/'migrations.json').read_text())
    if version not in history:
        return False
    entry = history[version]
    parts = info['parts']
    expected = {path:sha for path,sha in entry['files'].items() if component(path) in parts}
    for part in ('panel','strip'):
        if part in parts:
            expected['themes/Platinum/gtk-3.0/gtk.css'] = entry['css'][part]
    return info['files'] == expected


def inspect_install(info):
    check_roots(info)
    parts = info['parts']
    if not parts or not set(parts) <= set(COMPONENTS):
        raise ValueError('Unknown component selection')
    validate_components(parts)
    files = sources(parts)
    current = {name:digest(data) for name,data in files.items()}
    if info.get('version') == VERSION and info['files'] == current:
        version = VERSION
    elif previous_receipt(info):
        version = info.get('version','0.7.0')
    else:
        raise ValueError('Unsupported installation. Restore and uninstall with the previous release.')
    changes = {}
    for name,data in files.items():
        path = DATA/name
        existing = read(path)
        if name in info['files']:
            if existing is None or digest(existing) != info['files'][name]:
                raise ValueError(f'Missing or modified file: {path}')
        elif existing is not None:
            raise ValueError(f'Conflict at {path}, existing file preserved')
        if existing != data:
            changes[path] = (data,0o644)
    for name in info['files'].keys() - current.keys():
        path = DATA/name
        existing = read(path)
        if existing is None or digest(existing) != info['files'][name]:
            raise ValueError(f'Missing or modified file: {path}')
        changes[path] = (None,0o644)
    print(f'Installed: {version} · Available: {VERSION}')
    print('Components:',', '.join(parts))
    print(f"Verified {len(info['files'])} managed files. Profile "+('active.' if read(BACKUP) else 'inactive.'))
    return current,changes


def upgrade(info,preview):
    hashes,changes = inspect_install(info)
    if info.get('version') == VERSION and not changes:
        print('Already current.')
        return
    if read(BACKUP) is not None:
        raise ValueError('Restore the active profile before upgrading.')
    print(f'{len(changes)} files to add, replace or remove. Saved appearance profiles are retained.')
    if preview:
        for path in changes:
            print(path)
        return
    offline()
    new_dirs={str(p.relative_to(DATA)) for path in changes for p in path.parents
              if DATA in p.parents and not p.exists()}
    changes[TRACK] = record(dict(info,version=VERSION,files=hashes,output=primary_output(),
                                 dirs=sorted(set(info['dirs']) | new_dirs)))
    apply(changes)
    print(f'Upgraded to {VERSION}. Activate the desktop separately.')


def offline():
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            if proc.stat().st_uid != os.getuid():
                continue
            if (proc/'comm').read_text().strip() in ('xfce4-session','xfconfd','xfce4-panel'):
                if (proc/'stat').read_text().rsplit(')',1)[1].split()[0]!='Z':
                    raise ValueError('Log out of Xfce and wait for xfconfd to exit first')
        except (FileNotFoundError,ProcessLookupError):
            continue


def update_xml(path,channel,props):
    original=read(path)
    root=ET.fromstring(original) if original is not None else ET.Element('channel',name=channel,version='1.0')
    if root.tag!='channel' or root.get('name')!=channel:
        raise ValueError('Unexpected channel in '+str(path))
    for prop,value in props.items():
        node=root
        for name in prop.split('/'):
            child=next((c for c in node if c.get('name')==name),None)
            if child is None:
                child=ET.SubElement(node,'property',name=name,type='empty')
            node=child
        if len(node):
            raise ValueError('Expected scalar property '+prop)
        kind,val = value if isinstance(value,tuple) else ('string',value)
        node.set('type',kind)
        node.set('value',str(val))
    ET.indent(root)
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)


def channel_settings(parts,monitor,scale,accent='Classic',pattern=None,data=DATA):
    if accent != 'Classic' and 'theme' not in parts:
        raise ValueError('--accent requires theme')
    if pattern in PICTURES and 'desktop' not in parts:
        raise ValueError('--wallpaper requires desktop')
    if pattern in TILES and not (monitor and 'desktop' in parts):
        raise ValueError('--pattern requires desktop and --monitor')
    theme = 'Platinum' if accent == 'Classic' else 'Platinum-' + accent
    channels={}
    settings={}
    if 'theme' in parts:
        if scale==2:
            settings['Gdk/WindowScalingFactor']=('int',2)
        body = 'Geneva 10px,Geneva,Barlow 7.5'
        settings.update({'Net/ThemeName':theme,'Gtk/FontName':body,'Gtk/MenuImages':('bool','false')})
        channels['xfwm4']={'general/'+k:v for k,v in {
            'theme':('Platinum-2x' if scale==2 else 'Platinum'),'title_font':'Charcoal,Fira Sans 9','button_layout':'C|MS',
            'borderless_maximize':('bool','false'),'title_alignment':'center',
            'double_click_action':'shade'}.items()}
    if 'icons' in parts:
        settings['Net/IconThemeName']='Platinum'
    if 'cursors' in parts:
        settings['Gtk/CursorThemeName']='Platinum-Cursors'
        settings['Gtk/CursorThemeSize']=('int',24*scale)
    if settings:
        channels['xsettings']=settings
    if 'desktop' in parts:
        desk={'desktop-icons/icon-size':('uint',32),'desktop-icons/gravity':('int',2),
              'desktop-icons/use-custom-font-size':('bool','true'),
              'desktop-icons/font-size':('double',7.5 if 'theme' in parts else 8.5),
              'desktop-icons/file-icons/show-home':('bool','false'),
              'desktop-icons/file-icons/show-trash':('bool','true'),
              'desktop-icons/file-icons/show-filesystem':('bool','true')}
        outputs = monitor if isinstance(monitor, list) else [monitor] if monitor else []
        for monitor in dict.fromkeys(outputs if pattern != 'Keep current' else []):
            if not re.fullmatch(r'[\w .:+-]+',monitor):
                raise ValueError('Invalid monitor name')
            prefix=f'backdrop/screen0/monitor{monitor}/workspace0/'
            name = pattern or PICTURES[0]
            suffix = '.png' if name in TILES else '.jpg'
            desk[prefix+'last-image']=str(data/'backgrounds/Platinum'/(name+suffix))
            desk[prefix+'image-style']=('int',2 if name in TILES else 5)
        channels['xfce4-desktop']=desk
        channels['thunar']={'last-view':'ThunarIconView','last-side-pane':'void',
            'last-icon-view-zoom-level':'THUNAR_ZOOM_LEVEL_50_PERCENT',
            'last-menubar-visible':('bool','true'),'last-statusbar-visible':('bool','true'),
            'misc-always-show-tabs':('bool','false'),'misc-small-toolbar-icons':('bool','true'),
            'last-image-preview-visible':('bool','false'),'misc-open-new-windows-in-split-view':('bool','false'),
            'misc-single-click':('bool','false'),'misc-open-new-window-as-tab':('bool','false'),
            'misc-window-title-style':'THUNAR_WINDOW_TITLE_STYLE_FOLDER_NAME_WITHOUT_THUNAR_SUFFIX'}
    return channels


def profile(parts,monitor,scale,accent='Classic',pattern=None):
    channels=channel_settings(parts,monitor,scale,accent,pattern)
    files={}
    for channel,props in channels.items():
        target=CHANNELS/(channel+'.xml')
        files[target]=update_xml(target,channel,props)
    if 'panel' in parts:
        compose=runpy.run_path(str(PAYLOAD/'platinum/render.py'))['compose']
        files[CHANNELS/'xfce4-panel.xml']=compose(DATA/'platinum','strip' in parts).encode()
    if 'strip' in parts:
        launchers=DATA/'platinum/strip-launchers'
        for relative in ('launcher-21/volume.desktop','launcher-22/network.desktop','launcher-25/toggle.desktop'):
            files[CONFIG/'panel'/relative]=read(launchers/relative)
    return files


RENDERING = CONFIG.parent/'fontconfig/conf.d/99-platinum-rendering.conf'
SESSION_PATHS = {
    '@rendering': RENDERING,
    '@finder': STATE/'finder.json',
    '@menubar': CONFIG.parent/'autostart/platinum-menubar.desktop',
    '@wallpaper': CONFIG.parent/'autostart/platinum-wallpaper.desktop',
    '@welcome': CONFIG.parent/'autostart/platinum-welcome.desktop',
    **{'@'+name: STATE/'session'/name for name in ('welcome.svg','welcome.wav','leave.wav')}
}


def session_files(folder, sounds):
    if not folder:
        if sounds:
            raise ValueError('--sounds requires --session')
        return {}
    folder = folder.absolute()
    checker = runpy.run_path(str(BASE/'tools/check-assets.py'))
    checker['check'](folder, BASE/'session.json')
    launcher = read(DATA/'applications/platinum-about.desktop')
    command = next(line for line in launcher.splitlines() if line.startswith(b'Exec='))
    if not command.endswith(b' about"'):
        raise ValueError('Invalid welcome launcher')
    entry = (b'[Desktop Entry]\nName=Platinum Welcome\nType=Application\nOnlyShowIn=XFCE;\n'
             + command.removesuffix(b' about"') + b' welcome"\n')
    files = {SESSION_PATHS['@welcome']:entry}
    for item in json.loads((BASE/'session.json').read_text())['files']:
        name = item['path']
        if sounds or name.endswith('.svg'):
            data = read(folder/name)
            if not data or digest(data) != item['sha256']:
                raise ValueError('Invalid session asset '+name)
            files[SESSION_PATHS['@'+name]]=data
    for path in files:
        if read(path) is not None:
            raise ValueError('Existing session file preserved: '+str(path))
    return files


def activate(info,monitor,scale,accent,pattern,session,sounds):
    offline()
    if read(BACKUP) is not None:
        raise ValueError('Profile already active. Restore before activating again.')
    expected=sources(info['parts'])
    if {n:digest(d) for n,d in expected.items()}!=info['files']:
        raise ValueError('Package and installed version differ')
    for name,data in expected.items():
        if read(DATA/name)!=data:
            raise ValueError('Missing or modified file: '+name)
    if scale==2 and not {'theme','cursors'}.intersection(info['parts']):
        raise ValueError('--scale 2 needs theme or cursors')
    automatic_picture = not monitor and 'desktop' in info['parts'] and (pattern is None or pattern in PICTURES)
    if automatic_picture:
        monitor=primary_output() or info.get('output')
    files=profile(info['parts'],monitor,scale,accent,pattern)
    if session and 'theme' not in info['parts']:
        raise ValueError('--session requires theme')
    extra=session_files(session,sounds)
    if 'theme' in info['parts'] and read(RENDERING) is None:
        extra[RENDERING] = expected['platinum/classic.conf']
    # Xfdesktop can start with a black surface even when a cached output
    # already has the correct XML. Reapply once after session startup.
    if automatic_picture:
        target = SESSION_PATHS['@wallpaper']
        if read(target) is not None:
            raise ValueError('Existing wallpaper startup file preserved: '+str(target))
        command = 'Exec=sh -c "sleep 2; exec python3 \\\\"\\\\${XDG_DATA_HOME:-\\\\$HOME/.local/share}/platinum/wallpaper.py\\\\" @choice@"'
        choice = {PICTURES[1]:'foam',PICTURES[2]:'puma'}.get(pattern,'mac')
        extra[target] = ('[Desktop Entry]\nName=Platinum Desktop Picture\nType=Application\nOnlyShowIn=XFCE;\n'
                         +command.replace('@choice@',choice)+'\n').encode()
        print('Desktop picture will apply on the primary display at next Xfce login.')
    if not files:
        if 'gtk4' in info['parts']:
            print('GTK 4 is per application. Launch with GTK_THEME=Platinum4.')
        if 'qt' in info['parts']:
            print('Qt is per application. Run python3', DATA/'platinum/qt/launch.py', 'PROGRAM')
        return
    saved={str(path.relative_to(CONFIG)):dict(before=snapshot(path),active=digest(data))
           for path,data in files.items()}
    for key,path in SESSION_PATHS.items():
        if path in extra:
            saved[key]=dict(before=None,active=digest(extra[path]))
    entry = SESSION_PATHS['@menubar']
    if 'panel' in info['parts'] and not entry.exists() and not entry.is_symlink():
        saved['@menubar'] = dict(before=None, active=digest(expected['platinum/menubar.desktop']))
    files.update(extra)
    changes={BACKUP:record(saved)}
    changes.update({p:(d,0o600) for p,d in files.items()})
    apply(changes)
    print('Activated. Original configuration saved in',BACKUP)


def restore():
    offline()
    saved=read(BACKUP)
    if saved is None:
        print('Profile already inactive.')
        return
    changes={}
    edits={}
    for relative,item in json.loads(saved).items():
        if Path(relative).is_absolute() or '..' in Path(relative).parts:
            raise ValueError('Invalid backup path')
        target=SESSION_PATHS.get(relative,CONFIG/relative)
        now=read(target)
        if relative in ('@rendering','@menubar') and (now is None or digest(now)!=item['active']):
            continue  # Smooth mode or a user-edited rule.
        if relative=='@wallpaper' and now is None:
            continue  # The first-login helper removes its own entry.
        if now is None or digest(now)!=item['active']:
            edits[relative]=snapshot(target)
        original=item['before']
        changes[target]=(base64.b64decode(original[0]),original[1]) if original else (None,0o600)
    if edits:
        import uuid
        archive=STATE/('edits-'+uuid.uuid4().hex)
        copies={archive/name:(base64.b64decode(snap[0]),0o600) for name,snap in edits.items() if snap}
        changes={**copies,**changes}
        print('Conflict: changed settings copied before restore to',archive,', '.join(edits))
    if 'xfconf/xfce-perchannel-xml/thunar.xml' in json.loads(saved):
        entry = SESSION_PATHS['@finder']
        if read(entry) is not None:
            changes[entry]=(None,0o600)
    changes[BACKUP]=(None,0o600)
    apply(changes)
    print('Restored original configuration.')


def uninstall(info):
    if read(BACKUP) is not None:
        raise ValueError('Restore the active profile before uninstalling')
    changes={}
    for name,sha in info['files'].items():
        target=DATA/name
        current=read(target)
        if current is None:
            continue
        if digest(current)!=sha:
            print('Conflict: preserving edited file',target)
        else:
            changes[target]=(None,0o644)
    changes[TRACK]=(None,0o600)
    apply(changes)
    for directory in sorted(info['dirs'],key=lambda s:-len(Path(s).parts)):
        try:
            (DATA/directory).rmdir()
        except OSError:
            pass
    print('Uninstalled managed files.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    for cmd in ('preview','install'):
        sub.add_parser(cmd).add_argument('--components',nargs='+',choices=COMPONENTS)
    activation=sub.add_parser('activate')
    activation.add_argument('--scale',type=int,choices=(1,2),default=1,help='Select 2 for double-size Xfwm decorations, GTK scaling and selected cursors')
    activation.add_argument('--accent',type=str.title,choices=ACCENTS,default='Classic')
    background=activation.add_mutually_exclusive_group()
    background.add_argument('--pattern',type=str.title,choices=TILES)
    background.add_argument('--wallpaper',dest='pattern',choices=PICTURES)
    background.add_argument('--keep-wallpaper',dest='pattern',action='store_const',const='Keep current')
    activation.add_argument('--session',type=Path,help='Extracted optional session media directory')
    activation.add_argument('--sounds',action='store_true',help='Enable optional welcome and end-session cues')
    activation.add_argument('--monitor',action='append',help='Wallpaper output, repeat for more displays')
    sub.add_parser('status',help='Report versions and check installed files without writing')
    sub.add_parser('upgrade',help='Update an inactive installation').add_argument('--preview',action='store_true')
    sub.add_parser('repair',help='Restore missing managed files without replacing edits')
    sub.add_parser('recover',help='Undo an interrupted transaction')
    sub.add_parser('restore')
    sub.add_parser('uninstall')
    args=parser.parse_args()
    if args.command in ('preview','status') or (args.command=='upgrade' and args.preview):
        if read(JOURNAL) is not None:
            raise ValueError('Interrupted transaction. Run recover first.')
    if args.command=='preview':
        return install(args.components,True)
    if args.command=='status' or (args.command=='upgrade' and args.preview):
        raw=read(TRACK)
        if not raw:
            if args.command=='upgrade':
                raise ValueError('Install first')
            print('Not installed. Available:',VERSION)
        elif args.command=='status':
            inspect_install(json.loads(raw))
        else:
            upgrade(json.loads(raw),True)
        return
    read(TRACK)
    STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
    lock=os.open(STATE,os.O_RDONLY|os.O_DIRECTORY)
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if (STATE/'native.json').exists():
            raise ValueError('Restore your desktop in Settings → Platinum first.')
        if args.command=='recover':
            return recover()
        if read(JOURNAL) is not None:
            raise ValueError('Interrupted transaction. Run recover first.')
        if args.command=='install':
            return install(args.components,False)
        tracked=read(TRACK)
        if tracked is None:
            if args.command=='uninstall':
                return
            raise ValueError('Install first')
        info=json.loads(tracked)
        check_roots(info)
        if args.command=='repair':
            repair(info)
        elif args.command=='upgrade':
            upgrade(info,False)
        elif args.command=='activate':
            activate(info,args.monitor,args.scale,args.accent,args.pattern,args.session,args.sounds)
        elif args.command=='restore':
            restore()
        else:
            uninstall(info)
    finally:
        os.close(lock)


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,ET.ParseError,KeyError) as exc:
        sys.exit(f'Platinum: {exc}')
