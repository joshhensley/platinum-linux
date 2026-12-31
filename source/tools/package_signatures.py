"""Sign or verify a separate immutable package set using the pinned release key."""
import argparse
from pathlib import Path
import tempfile
from authenticate import ROOT, KEY, check_key, manifest, run
from native_modules import DEB_ARCH

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('folder',type=Path)
parser.add_argument('--revision',type=int,default=1)
parser.add_argument('--sign',action='store_true')
args = parser.parse_args()
folder = args.folder.resolve()
version = (ROOT/'VERSION').read_text().strip()
rev = args.revision
arch_version = version.replace('-rc.','rc')
groups = [
    {f'platinum_{version}-{rev}_{deb}.deb', f'platinum-{version}-{rev}.{arch}.rpm',
     f'platinum-{arch_version}-{rev}-{arch}.pkg.tar.zst'}
    for arch, deb in DEB_ARCH.items()
]
present = {p.name for p in folder.iterdir()}
files = sorted(set().union(*(group for group in groups if group <= present)))
if not files:
    raise SystemExit('Expected all three package formats for at least one architecture')
sums = folder/f'PACKAGES-{rev}.sha256'
sig = folder/(sums.name+'.sig')
check_key()
required = set(files)
if not args.sign:
    required.update([sums.name,sig.name])
if {p.name for p in folder.iterdir()} != required or any(
        p.is_symlink() or not p.is_file() for p in folder.iterdir()):
    raise SystemExit('Expected a dedicated package directory with the exact release files')
if args.sign:
    with sums.open('xb') as output:
        output.write(manifest(folder,files))
    run('ssh-keygen','-Y','sign','-f',KEY,'-n','file',sums)
with tempfile.TemporaryDirectory() as tmp:
    allowed = Path(tmp)/'allowed'
    allowed.write_text('platinum '+KEY.read_text())
    data = sums.read_bytes()
    run('ssh-keygen','-Y','verify','-f',allowed,'-I','platinum','-n','file','-s',sig,data=data)
    if data != manifest(folder,files):
        raise SystemExit('Package checksums differ')
print('Verified',version,'package revision',rev)
