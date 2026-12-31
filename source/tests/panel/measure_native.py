"""Measure the isolated native panel session with application menus off and on."""
import json
import os
from pathlib import Path
from statistics import median
import subprocess as sp
import sys

from input_x11 import wait  # verifies the isolated Xvfb display


def processes():
    results = {}
    for folder in Path('/proc').glob('[0-9]*'):
        try:
            name = (folder/'comm').read_text().strip()
            pid = int(folder.name)
            if pid in (1, os.getpid(), os.getppid()) or name == 'Xvfb':
                continue
            if folder.stat().st_uid != os.getuid():
                continue
            fields = (folder/'stat').read_text().rsplit(')', 1)[1].split()
            if fields[0] == 'Z':
                continue
            key = f'{pid}:{fields[19]}'
            ticks = int(fields[11])+int(fields[12])
            pss = (folder/'smaps_rollup').read_text().split('\nPss:')[1].split()[0]
            results[key] = dict(name=name, ticks=ticks, pss=int(pss))
        except (FileNotFoundError, ProcessLookupError):
            continue
    return results


def observe(label):
    wait(3)
    rows = [processes()]
    for _ in range(10):
        wait(1)
        rows.append(processes())
    ticks = 0
    for before, after in zip(rows, rows[1:]):
        ticks += sum(p['ticks']-before[key]['ticks'] for key,p in after.items() if key in before)
    pss = median(sum(p['pss'] for p in row.values()) for row in rows)
    percent = 10*ticks/os.sysconf('SC_CLK_TCK')
    print(f'{label} median {pss/1024:.3f} MiB PSS, {percent:.3f}% one core', flush=True)
    Path(f'/out/{label}.json').write_text(json.dumps(rows, indent=2)+'\n')


sp.run(['xfce4-panel', '--quit'], check=True)
for number, module in ((2, 'platinum-menubar'), (5, 'platinum-switcher')):
    sp.run(['xfconf-query', '-c', 'xfce4-panel', '-p', f'/plugins/plugin-{number}', '-s', module], check=True)
sp.run(['dbus-update-activation-environment', 'ATSPI_DBUS_IMPLEMENTATION=dbus-daemon'], check=True)
os.environ.pop('NO_AT_BRIDGE', None)
panel = sp.Popen(['xfce4-panel'])
observe('off')
assert panel.poll() is None
helper = [sys.executable, '-B', '-Es', str(Path.home()/'.local/share/platinum/menubar.py')]
process = sp.Popen(helper)
observe('on')
assert process.poll() is None
sp.run(helper+['--stop'], check=True)
process.wait(timeout=5)
sp.run(['xfce4-panel', '--quit'], check=True)
panel.wait(timeout=5)
