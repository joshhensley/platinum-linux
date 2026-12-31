"""Map the verified portable distribution into a package-owned filesystem."""
import hashlib
import json
from pathlib import Path
import shutil

META = Path(__file__).resolve().parents[1]/'packaging'


def stage(source, tree):
    share = tree/'usr/share'
    share.parent.mkdir(parents=True)
    shutil.copytree(source/'payload', share)
    # xfdesktop lists images directly in backgrounds/xfce, without recursion.
    picker = share/'backgrounds/xfce'
    picker.mkdir(exist_ok=True)
    for picture in sorted((share/'backgrounds/Platinum').iterdir()):
        if picture.suffix in ('.jpg', '.png'):
            (picker/('Platinum - '+picture.name)).symlink_to(Path('../Platinum')/picture.name)
    app = share/'platinum'
    # A portable launcher in XDG_DATA_HOME takes precedence over the system ID.
    (share/'applications/platinum-appearance.desktop').unlink()
    for name in ('desktop.menu','strip.xml'):
        path = app/name
        path.write_text(path.read_text().replace('platinum-appearance.desktop',
                                                 'com.notjoshing.Platinum.desktop'))
    for src, dest in (
        (META/'launcher', tree/'usr/bin/platinum'),
        (META/'platinum.desktop', share/'applications/com.notjoshing.Platinum.desktop'),
        (META/'native.py', app/'native.py'),
        (META/'panels.py', app/'panels.py'),
        (META/'main.py', app/'main.py'),
        (source/'install.py', app/'core.py'),
        (source/'VERSION', app/'VERSION'),
        (source/'NOTICES.md', share/'licenses/platinum/NOTICES.md'),
        (app/'mark.svg', share/'icons/hicolor/scalable/apps/platinum.svg'),
    ):
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    # Recognize inactive portable copies of this version as well as older ones.
    history = json.loads((source/'migrations.json').read_text())
    manifest = json.loads((source/'assets.json').read_text())
    css = (share/'themes/Platinum/gtk-3.0/gtk.css').read_bytes()
    variants = {}
    for part, style in (('panel','top.css'),('strip','strip.css')):
        css += b'\n' + (app/style).read_bytes()
        variants[part] = hashlib.sha256(css).hexdigest()
    history[(app/'VERSION').read_text().strip()] = {
        'files': {item['path']:item['sha256'] for item in manifest['files']}, 'css': variants}
    (app/'migrations.json').write_text(json.dumps(history, sort_keys=True))
    (share/'themes/Platinum/gtk-3.0/gtk.css').write_bytes(css)
    (tree/'usr/bin/platinum').chmod(0o755)
    (share/'metainfo').mkdir()
    shutil.copy(next(META.glob('*.metainfo.xml')), share/'metainfo')
    # Only the selected desktop faces belong in fontconfig's search path.
    shutil.copytree(source/'fonts', share/'doc/platinum/fonts')
    extras = source/'extras/startup'
    startup = share/'doc/platinum/startup'
    if extras.exists():
        startup.mkdir()
        for name in ('README.md','setup.py','login.png','platinum.plymouth','watermark.png'):
            shutil.copyfile(extras/name, startup/name)
    private = app/'applications'
    private.mkdir()
    for action in ('about','panels','leave','switch'):
        entry = share/f'applications/platinum-{action}.desktop'
        (private/entry.name).write_text(entry.read_text().split('Exec=')[0] +
            f'Exec=/usr/bin/python3 -B /usr/share/platinum/system.py {action}\n')
        entry.unlink()
    menu = app/'desktop.menu'
    menu.write_text(menu.read_text().replace('<DefaultAppDirs/>',
        '<DefaultAppDirs/>\n  <AppDir>/usr/share/platinum/applications</AppDir>'))
    for entry in app.glob('strip-launchers/*/*.desktop'):
        action = entry.stem
        command = ('/usr/bin/python3 -B /usr/share/platinum/strip-toggle.py' if action=='toggle'
                   else f'/bin/sh /usr/share/platinum/strip-control.sh {action}')
        entry.write_text(entry.read_text().split('Exec=')[0]+'Exec='+command+'\n')


def verify_templates(version, revision):
    """Release packages must use exactly the templates reviewed in the signed tag."""
    import subprocess
    import tempfile
    from authenticate import KEY, check_key, run
    root = META.parent
    ref = 'v'+version
    if revision > 1:
        ref += f'-pkg.{revision}'
        check_key()
        oid = run('git', 'rev-parse', '--verify', 'refs/tags/'+ref).decode().strip()
        with tempfile.TemporaryDirectory() as tmp:
            allowed = Path(tmp)/'allowed'
            allowed.write_text('platinum '+KEY.read_text())
            run('git', '-c', 'gpg.format=ssh', '-c', f'gpg.ssh.allowedSignersFile={allowed}',
                'verify-tag', oid)
        if f'tag {ref}'.encode() not in run('git','cat-file','tag',oid).split(b'\n\n',1)[0].splitlines():
            raise ValueError('Unexpected signed package revision')
        ref = oid
    modules = [path for path in (root/'native').rglob('*')
               if path.is_file() and (path.suffix in ('.c', '.desktop') or path.name == 'Makefile')]
    for path in [*META.iterdir(), *modules, Path(__file__).resolve(),
                 root/'tools/packages.py', root/'tools/native_modules.py']:
        if path.is_dir() and path.name == '__pycache__':
            continue
        tagged = subprocess.check_output(
            ['git', 'show', f'{ref}:{path.relative_to(root)}'], cwd=root)
        if path.is_symlink() or tagged != path.read_bytes():
            raise ValueError(f'Packaging input differs from signed tag: {path}')
    return ref
