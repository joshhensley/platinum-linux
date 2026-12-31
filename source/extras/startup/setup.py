#!/usr/bin/env python3
"""Opt in to Platinum startup artwork and restore the exact prior configuration."""
import argparse
import base64
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
STATE = Path('/var/lib/platinum-startup')
LOGIN_CONFIG = Path('/etc/lightdm/lightdm-gtk-greeter.conf')
LOGIN_IMAGE = Path('/usr/share/platinum-startup/login.png')
BOOT_CONFIG = Path('/etc/plymouth/plymouthd.conf')
BOOT_THEME = Path('/usr/share/plymouth/themes/platinum')
STOCK = BOOT_THEME.with_name('spinner')


def regular(path):
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError(f'Symbolic link in installation path: {path}')
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError(f'Expected a regular file: {path}')
    return path.read_bytes()


def encode(data):
    return base64.b64encode(data).decode('ascii') if data is not None else None


def decode(data):
    return base64.b64decode(data, validate=True) if data is not None else None


def write(path, data, mode=0o644):
    regular(path)
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        staged = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.flush()
            os.fchmod(tmp.fileno(), mode)
            os.fsync(tmp.fileno())
            os.replace(staged, path)
        finally:
            staged.unlink(missing_ok=True)


def settings(original, section, values):
    """Change only named keys in the specified INI section."""
    lines = (original or b'').decode('utf-8').splitlines(keepends=True)
    section_pattern = re.compile(r'^\s*\[([^\]]+)\]\s*(?:[#;].*)?$')
    starts = [i for i, line in enumerate(lines)
              if (match := section_pattern.match(line.rstrip())) and match[1] == section]
    if len(starts) > 1:
        raise ValueError(f'Duplicate configuration section [{section}]')
    if not starts:
        if lines and not lines[-1].endswith('\n'):
            lines[-1] += '\n'
        lines.extend((f'\n[{section}]\n', *(f'{k}={v}\n' for k,v in values.items())))
        return ''.join(lines).encode()
    start = starts[0]
    end = next((i for i in range(start+1,len(lines)) if section_pattern.match(lines[i].rstrip())),
               len(lines))
    if not lines[start].endswith('\n'):
        lines[start] += '\n'
    active = re.compile(r'^\s*([^#;=]+?)\s*=')
    kept = [line for line in lines[start+1:end]
            if not ((match := active.match(line)) and match[1] in values)]
    entry = [f'{key}={value}\n' for key,value in values.items()]
    return ''.join(lines[:start+1]+entry+kept+lines[end:]).encode()


def planned(component):
    if component == 'login':
        if not Path('/usr/sbin/lightdm-gtk-greeter').exists():
            raise ValueError('Install LightDM GTK Greeter first.')
        if not Path('/usr/share/themes/Platinum/gtk-3.0/gtk.css').is_file():
            raise ValueError('Install the native Platinum package first.')
        return {LOGIN_CONFIG: settings(regular(LOGIN_CONFIG), 'greeter', {
                    'theme-name':'Platinum', 'background':str(LOGIN_IMAGE), 'user-background':'false'}),
                LOGIN_IMAGE:(HERE/'login.png').read_bytes()}
    if not shutil.which('update-initramfs'):
        raise ValueError('This extra requires update-initramfs.')
    if not STOCK.joinpath('spinner.plymouth').is_file():
        raise ValueError('Install the Plymouth spinner theme first.')
    if BOOT_THEME.exists() or BOOT_THEME.is_symlink():
        raise ValueError(f'Existing Plymouth theme preserved: {BOOT_THEME}')
    # Use the distribution's installed artwork for authentication and status prompts.
    files = {BOOT_THEME/file.name:file.read_bytes() for file in STOCK.glob('*.png')}
    if not files:
        raise ValueError('The spinner prompt images are missing.')
    files[BOOT_THEME/'platinum.plymouth'] = (HERE/'platinum.plymouth').read_bytes()
    files[BOOT_THEME/'watermark.png'] = (HERE/'watermark.png').read_bytes()
    files[BOOT_CONFIG] = settings(regular(BOOT_CONFIG), 'Daemon', {'Theme':'platinum'})
    return files


def rebuild(component):
    if component == 'boot':
        subprocess.run(['update-initramfs','-u','-k','all'], check=True)


def revert(receipt, component):
    saved = json.loads(regular(receipt))
    allowed = {LOGIN_CONFIG, LOGIN_IMAGE} if component == 'login' else {BOOT_CONFIG}
    records = []
    for name, before, after, mode in saved:
        path = Path(name)
        if path not in allowed and not (component == 'boot' and path.parent == BOOT_THEME
                                        and path.suffix in ('.png','.plymouth')):
            raise ValueError('Unexpected path in startup restore record.')
        old = decode(before)
        if regular(path) not in (old, decode(after)):
            raise ValueError(f'Changed configuration preserved: {path}')
        records.append((path,old,mode))
    for path, old, mode in records:
        write(path, old, mode)
    rebuild(component)
    if component == 'boot' and BOOT_THEME.is_dir() and not any(BOOT_THEME.iterdir()):
        BOOT_THEME.rmdir()
    if component == 'login' and LOGIN_IMAGE.parent.is_dir() and not any(LOGIN_IMAGE.parent.iterdir()):
        LOGIN_IMAGE.parent.rmdir()
    receipt.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('apply','restore','status'))
    parser.add_argument('component', choices=('login','boot'))
    options=parser.parse_args()
    if os.geteuid() != 0:
        parser.exit(1,'Run the startup tools as root on the system you intend to change.\n')
    receipt=STATE/(options.component+'.json')
    if options.action == 'status':
        print('Restore record exists' if regular(receipt) else 'Inactive')
        return
    lock=STATE/'lock'
    regular(lock)
    STATE.mkdir(mode=0o700,exist_ok=True)
    with lock.open('a') as handle:
        fcntl.flock(handle,fcntl.LOCK_EX)
        active = regular(receipt)
        if options.action == 'restore':
            if active:
                revert(receipt,options.component)
            print('Original configuration restored. Restart to see it.')
            return
        if active:
            raise ValueError('Restore the previous installation before applying again.')
        files=planned(options.component)
        saved=[]
        for path, data in files.items():
            before=regular(path)
            if path == LOGIN_IMAGE and before is not None:
                raise ValueError(f'Existing image preserved: {path}')
            mode=stat.S_IMODE(path.stat().st_mode) if before is not None else 0o644
            saved.append((str(path),encode(before),encode(data),mode))
        write(receipt,json.dumps(saved).encode(),0o600)
        try:
            for name, _before, after, mode in saved:
                write(Path(name),decode(after),mode)
            rebuild(options.component)
        except (ValueError,OSError,subprocess.SubprocessError):
            revert(receipt,options.component)
            raise
        print('Startup artwork enabled. Restart to see it.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError,OSError,subprocess.SubprocessError) as error:
        raise SystemExit(f'Platinum startup: {error}')
