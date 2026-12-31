"""Check the recorded Thunar release gate on each native target."""
from pathlib import Path
import sys

TARGETS = ('debian', 'ubuntu', 'fedora', 'arch')
COMMANDS = (
    'Go opens the parent folder in the same window',
    'View toggles hidden files',
    'Edit selects and copies the current folder contents',
    'File creates a second folder window',
    'Window menu restores the other folder window',
    'local commands survive panel outage and mirrored commands recover',
)
INTERACTIONS = (
    'Go remains open across a live panel clock resize',
    'focus change dismisses commands from the previous window',
)
HISTORY = Path(__file__).resolve().parents[1]/'docs/evidence'
LEGACY = {HISTORY/f'v1.0.0-rc.{n}': f'1.0.0-rc.{n}' for n in range(9, 14)}


def verify(folder, *, version=None):
    # Only the original archived candidates predate these interaction tests.
    # A fresh package run must pass them even before VERSION is bumped.
    historical = LEGACY.get(folder.resolve())
    legacy = historical is not None and version in (None, historical)
    required = COMMANDS if legacy else COMMANDS + INTERACTIONS
    for target in TARGETS:
        path = folder/f'thunar-{target}.txt'
        results = set(path.read_text().splitlines())
        missing = [result for result in required if f'PASS Thunar {result}' not in results]
        if missing:
            raise ValueError(f'{target}: Thunar release gate incomplete: {", ".join(missing)}')
        yield path


if __name__ == '__main__':
    for evidence in verify(Path(sys.argv[1])):
        print('PASS Thunar release gate', evidence.name)
