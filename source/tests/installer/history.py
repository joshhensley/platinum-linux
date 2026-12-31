"""Upgrade every recorded archive directly to this checkout in fresh homes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from release_fixture import historical_release

ROOT = Path(__file__).resolve().parents[2]


def check_version(version):
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)/'test'
        home.mkdir()
        env = {'HOME':str(home),'PATH':os.environ['PATH'],'PYTHONDONTWRITEBYTECODE':'1'}
        with historical_release(version) as tar:
            tar.extractall(tmp,filter='data')

        def run(*args, cwd=ROOT):
            return subprocess.check_output([sys.executable,'install.py',*args],cwd=cwd,env=env,text=True)

        run('install',cwd=Path(tmp)/f'Platinum-{version}')
        run('upgrade','--preview')
        run('upgrade')
        if 'Already current' not in run('upgrade'):
            raise ValueError(version)
        run('status')
        run('uninstall')
    return version


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=1, help='Parallel upgrades in separate homes')
    opts = parser.parse_args()
    if opts.jobs < 1:
        parser.error('--jobs must be positive')
    history = json.loads((ROOT/'migrations.json').read_text())
    if not history:
        raise ValueError('Missing supported versions')
    with ThreadPoolExecutor(max_workers=opts.jobs) as pool:
        for version in pool.map(check_version, history):
            print('PASS upgrade and removal',version,flush=True)
    print('PASS archived versions',len(history))
