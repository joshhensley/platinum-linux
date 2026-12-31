"""Exercise package integrity on temporary copies of the candidate only."""
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
src = root / 'dist'
name = 'Platinum-' + (root/'VERSION').read_text().strip()


def run(folder, *args, error=None):
    result = subprocess.run([sys.executable, *args], cwd=folder, capture_output=True, text=True)
    if error is None:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode and error in result.stderr, result.stderr


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    archive = src / (name + '.tar.gz')
    sidecar = src / (name + '.tar.gz.sha256')
    with tarfile.open(archive) as f:
        paths = f.getnames()
        assert len(paths) == len(set(paths))
        assert all(n.startswith(name + '/') and '..' not in Path(n).parts for n in paths)
        f.extractall(work, filter='data')
    package = work / name
    launcher = package/'Platinum Setup'
    assert os.access(launcher,os.X_OK)
    subprocess.run([launcher,'--help'],cwd=work,check=True,stdout=subprocess.PIPE)
    print('PASS portable Setup launcher from outside the package')
    files = {r['path'] for r in json.loads((package / 'assets.json').read_text())['files']}
    assert {str(p.relative_to(package / 'payload')) for p in (package / 'payload').rglob('*')
            if p.is_file()} == files
    assert not any('/tests/' in p or '/appmenu/' in p or '__pycache__' in p for p in paths)
    for page in ('README.md', 'RELEASE_NOTES.md'):
        for link in re.findall(r'\]\(([^)]+)\)', (package / page).read_text()):
            assert (package / link).is_file(), link
    run(package, 'tools/check-assets.py', 'payload')
    print('PASS extracted manifest, unique entries, approved release contents and documentation links')

    library = package/'fonts'
    assert {p.relative_to(library) for p in library.rglob('*') if p.is_file()} == {
        p.relative_to(root/'fonts') for p in (root/'fonts').rglob('*') if p.is_file()}
    subprocess.run(['sha256sum','-c','--quiet','SHA256SUMS'],cwd=library,check=True)
    assert len(list((package/'payload/fonts').rglob('*.[tT][tT][fF]'))) == 6
    assert not list((package/'payload/fonts').rglob('*.otf'))
    print('PASS full historical library, six active faces and isolated alternates')

    # Check the archive's default selection and both independent extensions.
    home = work / 'test-home'
    home.mkdir()
    env = dict(HOME=str(home), PATH=os.environ['PATH'])
    for components, expected in [
        ([], {p for p in files if not p.startswith(('icons/Platinum-Cursors/', 'themes/Platinum4/', 'platinum/qt/'))}),
        (['cursors'], {p for p in files if p.startswith('icons/Platinum-Cursors/')}),
        (['gtk4'], {p for p in files if p.startswith('themes/Platinum4/')}),
        (['qt'], {p for p in files if p.startswith('platinum/qt/')}),
    ]:
        options = ['--components', *components] if components else []
        for action in ('install', 'uninstall'):
            subprocess.run([sys.executable, 'install.py', action, *options],
                           cwd=package, env=env, check=True, stdout=subprocess.PIPE)
            data = home / '.local/share'
            actual = {str(p.relative_to(data)) for p in data.rglob('*') if p.is_file()}
            assert expected and actual == (expected if action == 'install' else set())
            assert not (home / '.config').exists()
            options = []
    print('PASS extracted default, cursor-only, Qt-only and GTK 4-only file sets and removal')

    media = src / (name.replace('Platinum-', 'Platinum-Session-') + '.tar.gz')
    with tarfile.open(media) as f:
        assert len(f.getmembers()) == 3
        f.extractall(work, filter='data')
    shutil.move(work/media.name.removesuffix('.tar.gz'),package/'session')
    run(package,'tools/check-assets.py','session','--manifest','session.json')
    assert not any(n.endswith('.wav') or n.endswith('/welcome.svg') for n in paths)
    print('PASS optional media separated from core and verified against bundled manifest')

    # Reconstruct only the release inputs, without any session or user preferences.
    build = package / 'tools/release.py'
    shutil.copyfile(root / 'tools/release.py', build)
    extras = runpy.run_path(str(root/'tools/release.py'))['EXTRAS']
    for relative in ('README.md', extras['README.md'], 'RELEASE_NOTES.md',
                     *(v for k,v in extras.items() if k.startswith('screenshots/'))):
        target = package / relative
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(root / relative, target)
    run(package, build)
    rebuilt = package / 'dist' / archive.name
    digest = package / 'dist' / sidecar.name
    assert rebuilt.read_bytes() == archive.read_bytes()
    assert digest.read_bytes() == sidecar.read_bytes()
    for suffix in ('','.sha256'):
        assert (package/'dist'/(media.name+suffix)).read_bytes() == (src/(media.name+suffix)).read_bytes()
    inventory = package/'dist'/(name+'.json')
    assert inventory.read_bytes() == (src/inventory.name).read_bytes()
    alternate = library/'alternates/Geneva10px/geneva-10px.otf'
    alternate.write_bytes(b'changed')
    run(package,build,'--verify',error='Font checksum mismatch')
    shutil.copyfile(root/alternate.relative_to(package),alternate)
    inventory.write_text('{}')
    run(package,build,'--verify',error='inventory differs')
    shutil.copyfile(src/inventory.name,inventory)
    print('PASS byte-identical clean rebuild of both packages and rejection of altered inventory')
    notes = package/'RELEASE_NOTES.md'
    original = notes.read_text()
    for bad, message in [('stale', 'Release notes must match'), (original.replace('## Changes','## Missing'), 'Missing release notes')]:
        notes.write_text(bad)
        run(package, build, error=message)
    notes.write_text(original)
    print('PASS stale and incomplete release notes rejected')
    digest.write_text('invalid\n')
    run(package, build, '--verify', error='Sidecar does not match')
    shutil.copyfile(sidecar, digest)
    with rebuilt.open('ab') as stream:
        stream.write(b'extra data')
    run(package, build, '--verify', error='differs from the local rebuild')
    (package / 'payload/icons/Platinum/index.theme').write_text('unreviewed')
    run(package, 'tools/check-assets.py', 'payload', error='hash mismatch')
    (package / 'payload/other').write_text('extra')
    shutil.copyfile(root/'payload/icons/Platinum/index.theme', package/'payload/icons/Platinum/index.theme')
    run(package, 'tools/check-assets.py', 'payload', error='unlisted file')
    print('PASS incorrect sidecar, changed archive, modified and unlisted files rejected')
