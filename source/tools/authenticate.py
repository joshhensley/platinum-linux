"""Stage or verify a release against a locally trusted SSH public key."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
KEY = ROOT/'tools/release-key.pub'
PIN = 'SHA256:zfmktsJHFkI4VbiYESCge/H0hVQWM/emTxhF/tybSOI'


def run(*args, data=None):
    return subprocess.run(args, cwd=ROOT, input=data, check=True, stdout=subprocess.PIPE).stdout


def check_key():
    fields = KEY.read_text().split()
    if len(fields) != 2 or fields[0] != 'ssh-ed25519' or run(
            'ssh-keygen', '-lf', KEY).decode().split()[1] != PIN:
        raise ValueError('Unexpected release key')


def names(version):
    core = f'Platinum-{version}'
    media = f'Platinum-Session-{version}.tar.gz'
    return [core+'.tar.gz', core+'.tar.gz.sha256', core+'.json', media,
            media+'.sha256', 'RELEASE_NOTES.md']


def manifest(folder, files):
    lines = []
    for name in files:
        with (folder/name).open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        lines.append(f'{digest}  {name}\n')
    return ''.join(lines).encode()


def process(version, folder, stage=False, tag=False):
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:-rc\.[0-9]+)?', version):
        raise ValueError('Invalid version')
    check_key()
    files = names(version)
    sums = folder/'SHA256SUMS'
    sig = folder/'SHA256SUMS.sig'
    with tempfile.TemporaryDirectory() as temp:
        allowed = Path(temp)/'allowed'
        allowed.write_text('platinum '+KEY.read_text())
        if stage or tag:
            ref = 'refs/tags/v'+version
            oid = run('git', 'rev-parse', '--verify', ref).decode().strip()
            run('git', '-c', 'gpg.format=ssh', '-c', f'gpg.ssh.allowedSignersFile={allowed}',
                'verify-tag', oid)
            if (f'tag v{version}'.encode() not in run('git','cat-file','tag',oid).split(b'\n\n',1)[0].splitlines()
                    or run('git','show',oid+':VERSION').decode().strip() != version):
                raise ValueError('Wrong signed tag or version')
            if stage:
                folder.mkdir(mode=0o700)
            for name in files:
                path = name if name == 'RELEASE_NOTES.md' else 'dist/'+name
                content = run('git','show',oid+':'+path)
                if stage:
                    with (folder/name).open('xb') as out:
                        out.write(content)
                elif content != (folder/name).read_bytes():
                    raise ValueError('Tag mismatch: '+name)
        if stage:
            with sums.open('xb') as out:
                out.write(manifest(folder, files))
            run('ssh-keygen','-Y','sign','-f',KEY,'-n','file',sums)
        if ({p.name for p in folder.iterdir()} != {*files, sums.name, sig.name}
                or any(p.is_symlink() or not p.is_file() for p in folder.iterdir())):
            raise ValueError('Unexpected release contents')
        data = sums.read_bytes()
        run('ssh-keygen','-Y','verify','-f',allowed,'-I','platinum','-n','file','-s',sig,data=data)
        if manifest(folder, files) != data:
            raise ValueError('Checksum mismatch')
        print('Verified signed files for', version)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version')
    parser.add_argument('folder',type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--stage',action='store_true',help='Sign files from verified tag into new directory')
    mode.add_argument('--tag',action='store_true',help='Also compare files with local signed Git tag')
    args = parser.parse_args()
    process(args.version,args.folder.resolve(),args.stage,args.tag)
