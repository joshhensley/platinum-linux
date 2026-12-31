"""Rebuild all generated payload and session assets from source, away from the checkout."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
GENERATORS = ('accents', 'cursors', 'events', 'frames', 'icons', 'menu_symbols', 'pattern', 'specimen')
GENERATED = (
    'payload/themes/Platinum/gtk-3.0/palette.css',
    'payload/themes/Platinum-*/gtk-3.0/gtk.css',
    'payload/themes/*/xfwm4/*',
    'payload/icons/**/*',
    'payload/platinum/menu/**/*.svg',
    'payload/backgrounds/Platinum/*.png',
    'session/*.wav',
)


def rebuild(seed):
    with tempfile.TemporaryDirectory(prefix='platinum-assets-') as temp:
        tree = Path(temp)
        for name in ('tools', 'design', 'session'):
            (tree/name).mkdir()
        shutil.copyfile(ROOT/'design/platinum.json', tree/'design/platinum.json')
        shutil.copytree(ROOT/"design/NineIcons", tree/"design/NineIcons")
        shutil.copytree(ROOT/'design/menu', tree/'design/menu')
        for name in ('action_icons', 'application_art', 'device_art', 'document_icons',
                     'extra_actions', 'file_art', 'icon_art', 'settings_art', 'toolbar_art'):
            script = Path('tools')/(name + '.py')
            shutil.copyfile(ROOT/script, tree/script)
        for name in GENERATORS:
            script = Path('tools')/(name + '.py')
            shutil.copyfile(ROOT/script, tree/script)
            args = ['--palette-only'] if name == 'specimen' else []
            subprocess.run([sys.executable, script, *args], cwd=tree, check=True,
                           env=dict(os.environ, PYTHONHASHSEED=str(seed)))
        return {p.relative_to(tree): hashlib.sha256(p.read_bytes()).digest()
                for directory in ('payload', 'session')
                for p in (tree/directory).rglob('*') if p.is_file()}


def main():
    # Select expected files independently so an omitted generator cannot pass.
    expected = {p.relative_to(ROOT): hashlib.sha256(p.read_bytes()).digest()
                for pattern in GENERATED for p in ROOT.glob(pattern) if p.is_file()}
    for seed in (1, 42):
        actual = rebuild(seed)
        changed = sorted(p for p in actual.keys() | expected.keys()
                         if actual.get(p) != expected.get(p))
        if changed:
            sys.exit(f'{len(changed)} generated files differ with seed {seed}: '
                     + ', '.join(map(str, changed[:10])))
    print(f'PASS {len(expected)} generated files match the checkout in two clean builds')


if __name__ == '__main__':
    main()
