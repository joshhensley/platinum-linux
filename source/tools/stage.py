"""Stage only distribution-owned static assets into an empty package root."""
import argparse
from pathlib import Path
import runpy
import shutil
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
STATIC = ('themes', 'icons', 'fonts', 'backgrounds')


def stage(dest, prefix):
    for name, path in [('DESTDIR', dest), ('PREFIX', prefix)]:
        if not path.is_absolute() or path.anchor != '/' or '..' in path.parts:
            raise ValueError(f'{name} must be absolute and cannot traverse parents')
    if dest == Path('/') or dest.resolve() != dest:
        raise ValueError('Use a separate staging root without symlinks')
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        raise ValueError('DESTDIR must be a new or empty directory')
    assets = runpy.run_path(str(ROOT/'tools/check-assets.py'))
    assets['check'](ROOT/'payload', ROOT/'assets.json')
    dest.mkdir(parents=True, exist_ok=True)
    relative = prefix.relative_to('/')/'share'
    with TemporaryDirectory(dir=dest) as work:
        share = Path(work)/relative
        for name in STATIC:
            shutil.copytree(ROOT/'payload'/name, share/name, copy_function=shutil.copyfile)
        notices = share/'doc/platinum/NOTICES.md'
        notices.parent.mkdir(parents=True)
        shutil.copyfile(ROOT/'NOTICES.md', notices)
        count = 0
        for path in Path(work).rglob('*'):
            path.chmod(0o755 if path.is_dir() else 0o644)
            if path.is_file():
                count += 1
        top = relative.parts[0]
        (Path(work)/top).rename(dest/top)
    print(f'Staged {count} files under {dest/relative}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destdir', type=Path, required=True)
    parser.add_argument('--prefix', type=Path, default=Path('/usr/local'))
    args = parser.parse_args()
    try:
        stage(args.destdir, args.prefix)
    except (OSError, ValueError) as error:
        sys.exit(f'Staging failed: {error}')
