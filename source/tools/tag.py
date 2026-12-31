"""Check a local release. Create an annotated tag only with --create."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def order(version):
    base, _, pre = version.partition('-')
    stage, _, number = pre.partition('.')
    rank = {'alpha': 0, 'beta': 1, 'rc': 2, '': 3}
    return (*map(int, base.split('.')), rank[stage], int(number or 0))


def check_first_stable(root, history):
    """Require the recorded G81–G83 decision and all prior candidate upgrades."""
    candidates = {t[1:] for t in history if re.fullmatch(r'v1[.]0[.]0-rc[.][1-9][0-9]*', t)}
    if not candidates:
        raise ValueError('Missing first stable release candidate history')
    latest = max(candidates, key=order)
    if len(candidates) != order(latest)[-1]:
        raise ValueError('Incomplete candidate tag history. Use the full release checkout.')
    checklist = (root/'CHECKLIST.md').read_text()
    evidence = root/'docs/evidence'
    for goal in ('G81', 'G82', 'G83'):
        if not re.search(r'^- \[x\] \[' + goal + r' · ', checklist, re.M):
            raise ValueError(f'{goal} is not complete')
        path = evidence/f'{goal}.md'
        if not path.is_file():
            raise ValueError(f'Missing {goal} evidence')
        record = path.read_text()
        if not re.search(r'(?<![0-9])' + re.escape(latest) + r'(?![0-9])', record):
            raise ValueError(f'{goal} does not cover {latest}')
    if f'Accepted candidate · v{latest}' not in (evidence/'G83.md').read_text().splitlines():
        raise ValueError(f'G83 must identify the accepted candidate v{latest}')
    migrations = json.loads((root/'migrations.json').read_text())
    missing = (candidates | {'0.9.0'}) - migrations.keys()
    if missing:
        raise ValueError('Missing migration snapshots: ' + ', '.join(sorted(missing)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--create', action='store_true')
    args = parser.parse_args()
    if git('status', '--porcelain'):
        sys.exit('Commit and review the release first')
    commit = git('rev-parse', 'HEAD')
    if not __debug__:
        sys.exit('Release checks require enabled assertions')
    subprocess.run(['make','qualify'],cwd=ROOT,check=True)
    version = (ROOT/'VERSION').read_text().strip()
    tag = 'v' + version
    history = [t for t in git('tag', '--list', 'v*').splitlines()
               if re.fullmatch(r'v[0-9]+[.][0-9]+[.][0-9]+(?:-(?:alpha|beta|rc)[.][0-9]+)?', t)]
    if version == "1.0.0":
        check_first_stable(ROOT, history)
    if history:
        previous = max(history, key=lambda t: order(t[1:]))
        if order(version) <= order(previous[1:]):
            sys.exit(f'{tag} must be newer than {previous}')
        old = git('show', previous + ':RELEASE_NOTES.md')
        if old.partition('\n')[2].strip() == (ROOT/'RELEASE_NOTES.md').read_text().partition('\n')[2].strip():
            sys.exit('Write release notes for this version')
    archive = f'dist/Platinum-{version}.tar.gz'
    media = f'dist/Platinum-Session-{version}.tar.gz'
    for name in (f'dist/Platinum-{version}.json',media, media+'.sha256', 'VERSION', 'RELEASE_NOTES.md', archive, archive + '.sha256'):
        git('cat-file', '-e', commit + ':' + name)
    if git('status', '--porcelain') or git('rev-parse', 'HEAD') != commit:
        sys.exit('Release changed during verification')
    print('Verified', tag, commit)
    if args.create:
        from authenticate import KEY, check_key
        check_key()
        digest = (ROOT/(archive + '.sha256')).read_text().split()[0]
        notes = (ROOT/'RELEASE_NOTES.md').read_text()
        changes = notes.partition('\n## Changes\n')[2].split('\n## ')[0].strip()
        git('-c', 'gpg.format=ssh', 'tag', '-s', '-u', str(KEY), tag, '-m', 'Platinum for Xfce ' + version, '-m', changes,
            '-m', 'Core SHA-256 ' + digest, '-m', 'Session SHA-256 ' + (ROOT/(media+'.sha256')).read_text().split()[0], commit)


if __name__ == '__main__':
    main()
