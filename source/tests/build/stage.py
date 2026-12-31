"""Exercise the maintainer staging interface in disposable directories."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]


def run(dest, prefix, expect=0):
    result = subprocess.run([sys.executable, ROOT/'tools/stage.py',
                             '--destdir', str(dest), '--prefix', str(prefix)],
                            env=dict(os.environ, HOME=str(home)), text=True, capture_output=True)
    if result.returncode != expect:
        raise AssertionError((result.args, result.returncode, result.stdout, result.stderr))


with TemporaryDirectory() as tmp:
    work = Path(tmp)
    home = work/'untouched home'
    expected = {p.relative_to(ROOT/'payload'): p.read_bytes()
                for name in ('themes', 'icons', 'backgrounds', 'fonts')
                for p in (ROOT/'payload'/name).rglob('*') if p.is_file()}
    expected[Path('doc/platinum/NOTICES.md')] = (ROOT/'NOTICES.md').read_bytes()
    for dest, prefix in [(work/'stage one', '/usr'), (work/'second', '/opt/platinum')]:
        run(dest, prefix)
        share = dest/prefix.lstrip('/')/'share'
        run(dest, prefix, 1)
        actual = {}
        for path in dest.rglob('*'):
            if path.is_symlink() or (path.stat().st_mode & 0o777) != (0o755 if path.is_dir() else 0o644):
                raise AssertionError(path)
            if path.is_file():
                actual[path.relative_to(share)] = path.read_bytes()
        if actual != expected:
            raise AssertionError('Wrong static payload')
    link = work/'link'
    link.symlink_to(work, target_is_directory=True)
    for dest, prefix in [('', '/usr'), ('/', '/usr'), ('relative', '/usr'), (link/'escape', '/usr'),
                         (work/'target', '/usr/../etc'), (work/'target', 'local')]:
        run(dest, prefix, 1)
    if home.exists() or (work/'escape').exists() or (work/'target').exists():
        raise AssertionError('Unexpected writes')
    print(f'PASS {len(expected)} static files, two prefixes, modes, no activation and unsafe roots rejected')
