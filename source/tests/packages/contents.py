"""Check every packaged core file against the authenticated portable archive."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

root = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tools'))
from authenticate import process
from native_stage import stage, verify_templates
import native_modules

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('downloads',type=Path,nargs='?')
parser.add_argument('packages',type=Path)
parser.add_argument("--revision",type=int,default=1)
args = parser.parse_args()
version = (root/'VERSION').read_text().strip()
if args.downloads:
    process(version,args.downloads.resolve(),tag=True)
    verify_templates(version,args.revision)
prefix = f'Platinum-{version}'

def inventory(tree):
    files = {}
    for path in tree.rglob('*'):
        name = str(path.relative_to(tree))
        if path.is_symlink():
            picture = path.name.removeprefix('Platinum - ')
            if (path.parent != tree/'share/backgrounds/xfce' or picture == path.name
                    or path.readlink() != Path('../Platinum')/picture
                    or not (tree/'share/backgrounds/Platinum'/picture).is_file()):
                raise ValueError(f'Unexpected symbolic link: {name}')
            files[name] = ('link', str(path.readlink()))
        elif path.is_file():
            files[name] = hashlib.sha256(path.read_bytes()).digest()
    return files


with tempfile.TemporaryDirectory() as tmp:
    source = root
    if args.downloads:
        with tarfile.open(args.downloads/(prefix+'.tar.gz')) as archive:
            archive.extractall(tmp, filter='data')
        source = Path(tmp)/prefix
    target = Path(tmp)/'tree'
    stage(source,target)
    compiled = Path(tmp)/'compiled'
    native_modules.build(compiled)
    inventories = {}
    for kind in ('deb','rpm','pkg.tar.zst'):
        native_modules.install(compiled, target, kind)
        inventories[kind] = inventory(target/'usr')
        native_modules.remove(target, kind)

for ext in ('deb','rpm','pkg.tar.zst'):
    package, = args.packages.resolve().glob('platinum*.'+ext)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        command = ['bsdtar','-xf',package]
        if ext == 'deb':
            data = subprocess.check_output(['ar','p',package,'data.tar.gz'])
        elif ext == 'rpm':
            data = subprocess.check_output(['rpm2cpio',package])
        else:
            data = None
        if data is not None:
            command[-1] = '-'
        subprocess.run(command,cwd=work,input=data,check=True)
        actual = inventory(work/'usr')
        expected = inventories[ext]
        if actual != expected:
            raise ValueError(f'Package differs in {package.name}: {set(actual) ^ set(expected)}')
        path = work/'usr/bin/platinum'
        if path.stat().st_mode & 0o777 != 0o755:
            raise ValueError(f'Wrong launcher permissions {path}')
        entries = list((work/'usr/share/applications').glob('*.desktop'))
        if [p.name for p in entries] != ['com.notjoshing.Platinum.desktop']:
            raise ValueError('Expected exactly one Settings entry')
        print('PASS',package.name,len(actual),'matching files and one Settings entry')
