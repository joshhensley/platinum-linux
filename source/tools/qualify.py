"""Bind local acceptance evidence to the two exact candidate archives."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import thunar_gate

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT/'VERSION').read_text().strip()
OUT = ROOT/'docs/evidence'/('v'+VERSION)
RECORD = OUT/'qualification.json'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    evidence = {}
    checks = {'smoke.txt':'PASS extracted release preview', 'refinement.txt':'PASS Separator',
              'typography.txt':'PASS JSON import/export', 'upgrade.txt':'PASS archived versions'}
    if VERSION in ('1.0.0-rc.13', '1.0.0-rc.14'):
        checks.update({
            'symbols.txt': 'PASS all 19 live Xfce panel symbols at 2×',
            'typography2.txt': 'PASS saved Apple selection, density refresh and computer restore',
        })
    if VERSION == '1.0.0-rc.14':
        checks.update({
            'icons.txt': 'PASS 14432 GTK decodes at requested physical dimensions',
            'startup-login.txt': 'PASS rollback restored original greeter bytes',
        })
    if VERSION == '1.0.0-rc.12':
        checks.update({
            'panel-1x.txt': 'PASS retry a duplicate desktop folder name in the same dialog',
            'panel-2x.txt': 'PASS Show Desktop and Show Windows round trip',
            'system.txt': 'PASS Control Panels Escape, mnemonic and Tab activation',
            'appearance.txt': 'PASS an external wallpaper change survives an unrelated highlight edit',
            'accessibility.txt': 'PASS Appearance keyboard large text, Apply and Escape',
            'menubar.txt': 'PASS classic layout and live optional desktop menus',
        })
    if VERSION in ('1.0.0-rc.12', '1.0.0-rc.13', '1.0.0-rc.14'):
        for target in thunar_gate.TARGETS:
            checks[f'native-{target}.txt'] = 'PASS keyboard classic layout, panel-only undo and full restore'
    if VERSION == '1.0.0-rc.11':
        checks.update({
            'startup-login.txt': 'PASS rollback restored original greeter bytes',
            'startup-boot.txt': 'PASS rollback restored the prior Plymouth selection',
        })
    if VERSION == '1.0.0-rc.10':
        checks.update({
            'icons.txt': 'GTK decodes at requested physical dimensions',
            'documents.txt': 'distinguishable paper variants at four logical sizes',
            'panel/2x.txt': 'PASS continuous native panel surface after restart',
        })
    for distro in ['debian','ubuntu','fedora']:
        checks[distro+'.txt'] = 'PASS Xfce sign-in, restore and uninstall'
    for size in ['narrow','standard','double']:
        checks[size+'.txt'] = 'PASS panel restart, strip reveal and collapse'
    for name,marker in checks.items():
        path = OUT/name
        if marker not in path.read_text():
            raise ValueError(f'Incomplete check: {name}')
        evidence[name] = digest(path)
    if VERSION in ('1.0.0-rc.13', '1.0.0-rc.14'):
        rc = int(VERSION.split('.')[-1])
        if f'PASS active RC{rc-1} to RC{rc} ' not in (OUT/'native-debian.txt').read_text():
            raise ValueError(f'Incomplete active RC{rc-1} upgrade')
        for name in ('chooser-1x.png', 'chooser-2x.png', 'panel-1x.png', 'panel-2x.png'):
            evidence[name] = digest(OUT/name)
    for path in thunar_gate.verify(OUT, version=VERSION):
        evidence[path.name] = digest(path)
    report = subprocess.check_output([sys.executable, ROOT/'tests/xfce/summary.py', OUT/'idle'], text=True)
    if (OUT/'idle.csv').read_text() != report:
        raise ValueError('Recompute performance summary')
    history = json.loads((ROOT/'migrations.json').read_text())
    upgrades = (OUT/'upgrade.txt').read_text().splitlines()
    prior_versions = set(history) - {VERSION}
    if not prior_versions or any(f'PASS upgrade and removal {version}' not in upgrades
                                 for version in prior_versions):
        raise ValueError('Incomplete archived upgrade matrix')
    profiles = set()
    for index in range(1,4):
        login = OUT/'idle'/f'run{index}'
        profiles.add((login/'profile.txt').read_text().strip())
        for line in (login/'raw.jsonl').read_text().splitlines():
            for process in json.loads(line)['processes']:
                if process['name'].lower().startswith(('python','platinum')):
                    raise ValueError('Unexpected resident helper in isolated login')
        for name in ['raw.jsonl','desktop.png','session.log','profile.txt']:
            path = OUT/'idle'/f'run{index}'/name
            evidence[str(path.relative_to(OUT))] = digest(path)
    if len(profiles) != 1 or len(next(iter(profiles))) != 64:
        raise ValueError('Login profiles do not match')
    archives = {base:digest(ROOT/'dist'/f'{base}-{VERSION}.tar.gz')
                for base in ['Platinum','Platinum-Session']}
    return {'version':VERSION,'archives':archives,'evidence':evidence}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    args = parser.parse_args()
    record = validate()
    if args.record:
        RECORD.write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
    elif json.loads(RECORD.read_text()) != record:
        sys.exit('Archive or qualification evidence changed. Repeat qualification.')
    print('Verified release evidence', VERSION)
